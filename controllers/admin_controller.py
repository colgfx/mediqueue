# ============================================================
#  MediQueue - Admin Controller
# ============================================================

from datetime import datetime
from database.connection import execute_query
from controllers.auth_controller import hash_password


# ── Activity Logging ───────────────────────────────────────────

def log_activity(user_id, action, description, clinic_id=None):
    try:
        execute_query(
            """
            INSERT INTO activity_log (user_id, clinic_id, action, description)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, clinic_id, action, description)
        )
    except Exception:
        pass  # Never crash on logging


# ── Notifications ──────────────────────────────────────────────

def create_notification(user_id, title, message, notif_type='system'):
    try:
        execute_query(
            """
            INSERT INTO notifications (user_id, title, message, type)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, title, message, notif_type)
        )
    except Exception:
        pass


def get_notifications(user_id, limit=20):
    return execute_query(
        """
        SELECT * FROM notifications
        WHERE  user_id = %s
        ORDER  BY created_at DESC
        LIMIT  %s
        """,
        (user_id, limit), fetch='all'
    ) or []


def mark_notifications_read(user_id):
    execute_query(
        "UPDATE notifications SET is_read=TRUE WHERE user_id=%s",
        (user_id,)
    )


def get_unread_count(user_id):
    row = execute_query(
        "SELECT COUNT(*) AS cnt FROM notifications WHERE user_id=%s AND is_read=FALSE",
        (user_id,), fetch='one'
    )
    return row['cnt'] if row else 0


# ── Public Clinics (Landing Page) ──────────────────────────────

def get_public_clinics(search=None):
    base = """
        SELECT c.id, c.name, c.address, c.phone, c.email,
               c.subscription_plan, c.subscription_status, c.subscription_expiry,
               c.slug,
               COUNT(DISTINCT d.id)   AS doctor_count,
               GROUP_CONCAT(DISTINCT s.name ORDER BY s.name SEPARATOR '|') AS services
        FROM   clinics c
        LEFT   JOIN clinic_services cs ON cs.clinic_id=c.id AND cs.is_active=TRUE
        LEFT   JOIN specializations  s  ON s.id=cs.specialization_id
        LEFT   JOIN doctors          d  ON d.clinic_id=c.id
        LEFT   JOIN users            u  ON u.id=d.user_id AND u.is_active=TRUE
        WHERE  c.is_active=TRUE
          AND  c.deleted_at IS NULL
          AND  c.approval_status = 'approved'
          AND  c.subscription_status IN ('trial','active')
    """
    params = []
    if search:
        base += " AND c.name LIKE %s"
        params.append(f"%{search}%")
    base += " GROUP BY c.id ORDER BY c.name"
    return execute_query(base, tuple(params) if params else None, fetch='all')


# ── Clinic Services ────────────────────────────────────────────

def get_clinic_services(clinic_id):
    return execute_query(
        """
        SELECT cs.id, s.id AS specialization_id, s.name,
               cs.description, cs.is_active
        FROM   clinic_services cs
        JOIN   specializations s ON s.id=cs.specialization_id
        WHERE  cs.clinic_id=%s AND cs.is_active=TRUE
        ORDER  BY s.name
        """,
        (clinic_id,), fetch='all'
    ) or []


def add_clinic_service(clinic_id, specialization_id, description=None):
    try:
        execute_query(
            """
            INSERT INTO clinic_services (clinic_id, specialization_id, description)
            VALUES (%s,%s,%s)
            ON DUPLICATE KEY UPDATE is_active=TRUE,
            description=VALUES(description)
            """,
            (clinic_id, specialization_id, description)
        )
        return True, "Service added."
    except Exception as e:
        return False, str(e)


def remove_clinic_service(clinic_id, specialization_id):
    execute_query(
        """
        UPDATE clinic_services SET is_active=FALSE
        WHERE clinic_id=%s AND specialization_id=%s
        """,
        (clinic_id, specialization_id)
    )


# ── Clinics (CRUD) ─────────────────────────────────────────────

def get_all_clinics(include_deleted=False, approved_only=False):
    conditions = []
    if not include_deleted:
        conditions.append("deleted_at IS NULL")
    if approved_only:
        conditions.append("approval_status = 'approved'")
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    return execute_query(
        f"SELECT * FROM clinics {where} ORDER BY name",
        fetch='all'
    ) or []


