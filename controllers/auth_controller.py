# ============================================================
#  MediQueue - Auth Controller
# ============================================================

import bcrypt
import re
from database.connection import execute_query
from controllers.subscription_controller import activate_trial


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt(12)).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def slugify(text: str) -> str:
    """Convert clinic name to a clean slug for email generation."""
    text = text.lower().strip()
    text = re.sub(r'[^a-z0-9]', '', text)
    return text[:20]


def generate_staff_email(full_name: str, clinic_slug: str) -> str:
    """
    Generate a unique staff email.
    Format: firstname.lastname@clinicslug.mediqueue
    """
    parts = full_name.strip().lower().split()
    if len(parts) >= 2:
        base = f"{parts[0]}.{parts[-1]}"
    else:
        base = parts[0]
    base = re.sub(r'[^a-z0-9.]', '', base)
    email = f"{base}@{clinic_slug}.mediqueue"

    # If duplicate, add a number
    existing = execute_query(
        "SELECT id FROM users WHERE email=%s OR generated_email=%s",
        (email, email), fetch='one'
    )
    if existing:
        for i in range(2, 100):
            alt = f"{base}{i}@{clinic_slug}.mediqueue"
            dup = execute_query(
                "SELECT id FROM users WHERE email=%s OR generated_email=%s",
                (alt, alt), fetch='one'
            )
            if not dup:
                return alt
    return email


# ── Login ──────────────────────────────────────────────────────

def login(email: str, password: str):
    """
    Returns (user_dict, None) on success or (None, error_message) on failure.
    Works for both patient emails and staff generated emails.
    """
    # First fetch user regardless of approval status to give precise errors
    user = execute_query(
        """
        SELECT u.*,
               c.name AS clinic_name,
               c.slug AS clinic_slug,
               c.subscription_status,
               c.subscription_expiry,
               c.approval_status AS clinic_approval_status
        FROM   users u
        LEFT   JOIN clinics c ON c.id = u.clinic_id
        WHERE  (u.email = %s OR u.generated_email = %s)
        """,
        (email.strip().lower(), email.strip().lower()),
        fetch='one'
    )
    if not user:
        return None, "No account found with this email."

    if not verify_password(password, user['password_hash']):
        return None, "Incorrect password."

    if not user.get('is_active'):
        return None, "This account has been deactivated. Contact your administrator."

    # For clinic staff/admins: check the clinic's own approval status
    if user.get('role') in ('clinic_admin', 'receptionist', 'doctor') and user.get('clinic_id'):
        clinic_status = user.get('clinic_approval_status')
        if clinic_status == 'pending':
            return None, (
                "Your clinic registration is under review.\n\n"
                "Our team will verify your certificate and notify you by email once approved."
            )
        if clinic_status == 'rejected':
            return None, (
                "Your clinic registration was not approved.\n\n"
                "Please check your email for details or contact support."
            )

    if user.get('approval_status') != 'approved':
        return None, "Your account is pending approval."

    return user, None


def login_staff_for_clinic(email: str, password: str, clinic_id: int):
    """
    Staff-specific login — verifies the user belongs to the given clinic.
    """
    user, err = login(email, password)
    if not user:
        return None, err
    if user['role'] == 'patient':
        return None, "Patient accounts cannot log in here. Use the main login."
    if user['clinic_id'] != clinic_id:
        return None, "This account does not belong to this clinic."
    return user, None


# ── Password Reset (Security Question) ────────────────────────

def verify_security_answer(email: str, answer: str):
    """Check security question answer. Returns (True, user_id) or (False, msg)."""
    user = execute_query(
        "SELECT id, security_answer FROM users WHERE (email=%s OR generated_email=%s)",
        (email.strip().lower(), email.strip().lower()), fetch='one'
    )
    if not user:
        return False, "No account found with this email."
    if not user.get('security_answer'):
        return False, "No security question set for this account. Contact your admin."
    if user['security_answer'].strip().lower() != answer.strip().lower():
        return False, "Incorrect answer."
    return True, user['id']


def reset_password(user_id: int, new_password: str):
    """Reset password after security question verified."""
    try:
        execute_query(
            "UPDATE users SET password_hash=%s WHERE id=%s",
            (hash_password(new_password), user_id)
        )
        return True, "Password reset successfully."
    except Exception as e:
        return False, str(e)


def get_security_question(email: str):
    """Get the security question for an email (no answer exposed)."""
    row = execute_query(
        "SELECT security_question FROM users WHERE (email=%s OR generated_email=%s)",
        (email.strip().lower(), email.strip().lower()), fetch='one'
    )
    if not row:
        return None
    return row.get('security_question')


# ── Patient Registration ────────────────────────────────────────

