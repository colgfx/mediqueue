# ============================================================
#  MediQueue - Email Service (Gmail SMTP)
# ============================================================

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os

# ── Configuration ──────────────────────────────────────────────
SENDER_EMAIL    = "braydenaristide@gmail.com"
# ⚠️  TO ENABLE EMAILS:
#   1. Go to https://myaccount.google.com/security
#   2. Enable 2-Step Verification if not already on
#   3. Search "App passwords" → Create one for "MediQueue"
#   4. Paste the 16-character code below (no spaces)
SENDER_PASSWORD = ""          # e.g. "abcdabcdabcdabcd"
ADMIN_EMAIL     = "braydenaristide@gmail.com"
APP_NAME        = "MediQueue"


def _send(to_email: str, subject: str, html_body: str,
          attachment_path: str = None) -> tuple[bool, str]:
    """
    Core send helper. Returns (True, '') on success or (False, error) on failure.
    If SENDER_PASSWORD is blank the email is skipped silently (dev mode).
    """
    if not SENDER_PASSWORD:
        print(f"[Email] (dev-mode, no password set) → {to_email}: {subject}")
        return True, ""

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{APP_NAME} <{SENDER_EMAIL}>"
        msg["To"]      = to_email

        msg.attach(MIMEText(html_body, "html"))

        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(attachment_path)}"
            )
            msg.attach(part)

        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, to_email, msg.as_string())

        return True, ""
    except Exception as e:
        print(f"[Email] Failed → {to_email}: {e}")
        return False, str(e)


# ── Templates ──────────────────────────────────────────────────

def _base_html(title: str, body_html: str) -> str:
    return f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#F0F4F8;font-family:Helvetica,Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center" style="padding:40px 20px;">
      <table width="600" cellpadding="0" cellspacing="0"
             style="background:#fff;border-radius:12px;overflow:hidden;
                    box-shadow:0 4px 20px rgba(0,0,0,.08);">
        <!-- Header -->
        <tr><td style="background:#0B4F6C;padding:28px 36px;">
          <p style="margin:0;color:#fff;font-size:22px;font-weight:bold;">
            🏥&nbsp; {APP_NAME}
          </p>
          <p style="margin:6px 0 0;color:#A8D4E8;font-size:13px;">
            Clinic Appointment Management Platform
          </p>
        </td></tr>
        <!-- Body -->
        <tr><td style="padding:36px;">
          <h2 style="margin:0 0 20px;color:#1A2330;font-size:20px;">{title}</h2>
          {body_html}
        </td></tr>
        <!-- Footer -->
        <tr><td style="background:#F0F4F8;padding:18px 36px;
                        border-top:1px solid #CED6DE;text-align:center;">
          <p style="margin:0;color:#5A6A7A;font-size:11px;">
            © {APP_NAME} · This is an automated message, please do not reply directly.
          </p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body>
</html>
"""


# ── Public API ─────────────────────────────────────────────────

def notify_admin_new_clinic(clinic_name: str, clinic_email: str,
                            admin_name: str, phone: str,
                            certificate_path: str = None) -> tuple[bool, str]:
    """
    Notify braydenaristide@gmail.com that a new clinic has registered
    and is awaiting certificate review.
    """
    body = f"""
<p style="color:#5A6A7A;font-size:14px;line-height:1.7;">
  A new clinic has registered on <strong>{APP_NAME}</strong> and is
  pending your review and approval.
</p>
<table style="width:100%;border-collapse:collapse;margin:20px 0;">
  <tr style="background:#F0F4F8;">
    <td style="padding:10px 14px;font-weight:bold;color:#1A2330;width:40%;">Clinic Name</td>
    <td style="padding:10px 14px;color:#1A2330;">{clinic_name}</td>
  </tr>
  <tr>
    <td style="padding:10px 14px;font-weight:bold;color:#1A2330;">Admin Name</td>
    <td style="padding:10px 14px;color:#1A2330;">{admin_name}</td>
  </tr>
  <tr style="background:#F0F4F8;">
    <td style="padding:10px 14px;font-weight:bold;color:#1A2330;">Clinic Email</td>
    <td style="padding:10px 14px;color:#1A2330;">{clinic_email}</td>
  </tr>
  <tr>
    <td style="padding:10px 14px;font-weight:bold;color:#1A2330;">Phone</td>
    <td style="padding:10px 14px;color:#1A2330;">{phone}</td>
  </tr>
</table>
{"<p style='color:#E05C2A;font-size:13px;'><strong>📎 Certificate attached to this email.</strong></p>" if certificate_path else "<p style='color:#D94040;font-size:13px;'>⚠️ No certificate was uploaded.</p>"}
<p style="color:#5A6A7A;font-size:13px;line-height:1.6;margin-top:16px;">
  Please log in to the <strong>{APP_NAME}</strong> super-admin panel,
  navigate to <em>Pending Clinics</em>, and review the certificate before
  approving or rejecting this registration.
</p>
"""
    subject = f"[{APP_NAME}] New Clinic Registration Pending Review — {clinic_name}"
    return _send(ADMIN_EMAIL, subject,
                 _base_html("New Clinic Awaiting Approval", body),
                 certificate_path)


def notify_clinic_approved(clinic_email: str, clinic_name: str,
                           admin_name: str) -> tuple[bool, str]:
    body = f"""
<p style="color:#5A6A7A;font-size:14px;line-height:1.7;">
  Dear <strong>{admin_name}</strong>,
</p>
<p style="color:#5A6A7A;font-size:14px;line-height:1.7;">
  We are pleased to inform you that your clinic
  <strong>{clinic_name}</strong> has been
  <span style="color:#2D9E6B;font-weight:bold;">approved</span> on
  {APP_NAME}. Your account is now fully active.
</p>
<div style="background:#F0FFF8;border-left:4px solid #2D9E6B;
            padding:16px 20px;border-radius:6px;margin:20px 0;">
  <p style="margin:0;color:#1A2330;font-size:14px;">
    ✅ &nbsp;You can now log in to the clinic portal and start managing
    appointments, doctors, and patients.
  </p>
</div>
<p style="color:#5A6A7A;font-size:13px;line-height:1.6;">
  If you have any questions, please contact our support team.
</p>
"""
    subject = f"[{APP_NAME}] Your clinic '{clinic_name}' has been approved! 🎉"
    return _send(clinic_email, subject,
                 _base_html("Clinic Approved ✅", body))


def notify_clinic_rejected(clinic_email: str, clinic_name: str,
                            admin_name: str, reason: str) -> tuple[bool, str]:
    body = f"""
<p style="color:#5A6A7A;font-size:14px;line-height:1.7;">
  Dear <strong>{admin_name}</strong>,
</p>
<p style="color:#5A6A7A;font-size:14px;line-height:1.7;">
  After reviewing your registration for <strong>{clinic_name}</strong>,
  we are unable to approve it at this time.
</p>
<div style="background:#FFF8F8;border-left:4px solid #D94040;
            padding:16px 20px;border-radius:6px;margin:20px 0;">
  <p style="margin:0 0 6px;font-weight:bold;color:#D94040;font-size:13px;">
    Reason for rejection:
  </p>
  <p style="margin:0;color:#1A2330;font-size:14px;">{reason}</p>
</div>
<p style="color:#5A6A7A;font-size:13px;line-height:1.6;">
  You are welcome to re-register after addressing the issues above.
  If you believe this is an error, please contact our support team.
</p>
"""
    subject = f"[{APP_NAME}] Registration update for '{clinic_name}'"
    return _send(clinic_email, subject,
                 _base_html("Registration Update", body))