def get_clinic(clinic_id):
    return execute_query(
        "SELECT * FROM clinics WHERE id=%s", (clinic_id,), fetch='one')


def create_clinic(name, address=None, phone=None, email=None):
    try:
        cid = execute_query(
            "INSERT INTO clinics (name,address,phone,email) VALUES (%s,%s,%s,%s)",
            (name.strip(), address, phone, email)
        )
        return True, cid
    except Exception as e:
        return False, str(e)


def update_clinic(clinic_id, name, address, phone, email):
    try:
        execute_query(
            """
            UPDATE clinics SET name=%s, address=%s, phone=%s, email=%s
            WHERE id=%s
            """,
            (name, address, phone, email, clinic_id)
        )
        return True, "Clinic updated."
    except Exception as e:
        return False, str(e)


def soft_delete_clinic(clinic_id, deleted_by_user_id, reason=""):
    """
    Soft-deletes a clinic. All historical data is preserved.
    Patients served count is maintained in platform_stats.
    """
    try:
        # Snapshot clinic name onto all its appointments before deleting
        execute_query(
            """
            UPDATE appointments a
            JOIN   clinics c ON c.id = a.clinic_id
            SET    a.clinic_name_snapshot = c.name
            WHERE  a.clinic_id = %s
            """,
            (clinic_id,)
        )

        # Update platform stats to lock in patient count before removal
        _update_platform_patient_count()

        # Soft delete — set deleted_at
        execute_query(
            """
            UPDATE clinics SET
                deleted_at      = NOW(),
                deleted_by      = %s,
                deletion_reason = %s,
                is_active       = FALSE
            WHERE id = %s
            """,
            (deleted_by_user_id, reason, clinic_id)
        )

        # Deactivate all staff accounts for this clinic
        execute_query(
            "UPDATE users SET is_active=FALSE WHERE clinic_id=%s",
            (clinic_id,)
        )

        log_activity(deleted_by_user_id, 'clinic_deleted',
                     f"Clinic ID {clinic_id} deleted. Reason: {reason}",
                     clinic_id)
        return True, "Clinic deleted. All historical data is preserved."
    except Exception as e:
        return False, str(e)


def restore_clinic(clinic_id):
    """Restore a soft-deleted clinic."""
    try:
        execute_query(
            """
            UPDATE clinics SET
                deleted_at=NULL, deleted_by=NULL,
                deletion_reason=NULL, is_active=TRUE
            WHERE id=%s
            """,
            (clinic_id,)
        )
        execute_query(
            "UPDATE users SET is_active=TRUE WHERE clinic_id=%s",
            (clinic_id,)
        )
        return True, "Clinic restored."
    except Exception as e:
        return False, str(e)


def _update_platform_patient_count():
    """Record current patient count into platform_stats for permanence."""
    try:
        row = execute_query(
            "SELECT COUNT(*) AS cnt FROM users WHERE role='patient'",
            fetch='one'
        )
        count = row['cnt'] if row else 0
        execute_query(
            "INSERT INTO platform_stats (total_patients_ever) VALUES (%s)",
            (count,)
        )
    except Exception:
        pass


def get_total_patients_ever():
    """
    Returns the all-time patient count — never drops even after clinic deletions.
    Falls back gracefully if platform_stats table doesn't exist yet.
    """
    try:
        snap = execute_query(
            "SELECT MAX(total_patients_ever) AS cnt FROM platform_stats",
            fetch='one'
        )
        snap_count = snap['cnt'] if snap and snap['cnt'] else 0
    except Exception:
        snap_count = 0

    try:
        current = execute_query(
            "SELECT COUNT(*) AS cnt FROM users WHERE role='patient'",
            fetch='one'
        )
        current_count = current['cnt'] if current else 0
    except Exception:
        current_count = 0

    return max(snap_count, current_count)


def get_global_stats():
    stats = {}
    queries = [
        ('clinics',
         "SELECT COUNT(*) AS cnt FROM clinics WHERE is_active=TRUE AND deleted_at IS NULL"),
        ('doctors',
         "SELECT COUNT(*) AS cnt FROM doctors d JOIN users u ON u.id=d.user_id WHERE u.is_active=TRUE"),
        ('appointments',
         "SELECT COUNT(*) AS cnt FROM appointments"),
    ]
    for key, query in queries:
        try:
            row = execute_query(query, fetch='one')
            stats[key] = row['cnt'] if row else 0
        except Exception:
            stats[key] = 0

    stats['patients'] = get_total_patients_ever()
    return stats