def register_patient(full_name, email, phone, password,
                      gender, date_of_birth,
                      security_question, security_answer,
                      address=None):
    existing = execute_query(
        "SELECT id FROM users WHERE email=%s",
        (email.strip().lower(),), fetch='one'
    )
    if existing:
        return False, "An account with this email already exists."
    try:
        uid = execute_query(
            """
            INSERT INTO users
                (clinic_id, full_name, email, phone, password_hash,
                 role, gender, date_of_birth, address,
                 security_question, security_answer,
                 approval_status, registration_type)
            VALUES (NULL,%s,%s,%s,%s,'patient',%s,%s,%s,%s,%s,'approved','self_registered')
            """,
            (full_name.strip(), email.strip().lower(), phone.strip(),
             hash_password(password), gender, date_of_birth, address,
             security_question, security_answer.strip().lower())
        )
        return True, uid
    except Exception as e:
        return False, str(e)


# ── Clinic Self-Registration ────────────────────────────────────

def register_clinic(clinic_name, address, phone, email,
                    admin_name, admin_email, admin_password,
                    security_question, security_answer,
                    plan='trial', certificate_path=None):
    existing = execute_query(
        "SELECT id FROM users WHERE email=%s",
        (admin_email.strip().lower(),), fetch='one'
    )
    if existing:
        return False, "This admin email is already registered."

    try:
        slug = slugify(clinic_name)

        # Ensure unique slug
        base_slug = slug
        for i in range(2, 100):
            dup = execute_query(
                "SELECT id FROM clinics WHERE slug=%s", (slug,), fetch='one')
            if not dup:
                break
            slug = f"{base_slug}{i}"

        clinic_id = execute_query(
            """
            INSERT INTO clinics (name, address, phone, email,
                                 slug, subscription_plan, subscription_status,
                                 approval_status, certificate_path)
            VALUES (%s,%s,%s,%s,%s,%s,'trial','pending',%s)
            """,
            (clinic_name.strip(), address, phone, email, slug, plan,
             certificate_path)
        )
        activate_trial(clinic_id)

        uid = execute_query(
            """
            INSERT INTO users
                (clinic_id, full_name, email, phone, password_hash,
                 role, approval_status, registration_type,
                 security_question, security_answer)
            VALUES (%s,%s,%s,%s,%s,'clinic_admin','approved','self_registered',%s,%s)
            """,
            (clinic_id, admin_name.strip(),
             admin_email.strip().lower(), phone,
             hash_password(admin_password),
             security_question, security_answer.strip().lower())
        )

        user = execute_query(
            """
            SELECT u.*, c.name AS clinic_name, c.slug AS clinic_slug,
                   c.subscription_status, c.subscription_expiry,
                   c.approval_status AS clinic_approval_status
            FROM   users u JOIN clinics c ON c.id = u.clinic_id
            WHERE  u.id = %s
            """,
            (uid,), fetch='one'
        )

        # Notify admin by email (non-blocking)
        try:
            from utils.email_service import notify_admin_new_clinic
            notify_admin_new_clinic(
                clinic_name=clinic_name.strip(),
                clinic_email=admin_email.strip().lower(),
                admin_name=admin_name.strip(),
                phone=phone,
                certificate_path=certificate_path
            )
        except Exception as e:
            print(f"[Email] Could not send admin notification: {e}")

        return True, user
    except Exception as e:
        return False, str(e)


# ── Staff Account Creation (Admin only) ────────────────────────

def create_staff(clinic_id, full_name, email, phone, password, role,
                 gender=None, date_of_birth=None,
                 security_question=None, security_answer=None):
    """
    Admin creates all staff accounts.
    Email is the auto-generated staff email.
    Generated email is stored separately; staff log in with it.
    """
    if role not in ('receptionist', 'clinic_admin', 'doctor'):
        return False, "Invalid role."

    # Get clinic slug
    clinic = execute_query(
        "SELECT slug FROM clinics WHERE id=%s", (clinic_id,), fetch='one')
    if not clinic:
        return False, "Clinic not found."

    slug = clinic['slug']
    gen_email = generate_staff_email(full_name, slug)

    # Check no collision on provided email either
    if email and email.strip():
        existing = execute_query(
            "SELECT id FROM users WHERE email=%s",
            (email.strip().lower(),), fetch='one')
        if existing:
            return False, "Personal email already registered."

    try:
        uid = execute_query(
            """
            INSERT INTO users
                (clinic_id, full_name, email, generated_email,
                 phone, password_hash, role, gender, date_of_birth,
                 approval_status, registration_type,
                 security_question, security_answer)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'approved','admin_created',%s,%s)
            """,
            (clinic_id,
             full_name.strip(),
             email.strip().lower() if email else gen_email,
             gen_email,
             phone.strip() if phone else '',
             hash_password(password),
             role, gender, date_of_birth,
             security_question,
             security_answer.strip().lower() if security_answer else None)
        )
        return True, {'user_id': uid, 'generated_email': gen_email}
    except Exception as e:
        return False, str(e)


def ensure_super_admin():
    admin = execute_query(
        "SELECT id, password_hash FROM users WHERE role='super_admin' LIMIT 1",
        fetch='one')
    if admin and 'placeholder' in admin['password_hash']:
        execute_query(
            "UPDATE users SET password_hash=%s WHERE id=%s",
            (hash_password("Admin@123"), admin['id'])
        )
        print("[MediQueue] Super admin initialized → Admin@123")