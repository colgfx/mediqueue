# ============================================================
#  MediQueue - Forgot Password Dialog
# ============================================================

import customtkinter as ctk
from utils.helpers import *
from controllers.auth_controller import (
    get_security_question, verify_security_answer, reset_password
)

SECURITY_QUESTIONS = [
    "What is the name of your first pet?",
    "What city were you born in?",
    "What is your mother's maiden name?",
    "What was the name of your primary school?",
    "What is your favourite childhood movie?",
    "What street did you grow up on?",
    "What was your childhood nickname?",
]


def open_forgot_password(parent):
    """Opens the 3-step forgot password flow as a dialog."""
    dlg = Dialog(parent, "Reset Password", width=480, height=400)

    # ── Step 1: Enter email ───────────────────────────────────
    state = {'step': 1, 'user_id': None}

    def show_step1():
        for w in dlg.body.winfo_children():
            w.destroy()

        ctk.CTkLabel(dlg.body, text="Step 1 of 3  —  Enter your email",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0,4))
        ctk.CTkLabel(dlg.body,
                     text="Enter the email address linked to your account.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,16))

        email_f = FormField(dlg.body, "Email Address", "you@example.com", width=430)
        email_f.pack(fill="x", pady=(0,20))

        def next_step():
            email = email_f.get().strip()
            if not email:
                alert_error("Enter your email."); return
            question = get_security_question(email)
            if not question:
                alert_error("No account found with this email, or no security question was set.\nContact your admin to reset your password.")
                return
            state['email'] = email
            state['question'] = question
            show_step2()

        PrimaryBtn(dlg.body, text="Next →", command=next_step).pack(fill="x")

    # ── Step 2: Answer security question ─────────────────────

    def show_step2():
        for w in dlg.body.winfo_children():
            w.destroy()

        ctk.CTkLabel(dlg.body, text="Step 2 of 3  —  Answer your security question",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0,4))

        q_card = ctk.CTkFrame(dlg.body, fg_color=COLORS["bg"], corner_radius=8)
        q_card.pack(fill="x", pady=(0,16))
        ctk.CTkLabel(q_card, text=state['question'],
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text"],
                     wraplength=420).pack(padx=16, pady=12)

        answer_f = FormField(dlg.body, "Your Answer", "Type your answer here", width=430)
        answer_f.pack(fill="x", pady=(0,20))

        def verify():
            ok, result = verify_security_answer(state['email'], answer_f.get())
            if not ok:
                alert_error(result); return
            state['user_id'] = result
            show_step3()

        btn_row = ctk.CTkFrame(dlg.body, fg_color="transparent")
        btn_row.pack(fill="x")
        GhostBtn(btn_row, text="← Back", width=100,
                 command=show_step1).pack(side="left", padx=(0,10))
        PrimaryBtn(btn_row, text="Verify →",
                   command=verify).pack(side="left", fill="x", expand=True)

    # ── Step 3: Set new password ──────────────────────────────

    def show_step3():
        for w in dlg.body.winfo_children():
            w.destroy()

        ctk.CTkLabel(dlg.body, text="Step 3 of 3  —  Set your new password",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0,4))
        ctk.CTkLabel(dlg.body,
                     text="Identity verified! Choose a new password.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["success"]).pack(anchor="w", pady=(0,16))

        new_pass_f  = FormField(dlg.body, "New Password",     "Min 8 characters", show="•", width=430)
        new_pass_f.pack(fill="x", pady=(0,12))
        conf_pass_f = FormField(dlg.body, "Confirm Password", "Repeat password",  show="•", width=430)
        conf_pass_f.pack(fill="x", pady=(0,20))

        def do_reset():
            pw1 = new_pass_f.get()
            pw2 = conf_pass_f.get()
            if len(pw1) < 8:
                alert_error("Password must be at least 8 characters."); return
            if pw1 != pw2:
                alert_error("Passwords do not match."); return
            ok, msg = reset_password(state['user_id'], pw1)
            if ok:
                dlg.destroy()
                alert_success("Password reset successfully! You can now sign in.")
            else:
                alert_error(msg)

        PrimaryBtn(dlg.body, text="Reset Password ✅", command=do_reset).pack(fill="x")

    show_step1()