# ── Staff ──────────────────────────────────────────────────────

def get_clinic_staff(clinic_id):
    return execute_query(
        """
        SELECT id, full_name, email, generated_email, phone,
               role, gender, is_active, approval_status, created_at
        FROM   users
        WHERE  clinic_id=%s
          AND  role IN ('clinic_admin','receptionist','doctor')
        ORDER  BY role, full_name
        """,
        (clinic_id,), fetch='all'
    ) or []


def toggle_user_status(user_id, is_active):
    execute_query(
        "UPDATE users SET is_active=%s WHERE id=%s", (is_active, user_id))


def reset_user_password(user_id, new_password):
    try:
        execute_query(
            "UPDATE users SET password_hash=%s WHERE id=%s",
            (hash_password(new_password), user_id)
        )
        return True, "Password reset."
    except Exception as e:
        return False, str(e)


# ── Pending Doctors ────────────────────────────────────────────

def get_pending_doctors(clinic_id):
    return execute_query(
        """
        SELECT u.id AS user_id, u.full_name, u.email,
               u.generated_email, u.phone, u.created_at,
               d.id AS doctor_id, d.specialization_id,
               d.license_number, s.name AS specialization
        FROM   users u
        JOIN   doctors d ON d.user_id=u.id
        JOIN   specializations s ON s.id=d.specialization_id
        WHERE  u.clinic_id=%s AND u.role='doctor'
          AND  u.approval_status='pending'
        ORDER  BY u.created_at DESC
        """,
        (clinic_id,), fetch='all'
    ) or []


def approve_doctor(user_id, doctor_id):
    try:
        execute_query(
            "UPDATE users SET is_active=TRUE, approval_status='approved' WHERE id=%s",
            (user_id,)
        )
        execute_query(
            "UPDATE doctors SET is_accepting_patients=TRUE WHERE id=%s",
            (doctor_id,)
        )
        return True, "Doctor approved."
    except Exception as e:
        return False, str(e)


def reject_doctor(user_id):
    try:
        execute_query(
            "UPDATE users SET approval_status='rejected' WHERE id=%s", (user_id,))
        return True, "Doctor request rejected."
    except Exception as e:
        return False, str(e)


# ── Statistics ─────────────────────────────────────────────────

def get_clinic_stats(clinic_id):
    stats = {}
    rows = execute_query(
        """
        SELECT status, COUNT(*) AS cnt
        FROM   appointments WHERE clinic_id=%s GROUP BY status
        """,
        (clinic_id,), fetch='all'
    ) or []
    for r in rows:
        stats[r['status']] = r['cnt']

    for key, query, params in [
        ('doctors',
         "SELECT COUNT(*) AS cnt FROM doctors WHERE clinic_id=%s",
         (clinic_id,)),
        ('receptionists',
         "SELECT COUNT(*) AS cnt FROM users WHERE clinic_id=%s AND role='receptionist' AND is_active=TRUE",
         (clinic_id,)),
        ('patients',
         "SELECT COUNT(DISTINCT patient_id) AS cnt FROM appointments WHERE clinic_id=%s",
         (clinic_id,)),
        ('pending_docs',
         "SELECT COUNT(*) AS cnt FROM users WHERE clinic_id=%s AND role='doctor' AND approval_status='pending'",
         (clinic_id,)),
        ('today_appointments',
         "SELECT COUNT(*) AS cnt FROM appointments WHERE clinic_id=%s AND confirmed_date=CURDATE() AND status='confirmed'",
         (clinic_id,)),
    ]:
        row = execute_query(query, params, fetch='one')
        stats[key] = row['cnt'] if row else 0

    return stats


def get_global_stats():
    stats = {}
    for key, query in [
        ('clinics',      "SELECT COUNT(*) AS cnt FROM clinics WHERE is_active=TRUE AND deleted_at IS NULL"),
        ('doctors',      "SELECT COUNT(*) AS cnt FROM doctors d JOIN users u ON u.id=d.user_id WHERE u.is_active=TRUE"),
        ('appointments', "SELECT COUNT(*) AS cnt FROM appointments"),
    ]:
        row = execute_query(query, fetch='one')
        stats[key] = row['cnt'] if row else 0

    stats['patients'] = get_total_patients_ever()
    return stats


def get_recent_activity(clinic_id, limit=10):
    return execute_query(
        """
        SELECT al.*, u.full_name AS actor
        FROM   activity_log al
        LEFT   JOIN users u ON u.id=al.user_id
        WHERE  al.clinic_id=%s
        ORDER  BY al.created_at DESC
        LIMIT  %s
        """,
        (clinic_id, limit), fetch='all'
    ) or []


def get_appointments_trend(clinic_id, days=7):
    """Return appointment counts per day for the last N days."""
    return execute_query(
        """
        SELECT DATE(requested_at) AS day, COUNT(*) AS cnt
        FROM   appointments
        WHERE  clinic_id=%s
          AND  requested_at >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        GROUP  BY DATE(requested_at)
        ORDER  BY day
        """,
        (clinic_id, days), fetch='all'
    ) or []

# ── Clinic Approval Workflow ────────────────────────────────────

def get_pending_clinics():
    """Return clinics awaiting certificate review."""
    return execute_query(
        """
        SELECT c.id, c.name, c.email, c.phone, c.address,
               c.certificate_path, c.created_at,
               u.full_name AS admin_name, u.email AS admin_email
        FROM   clinics c
        LEFT   JOIN users u ON u.clinic_id = c.id AND u.role = 'clinic_admin'
        WHERE  c.approval_status = 'pending'
          AND  c.deleted_at IS NULL
        ORDER  BY c.created_at ASC
        """,
        fetch='all'
    ) or []


def approve_clinic(clinic_id: int, approver_id: int):
    """Approve a clinic and notify them by email."""
    clinic = execute_query(
        """
        SELECT c.name, c.email,
               u.full_name AS admin_name, u.email AS admin_email
        FROM   clinics c
        LEFT   JOIN users u ON u.clinic_id = c.id AND u.role = 'clinic_admin'
        WHERE  c.id = %s
        """,
        (clinic_id,), fetch='one'
    )
    if not clinic:
        return False, "Clinic not found."
    try:
        execute_query(
            """
            UPDATE clinics
            SET    approval_status = 'approved',
                   is_active       = TRUE,
                   approved_at     = NOW()
            WHERE  id = %s
            """,
            (clinic_id,)
        )
        log_activity(approver_id, 'approve_clinic',
                     f"Approved clinic: {clinic['name']}", clinic_id)
        # Send approval email
        try:
            from utils.email_service import notify_clinic_approved
            notify_clinic_approved(
                clinic_email=clinic.get('admin_email') or clinic['email'],
                clinic_name=clinic['name'],
                admin_name=clinic.get('admin_name', 'Admin')
            )
        except Exception as e:
            print(f"[Email] Approval email failed: {e}")
        return True, f"Clinic '{clinic['name']}' approved successfully."
    except Exception as e:
        return False, str(e)


def reject_clinic(clinic_id: int, approver_id: int, reason: str):
    """Reject a clinic registration and notify them by email."""
    clinic = execute_query(
        """
        SELECT c.name, c.email,
               u.full_name AS admin_name, u.email AS admin_email
        FROM   clinics c
        LEFT   JOIN users u ON u.clinic_id = c.id AND u.role = 'clinic_admin'
        WHERE  c.id = %s
        """,
        (clinic_id,), fetch='one'
    )
    if not clinic:
        return False, "Clinic not found."
    try:
        execute_query(
            """
            UPDATE clinics
            SET    approval_status = 'rejected',
                   is_active       = FALSE,
                   approval_note   = %s
            WHERE  id = %s
            """,
            (reason, clinic_id)
        )
        log_activity(approver_id, 'reject_clinic',
                     f"Rejected clinic: {clinic['name']} — {reason}", clinic_id)
        try:
            from utils.email_service import notify_clinic_rejected
            notify_clinic_rejected(
                clinic_email=clinic.get('admin_email') or clinic['email'],
                clinic_name=clinic['name'],
                admin_name=clinic.get('admin_name', 'Admin'),
                reason=reason
            )
        except Exception as e:
            print(f"[Email] Rejection email failed: {e}")
        return True, f"Clinic '{clinic['name']}' rejected."
    except Exception as e:
        return False, str(e)
