# ============================================================
#  MediQueue - Admin Views (Clinic Admin + Super Admin)
# ============================================================

import customtkinter as ctk
from utils.helpers import *
from controllers.admin_controller import (
    get_all_clinics, create_clinic, get_clinic_staff,
    toggle_user_status, get_clinic_stats, get_global_stats,
    get_pending_doctors, approve_doctor, reject_doctor,
    get_clinic_services, add_clinic_service, remove_clinic_service,
    reset_user_password
)
from controllers.auth_controller import create_staff
from controllers.doctor_controller import create_doctor, get_all_specializations
from controllers.subscription_controller import (
    get_subscription, days_remaining, upgrade_plan, PLANS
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


class ClinicAdminView(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user      = user
        self.clinic_id = user['clinic_id']
        self.on_logout = on_logout
        self._build()
        self._show_page("dashboard")

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, fg_color=COLORS["sidebar"],
                          corner_radius=0, width=230)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(20, weight=1)

        logo = ctk.CTkFrame(sb, fg_color=COLORS["primary_dark"], height=72)
        logo.grid(row=0, column=0, sticky="ew"); logo.grid_propagate(False)
        ctk.CTkLabel(logo, text="🏥 MediQueue",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(sb, fg_color=COLORS["primary_light"], corner_radius=10)
        info.grid(row=1, column=0, padx=12, pady=8, sticky="ew")
        ctk.CTkLabel(info, text="🛠️",
                     font=ctk.CTkFont("Helvetica", 28)).pack(pady=(10,4))
        ctk.CTkLabel(info, text=self.user['full_name'],
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color="white", wraplength=190).pack()
        ctk.CTkLabel(info, text=f"Clinic Admin\n{self.user.get('clinic_name','')}",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8").pack(pady=(0,10))

        self.nav_btns = {}
        nav_items = [
            ("dashboard",    "🏠  Dashboard"),
            ("doctors",      "👨‍⚕️  Doctors"),
            ("receptionists","🗂️  Receptionists"),
            ("pending",      "⏳  Pending Doctors"),
            ("services",     "🔬  Our Services"),
            ("appointments", "📅  All Appointments"),
            ("subscription", "💳  Subscription"),
            ("settings",     "⚙️  Clinic Settings"),
        ]
        for i, (page, label) in enumerate(nav_items, start=2):
            btn = SidebarBtn(sb, text=label, width=206,
                             command=lambda p=page: self._show_page(p))
            btn.grid(row=i, column=0, padx=12, pady=2, sticky="ew")
            self.nav_btns[page] = btn

        SidebarBtn(sb, text="🚪  Sign Out", width=206,
                   command=self.on_logout).grid(
            row=30, column=0, padx=12, pady=(0,20), sticky="ew")

    def _show_page(self, page):
        for k, btn in self.nav_btns.items():
            btn.configure(fg_color=COLORS["primary_light"] if k == page else "transparent")
        for w in self.content.winfo_children():
            w.destroy()
        pages = {
            "dashboard":    self._page_dashboard,
            "doctors":      self._page_doctors,
            "receptionists":self._page_receptionists,
            "pending":      self._page_pending_doctors,
            "services":     self._page_services,
            "appointments": self._page_appointments,
            "subscription": self._page_subscription,
            "settings":     self._page_settings,
        }
        pages.get(page, self._page_dashboard)()

    # ── Dashboard ─────────────────────────────────────────────

    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        ctk.CTkLabel(frame, text="Clinic Admin Dashboard",
                     font=ctk.CTkFont("Helvetica", 26, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(frame, text=self.user.get('clinic_name',''),
                     font=ctk.CTkFont("Helvetica", 14),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,16))

        # Subscription banner
        sub  = get_subscription(self.clinic_id)
        days = days_remaining(self.clinic_id)
        if sub:
            plan_name = PLANS.get(sub['subscription_plan'], {}).get('name', 'Trial')
            bg = COLORS["confirmed"] if days > 7 else COLORS["warning"] if days > 0 else COLORS["danger"]
            banner = ctk.CTkFrame(frame, fg_color=bg, corner_radius=10)
            banner.pack(fill="x", pady=(0,20))
            row = ctk.CTkFrame(banner, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=12)
            ctk.CTkLabel(row,
                         text=f"💳  {plan_name} Plan  •  {days} days remaining  •  Expires: {sub['subscription_expiry']}",
                         font=ctk.CTkFont("Helvetica", 13, "bold"),
                         text_color="white").pack(side="left")
            GhostBtn(row, text="Manage →", height=30, width=100,
                     command=lambda: self._show_page("subscription")).pack(side="right")

        stats = get_clinic_stats(self.clinic_id)
        sf = ctk.CTkFrame(frame, fg_color="transparent")
        sf.pack(fill="x", pady=(0,24))
        sf.grid_columnconfigure((0,1,2,3,4), weight=1)
        for col, (label, val, icon, color) in enumerate([
            ("Doctors",       stats.get('doctors',0),       "👨‍⚕️", COLORS["primary"]),
            ("Receptionists", stats.get('receptionists',0), "🗂️",  COLORS["primary_light"]),
            ("Patients",      stats.get('patients',0),      "🧑",  COLORS["accent"]),
            ("Pending",       stats.get('pending',0),       "⏳",  COLORS["pending"]),
            ("Completed",     stats.get('completed',0),     "✅",  COLORS["confirmed"]),
        ]):
            StatCard(sf, label=label, value=val, icon=icon,
                     color=color).grid(row=0, column=col, padx=5, sticky="nsew")

        # Pending doctors alert
        pending_docs = stats.get('pending_docs', 0)
        if pending_docs > 0:
            al = ctk.CTkFrame(frame, fg_color=COLORS["warning"], corner_radius=10)
            al.pack(fill="x", pady=(0,16))
            row = ctk.CTkFrame(al, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=12)
            ctk.CTkLabel(row,
                         text=f"⏳  {pending_docs} doctor account(s) pending approval",
                         font=ctk.CTkFont("Helvetica", 13, "bold"),
                         text_color="white").pack(side="left")
            GhostBtn(row, text="Review →", height=30, width=100,
                     command=lambda: self._show_page("pending")).pack(side="right")

        SectionTitle(frame, "Quick Actions").pack(anchor="w", pady=(0,12))
        qa = ctk.CTkFrame(frame, fg_color="transparent"); qa.pack(anchor="w")
        PrimaryBtn(qa, text="+ Add Doctor",
                   command=lambda: self._show_page("doctors")).pack(side="left", padx=(0,8))
        AccentBtn(qa, text="+ Add Receptionist",
                  command=lambda: self._show_page("receptionists")).pack(side="left", padx=(0,8))
        GhostBtn(qa, text="🔬 Manage Services",
                 command=lambda: self._show_page("services")).pack(side="left")

    # ── Doctors ───────────────────────────────────────────────

    def _page_doctors(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        hdr = ctk.CTkFrame(frame, fg_color="transparent"); hdr.pack(fill="x", pady=(0,12))
        SectionTitle(hdr, "👨‍⚕️ Doctors").pack(side="left")
        PrimaryBtn(hdr, text="+ Add Doctor",
                   command=self._open_add_doctor, width=140).pack(side="right")

        # Info box
        info = ctk.CTkFrame(frame, fg_color=COLORS["bg"], corner_radius=8)
        info.pack(fill="x", pady=(0,16))
        ctk.CTkLabel(info,
                     text="ℹ️  Doctor accounts are created here. A system email is auto-generated and shown after creation. Share it with the doctor — they use it to log in from this clinic's page.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     wraplength=800).pack(padx=16, pady=10)

        staff   = get_clinic_staff(self.clinic_id) or []
        doctors = [s for s in staff if s['role'] == 'doctor']

        if not doctors:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No doctors added yet. Click '+ Add Doctor' above.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for d in doctors: self._staff_card(frame, d)

    def _open_add_doctor(self):
        dlg = Dialog(self, "Add Doctor Account", width=520, height=620)
        body = dlg.body

        ctk.CTkLabel(body, text="A staff email will be auto-generated after you click Add.",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,12))

        name_f = FormField(body, "Full Name",    "Dr. Jane Smith",   width=470); name_f.pack(fill="x",  pady=(0,10))
        phone_f= FormField(body, "Phone",        "+250 7XX XXX XXX", width=470); phone_f.pack(fill="x", pady=(0,10))
        pass_f = FormField(body, "Temporary Password", "Min 8 chars", show="•", width=470); pass_f.pack(fill="x",  pady=(0,10))
        lic_f  = FormField(body, "License No. (optional)", "MED-XXXX", width=470); lic_f.pack(fill="x",   pady=(0,10))

        specs    = get_all_specializations() or []
        spec_map = {s['name']: s['id'] for s in specs}
        ctk.CTkLabel(body, text="Specialization",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        spec_menu = ctk.CTkOptionMenu(body, values=[s['name'] for s in specs],
                                       width=470, height=38,
                                       fg_color=COLORS["surface"],
                                       button_color=COLORS["primary"],
                                       text_color=COLORS["text"],
                                       font=ctk.CTkFont("Helvetica", 13))
        spec_menu.pack(anchor="w", pady=(0,10))

        ctk.CTkLabel(body, text="Security Question for Doctor",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        sec_q = ctk.CTkOptionMenu(body, values=SECURITY_QUESTIONS,
                                   width=470, height=38,
                                   fg_color=COLORS["surface"],
                                   button_color=COLORS["primary"],
                                   text_color=COLORS["text"],
                                   font=ctk.CTkFont("Helvetica", 12))
        sec_q.pack(anchor="w", pady=(0,10))
        sec_a = FormField(body, "Answer", "Doctor's answer", width=470)
        sec_a.pack(fill="x", pady=(0,16))

        def submit():
            name = name_f.get().strip()
            pw   = pass_f.get()
            if not all([name, pw, sec_a.get()]):
                alert_error("Fill in all required fields."); return
            if len(pw) < 8:
                alert_error("Password must be at least 8 characters."); return

            ok, result = create_staff(
                self.clinic_id, name, '', phone_f.get().strip(), pw, 'doctor',
                security_question=sec_q.get(),
                security_answer=sec_a.get().strip()
            )
            if not ok: alert_error(result); return

            uid       = result['user_id']
            gen_email = result['generated_email']

            ok2, did = create_doctor(
                uid, self.clinic_id, spec_map[spec_menu.get()],
                lic_f.get().strip() or None
            )
            if not ok2: alert_error(did); return

            dlg.destroy()
            # Show the generated email clearly
            success_dlg = Dialog(self, "Doctor Added ✅", width=500, height=280)
            ctk.CTkLabel(success_dlg.body,
                         text=f"Dr. {name} has been added successfully!",
                         font=ctk.CTkFont("Helvetica", 15, "bold"),
                         text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(success_dlg.body,
                         text="Share these login credentials with the doctor:",
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=(8,16))

            for label, value in [("Staff Email", gen_email), ("Password", pw)]:
                row = ctk.CTkFrame(success_dlg.body, fg_color=COLORS["bg"],
                                   corner_radius=8)
                row.pack(fill="x", pady=4)
                ctk.CTkLabel(row, text=label,
                             font=ctk.CTkFont("Helvetica", 12, "bold"),
                             text_color=COLORS["text_muted"],
                             width=120, anchor="w").pack(side="left", padx=12, pady=10)
                ctk.CTkLabel(row, text=value,
                             font=ctk.CTkFont("Courier New", 13, "bold"),
                             text_color=COLORS["primary"]).pack(side="left")

            ctk.CTkLabel(success_dlg.body,
                         text="The doctor logs in from this clinic's page using the above email.",
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["text_muted"],
                         wraplength=450).pack(pady=(12,0))
            self._show_page("doctors")

        PrimaryBtn(body, text="Add Doctor & Generate Email ✅",
                   command=submit).pack(fill="x")

    # ── Receptionists ─────────────────────────────────────────

    def _page_receptionists(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        hdr = ctk.CTkFrame(frame, fg_color="transparent"); hdr.pack(fill="x", pady=(0,12))
        SectionTitle(hdr, "🗂️ Receptionists").pack(side="left")
        AccentBtn(hdr, text="+ Add Receptionist",
                  command=self._open_add_receptionist, width=170).pack(side="right")

        info = ctk.CTkFrame(frame, fg_color=COLORS["bg"], corner_radius=8)
        info.pack(fill="x", pady=(0,16))
        ctk.CTkLabel(info,
                     text="ℹ️  Receptionist accounts get an auto-generated email. Share the credentials with them to log in from this clinic's page.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     wraplength=800).pack(padx=16, pady=10)

        staff = get_clinic_staff(self.clinic_id) or []
        recs  = [s for s in staff if s['role'] == 'receptionist']
        if not recs:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No receptionists yet.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for s in recs: self._staff_card(frame, s)

    def _open_add_receptionist(self):
        dlg  = Dialog(self, "Add Receptionist Account", width=500, height=460, scrollable=True)
        body = dlg.body

        name_f  = FormField(body, "Full Name",  "Jane Doe",         width=450); name_f.pack(fill="x",  pady=(0,10))
        phone_f = FormField(body, "Phone",      "+250 7XX XXX XXX", width=450); phone_f.pack(fill="x", pady=(0,10))
        pass_f  = FormField(body, "Temporary Password", "Min 8 chars", show="•", width=450); pass_f.pack(fill="x",  pady=(0,10))

        ctk.CTkLabel(body, text="Security Question",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        sec_q = ctk.CTkOptionMenu(body, values=SECURITY_QUESTIONS,
                                   width=450, height=38,
                                   fg_color=COLORS["surface"],
                                   button_color=COLORS["primary"],
                                   text_color=COLORS["text"],
                                   font=ctk.CTkFont("Helvetica", 12))
        sec_q.pack(anchor="w", pady=(0,10))
        sec_a = FormField(body, "Answer", "Their answer", width=450)
        sec_a.pack(fill="x", pady=(0,16))

        def submit():
            name = name_f.get().strip()
            pw   = pass_f.get()
            if not all([name, pw, sec_a.get()]):
                alert_error("Fill in all required fields."); return
            if len(pw) < 8:
                alert_error("Password must be at least 8 characters."); return

            ok, result = create_staff(
                self.clinic_id, name, '', phone_f.get().strip(), pw, 'receptionist',
                security_question=sec_q.get(),
                security_answer=sec_a.get().strip()
            )
            if not ok: alert_error(result); return

            gen_email = result['generated_email']
            dlg.destroy()

            success_dlg = Dialog(self, "Receptionist Added ✅", width=500, height=260)
            ctk.CTkLabel(success_dlg.body,
                         text=f"{name} has been added as receptionist!",
                         font=ctk.CTkFont("Helvetica", 15, "bold"),
                         text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(success_dlg.body, text="Share these login credentials:",
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=(8,12))

            for label, value in [("Staff Email", gen_email), ("Password", pw)]:
                row = ctk.CTkFrame(success_dlg.body, fg_color=COLORS["bg"], corner_radius=8)
                row.pack(fill="x", pady=4)
                ctk.CTkLabel(row, text=label,
                             font=ctk.CTkFont("Helvetica", 12, "bold"),
                             text_color=COLORS["text_muted"],
                             width=120, anchor="w").pack(side="left", padx=12, pady=10)
                ctk.CTkLabel(row, text=value,
                             font=ctk.CTkFont("Courier New", 13, "bold"),
                             text_color=COLORS["primary"]).pack(side="left")

            self._show_page("receptionists")

        AccentBtn(body, text="Add Receptionist & Generate Email ✅",
                  command=submit).pack(fill="x")

    # ── Staff card ────────────────────────────────────────────

    def _staff_card(self, parent, s):
        card = Card(parent); card.pack(fill="x", pady=6)
        row  = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=14)
        row.grid_columnconfigure(1, weight=1)

        icon = "👨‍⚕️" if s['role'] == 'doctor' else "🗂️"
        ctk.CTkLabel(row, text=icon,
                     font=ctk.CTkFont("Helvetica", 28)).grid(row=0, column=0, padx=(8,16), rowspan=2)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(info, text=s['full_name'],
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")

        # Show generated email
        from database.connection import execute_query
        user_data = execute_query(
            "SELECT generated_email, email FROM users WHERE id=%s", (s['id'],), fetch='one')
        staff_email = (user_data or {}).get('generated_email') or (user_data or {}).get('email','')
        ctk.CTkLabel(info, text=f"📧 {staff_email}  |  📞 {s.get('phone','')}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["primary"]).pack(anchor="w")
        ctk.CTkLabel(info, text=s['role'].title(),
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"]).pack(anchor="w")

        is_active = bool(s['is_active'])
        right = ctk.CTkFrame(row, fg_color="transparent")
        right.grid(row=0, column=2, padx=8)
        ctk.CTkLabel(right, text="Active" if is_active else "Inactive",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["confirmed"] if is_active else COLORS["danger"]
                     ).pack(pady=(0,6))
        GhostBtn(right, text="Deactivate" if is_active else "Activate",
                 width=100, height=32,
                 command=lambda uid=s['id'], a=is_active:
                     (toggle_user_status(uid, not a), self._show_page(
                         "doctors" if s['role']=='doctor' else "receptionists"))
                 ).pack()

    # ── Pending Doctors ───────────────────────────────────────

    def _page_pending_doctors(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "⏳ Pending Doctor Registrations").pack(anchor="w")
        ctk.CTkLabel(frame, text="These are doctors whose accounts were created but are pending activation.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,20))

        pending = get_pending_doctors(self.clinic_id) or []
        if not pending:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No pending doctor accounts.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
            return

        for doc in pending:
            card = Card(frame); card.pack(fill="x", pady=6)
            ctk.CTkFrame(card, width=5, fg_color=COLORS["pending"],
                         corner_radius=0).place(x=0, y=0, relheight=1)
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=16)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text="👨‍⚕️",
                         font=ctk.CTkFont("Helvetica", 28)).grid(row=0, column=0, padx=(8,16))
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(info, text=f"Dr. {doc['full_name']}",
                         font=ctk.CTkFont("Helvetica", 15, "bold"),
                         text_color=COLORS["text"]).pack(anchor="w")
            ctk.CTkLabel(info, text=f"📧 {doc['email']}  |  {doc.get('phone','')}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w")
            ctk.CTkLabel(info, text=f"Specialization: {doc.get('specialization','')}  |  License: {doc.get('license_number') or 'Not provided'}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["primary"]).pack(anchor="w")

            btn_col = ctk.CTkFrame(row, fg_color="transparent")
            btn_col.grid(row=0, column=2, padx=8)
            PrimaryBtn(btn_col, text="✅ Approve", width=110, height=36,
                       font=ctk.CTkFont("Helvetica", 12),
                       command=lambda d=doc: self._do_approve(d)).pack(pady=(0,6))
            DangerBtn(btn_col, text="❌ Reject", width=110, height=36,
                      font=ctk.CTkFont("Helvetica", 12),
                      command=lambda d=doc: self._do_reject(d)).pack()

    def _do_approve(self, doc):
        if alert_confirm(f"Approve Dr. {doc['full_name']}?"):
            ok, msg = approve_doctor(doc['user_id'], doc['doctor_id'])
            if ok: alert_success(msg); self._show_page("pending")
            else:  alert_error(msg)

    def _do_reject(self, doc):
        if alert_confirm(f"Reject Dr. {doc['full_name']}'s account?"):
            ok, msg = reject_doctor(doc['user_id'])
            if ok: alert_success(msg); self._show_page("pending")
            else:  alert_error(msg)

    # ── All Appointments ──────────────────────────────────────

    def _page_appointments(self):
        from controllers.appointment_controller import get_clinic_appointments
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "📅 All Clinic Appointments").pack(anchor="w")

        filter_row = ctk.CTkFrame(frame, fg_color="transparent")
        filter_row.pack(anchor="w", pady=(8,16))
        self.filter_status = ctk.StringVar(value="all")

        self.all_list = ctk.CTkFrame(frame, fg_color="transparent")
        self.all_list.pack(fill="x")

        def render():
            for w in self.all_list.winfo_children(): w.destroy()
            status = self.filter_status.get()
            appts  = get_clinic_appointments(
                self.clinic_id, None if status == "all" else status) or []
            if not appts:
                ctk.CTkLabel(self.all_list, text="No appointments found.",
                             font=ctk.CTkFont("Helvetica", 14),
                             text_color=COLORS["text_muted"]).pack(pady=32)
                return
            for appt in appts:
                card = Card(self.all_list); card.pack(fill="x", pady=4)
                color = STATUS_COLORS.get(appt['status'], COLORS["text_muted"])
                ctk.CTkFrame(card, width=5, fg_color=color,
                             corner_radius=0).place(x=0, y=0, relheight=1)
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=12)
                row.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(row, text=appt.get('patient_name',''),
                             font=ctk.CTkFont("Helvetica", 14, "bold"),
                             text_color=COLORS["text"]).grid(row=0, column=0, sticky="w", padx=(8,20))
                mid = ctk.CTkFrame(row, fg_color="transparent")
                mid.grid(row=0, column=1, sticky="w")
                dr = f"Dr. {appt['doctor_name']}" if appt.get('doctor_name') else "Unassigned"
                ctk.CTkLabel(mid, text=dr, font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["primary"]).pack(anchor="w")
                date_str = str(appt.get('confirmed_date') or appt.get('preferred_date',''))[:10]
                ctk.CTkLabel(mid, text=date_str, font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["text_muted"]).pack(anchor="w")
                StatusBadge(row, appt['status']).grid(row=0, column=2, padx=8)

        for val, label in [("all","All"),("pending","Pending"),
                            ("confirmed","Confirmed"),("completed","Completed"),
                            ("cancelled","Cancelled")]:
            ctk.CTkRadioButton(filter_row, text=label,
                               variable=self.filter_status, value=val,
                               text_color=COLORS["text"], fg_color=COLORS["primary"],
                               font=ctk.CTkFont("Helvetica", 12),
                               command=render).pack(side="left", padx=8)
        render()

    # ── Services ──────────────────────────────────────────────

    def _page_services(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "🔬 Our Services (Public Profile)").pack(anchor="w")
        ctk.CTkLabel(frame, text="These specializations appear on the public landing page so patients can find your clinic.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,20))

        add_card = Card(frame); add_card.pack(fill="x", pady=(0,16))
        add_inner = ctk.CTkFrame(add_card, fg_color="transparent")
        add_inner.pack(padx=24, pady=20, fill="x")
        ctk.CTkLabel(add_inner, text="Add a Service",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0,12))

        row = ctk.CTkFrame(add_inner, fg_color="transparent"); row.pack(anchor="w")
        all_specs = get_all_specializations() or []
        current   = {s['specialization_id'] for s in (get_clinic_services(self.clinic_id) or [])}
        available = [s for s in all_specs if s['id'] not in current]

        if available:
            spec_map  = {s['name']: s['id'] for s in available}
            spec_menu = ctk.CTkOptionMenu(row, values=[s['name'] for s in available],
                                           width=320, height=38,
                                           fg_color=COLORS["surface"],
                                           button_color=COLORS["primary"],
                                           text_color=COLORS["text"],
                                           font=ctk.CTkFont("Helvetica", 13))
            spec_menu.pack(side="left", padx=(0,10))
            PrimaryBtn(row, text="+ Add", width=110, height=38,
                       font=ctk.CTkFont("Helvetica", 12),
                       command=lambda: (
                           add_clinic_service(self.clinic_id, spec_map[spec_menu.get()]),
                           self._show_page("services")
                       )).pack(side="left")
        else:
            ctk.CTkLabel(row, text="All specializations are already listed.",
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=COLORS["text_muted"]).pack()

        SectionTitle(frame, "Currently Listed Services").pack(anchor="w", pady=(0,12))
        services = get_clinic_services(self.clinic_id) or []
        if not services:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No services listed. Add some so patients can find you!",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=32)
        else:
            for svc in services:
                card = Card(frame); card.pack(fill="x", pady=4)
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=20, pady=12)
                row.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(row, text="🔬",
                             font=ctk.CTkFont("Helvetica", 22)).grid(row=0, column=0, padx=(8,16))
                ctk.CTkLabel(row, text=svc['name'],
                             font=ctk.CTkFont("Helvetica", 14, "bold"),
                             text_color=COLORS["text"]).grid(row=0, column=1, sticky="w")
                DangerBtn(row, text="Remove", width=90, height=32,
                          font=ctk.CTkFont("Helvetica", 12),
                          command=lambda sid=svc['specialization_id']: (
                              remove_clinic_service(self.clinic_id, sid),
                              self._show_page("services")
                          )).grid(row=0, column=2, padx=8)

    # ── Subscription ──────────────────────────────────────────

    def _page_subscription(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "💳 Subscription Plan").pack(anchor="w")

        sub  = get_subscription(self.clinic_id)
        days = days_remaining(self.clinic_id)
        if sub:
            plan_key  = sub['subscription_plan']
            plan_info = PLANS.get(plan_key, {})
            status    = sub['subscription_status']
            bg = COLORS["confirmed"] if days > 7 else COLORS["warning"] if days > 0 else COLORS["danger"]

            card = Card(frame); card.pack(fill="x", pady=(0,24))
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=24, pady=20, fill="x")
            inner.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(inner, text=plan_info.get('icon','💳'),
                         font=ctk.CTkFont("Helvetica", 40)).grid(row=0, column=0, padx=(0,20), rowspan=3)
            ctk.CTkLabel(inner, text=f"{plan_info.get('name','Unknown')} Plan",
                         font=ctk.CTkFont("Helvetica", 20, "bold"),
                         text_color=COLORS["text"]).grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(inner, text=f"Status: {status.title()}",
                         font=ctk.CTkFont("Helvetica", 13), text_color=bg
                         ).grid(row=1, column=1, sticky="w")
            ctk.CTkLabel(inner, text=f"Expires: {sub['subscription_expiry']}  •  {days} days remaining",
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=COLORS["text_muted"]).grid(row=2, column=1, sticky="w")

        SectionTitle(frame, "Upgrade Your Plan").pack(anchor="w", pady=(0,16))
        plans_row = ctk.CTkFrame(frame, fg_color="transparent")
        plans_row.pack(fill="x")
        plans_row.grid_columnconfigure((0,1,2), weight=1)

        for col, (pk, plan) in enumerate(
            [(k,v) for k,v in PLANS.items() if k != 'trial']
        ):
            card = Card(plans_row)
            card.grid(row=0, column=col, padx=6, sticky="nsew")
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=16, pady=16)
            ctk.CTkLabel(inner, text=plan['icon'],
                         font=ctk.CTkFont("Helvetica", 28)).pack()
            ctk.CTkLabel(inner, text=plan['name'],
                         font=ctk.CTkFont("Helvetica", 16, "bold"),
                         text_color=COLORS["text"]).pack()
            ctk.CTkLabel(inner, text=f"${plan['price_monthly']}/month",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["primary"]).pack()
            ctk.CTkLabel(inner, text=f"${plan['price_annual']}/year",
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["text_muted"]).pack(pady=(0,8))
            for feat in plan['features']:
                ctk.CTkLabel(inner, text=f"✓ {feat}",
                             font=ctk.CTkFont("Helvetica", 11),
                             text_color=COLORS["text_muted"], anchor="w").pack(anchor="w")
            PrimaryBtn(inner, text="Select Plan",
                       command=lambda pk=pk: self._select_plan(pk)).pack(fill="x", pady=(12,0))

    def _select_plan(self, plan_key):
        dlg = Dialog(self, f"Upgrade to {PLANS[plan_key]['name']}", width=400, height=240, scrollable=True)
        cycle_var = ctk.StringVar(value="monthly")
        ctk.CTkLabel(dlg.body, text="Choose billing cycle:",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0,12))
        ctk.CTkRadioButton(dlg.body,
                           text=f"Monthly — ${PLANS[plan_key]['price_monthly']}/month",
                           variable=cycle_var, value="monthly",
                           text_color=COLORS["text"], fg_color=COLORS["primary"],
                           font=ctk.CTkFont("Helvetica", 13)).pack(anchor="w", pady=6)
        ctk.CTkRadioButton(dlg.body,
                           text=f"Annual — ${PLANS[plan_key]['price_annual']}/year",
                           variable=cycle_var, value="annual",
                           text_color=COLORS["text"], fg_color=COLORS["primary"],
                           font=ctk.CTkFont("Helvetica", 13)).pack(anchor="w", pady=6)

        def confirm():
            ok, msg = upgrade_plan(self.clinic_id, plan_key, cycle_var.get())
            dlg.destroy()
            if ok: alert_success(msg); self._show_page("subscription")
            else:  alert_error(msg)

        PrimaryBtn(dlg.body, text="Confirm Upgrade", command=confirm).pack(fill="x", pady=(16,0))

    # ── Clinic Settings ───────────────────────────────────────

    def _page_settings(self):
        from database.connection import execute_query
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "⚙️ Clinic Settings").pack(anchor="w", pady=(0,24))

        clinic = execute_query(
            "SELECT * FROM clinics WHERE id=%s", (self.clinic_id,), fetch='one') or {}

        card = Card(frame); card.pack(fill="x")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=28, fill="x")

        ctk.CTkLabel(inner, text="Update Clinic Profile",
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0,16))

        name_f  = FormField(inner, "Clinic Name", clinic.get('name',''),  width=600); name_f.pack(fill="x",  pady=(0,12))
        phone_f = FormField(inner, "Phone",       clinic.get('phone',''), width=600); phone_f.pack(fill="x", pady=(0,12))
        email_f = FormField(inner, "Email",       clinic.get('email',''), width=600); email_f.pack(fill="x", pady=(0,12))
        addr_f  = FormField(inner, "Address",     clinic.get('address',''), width=600); addr_f.pack(fill="x",  pady=(0,20))

        name_f.set(clinic.get('name',''))
        phone_f.set(clinic.get('phone',''))
        email_f.set(clinic.get('email',''))
        addr_f.set(clinic.get('address',''))

        def save():
            from controllers.admin_controller import update_clinic
            ok, msg = update_clinic(
                self.clinic_id, name_f.get().strip(),
                addr_f.get().strip(), phone_f.get().strip(),
                email_f.get().strip()
            )
            if ok: alert_success("Clinic profile updated!")
            else:  alert_error(msg)

        PrimaryBtn(inner, text="Save Changes", width=180, command=save).pack(anchor="w")




# ============================================================
#  SUPER ADMIN VIEW
# ============================================================

class SuperAdminView(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user      = user
        self.on_logout = on_logout
        self._build()

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self._show_page("pending_clinics")

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, fg_color=COLORS["sidebar"],
                          corner_radius=0, width=230)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(10, weight=1)

        ctk.CTkLabel(sb, text="🏥  MediQueue",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color="white").grid(row=0, column=0,
                                              padx=20, pady=(24, 4), sticky="w")
        ctk.CTkLabel(sb, text="Super Admin Panel",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8").grid(row=1, column=0,
                                                padx=20, pady=(0, 20), sticky="w")

        pages = [
            ("pending_clinics", "⏳  Pending Approvals"),
            ("clinics",         "🏥  All Clinics"),
            ("users",           "👥  All Users"),
            ("stats",           "📊  Statistics"),
        ]
        self._nav_btns = {}
        for i, (key, label) in enumerate(pages):
            btn = SidebarBtn(sb, text=label, width=210,
                             command=lambda k=key: self._show_page(k))
            btn.grid(row=i+2, column=0, padx=10, pady=3)
            self._nav_btns[key] = btn

        SidebarBtn(sb, text="⬅  Logout", width=210,
                   command=self.on_logout).grid(
            row=11, column=0, padx=10, pady=(0, 20), sticky="s")

    def _show_page(self, page):
        for w in self.content.winfo_children():
            w.destroy()
        for k, btn in self._nav_btns.items():
            btn.configure(
                fg_color=COLORS["primary_light"] if k == page else "transparent"
            )
        dispatch = {
            "pending_clinics": self._page_pending_clinics,
            "clinics":         self._page_clinics,
            "users":           self._page_users,
            "stats":           self._page_stats,
        }
        dispatch.get(page, self._page_pending_clinics)()

    # ── Pending Clinics ─────────────────────────────────────────

    def _page_pending_clinics(self):
        from controllers.admin_controller import get_pending_clinics
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        hdr = ctk.CTkFrame(frame, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 4))
        SectionTitle(hdr, "⏳  Pending Clinic Approvals").pack(side="left")
        ctk.CTkButton(hdr, text="↻  Refresh", width=100, height=32,
                      fg_color=COLORS["surface"], border_width=1,
                      border_color=COLORS["border"], text_color=COLORS["text"],
                      hover_color=COLORS["surface2"],
                      command=lambda: self._show_page("pending_clinics")
                      ).pack(side="right")

        ctk.CTkLabel(frame,
                     text="Review each clinic's certificate before approving or rejecting.\n"
                          "Approved clinics receive an email notification and gain immediate access.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(anchor="w", pady=(0, 16))

        pending = get_pending_clinics() or []
        if not pending:
            card = Card(frame)
            card.pack(fill="x")
            ctk.CTkLabel(card, text="✅  No pending clinics — all caught up!",
                         font=ctk.CTkFont("Helvetica", 15),
                         text_color=COLORS["success"]).pack(pady=40)
        else:
            for c in pending:
                self._pending_clinic_card(frame, c)

    def _pending_clinic_card(self, parent, c):
        card = Card(parent)
        card.pack(fill="x", pady=8)
        ctk.CTkFrame(card, width=5, fg_color=COLORS["warning"],
                     corner_radius=0).place(x=0, y=0, relheight=1)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=20, pady=16)
        body.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(body, text="🏥",
                     font=ctk.CTkFont("Helvetica", 32)
                     ).grid(row=0, column=0, rowspan=3, padx=(8, 18), sticky="n")

        info = ctk.CTkFrame(body, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(info, text=c['name'],
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(info,
                     text=f"Admin: {c.get('admin_name','N/A')}  |  "
                          f"✉️ {c.get('admin_email') or c.get('email','N/A')}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(info,
                     text=f"📞 {c.get('phone','N/A')}  |  📍 {c.get('address','N/A')}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w")
        reg_date = str(c.get('created_at',''))[:10]
        ctk.CTkLabel(info,
                     text=f"Registered: {reg_date}",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2, 0))

        # Certificate row
        cert_path = c.get('certificate_path')
        cert_frame = ctk.CTkFrame(body, fg_color="transparent")
        cert_frame.grid(row=1, column=1, sticky="w", pady=(10, 0))

        if cert_path:
            import os
            exists = os.path.exists(cert_path)
            cert_color = COLORS["success"] if exists else COLORS["warning"]
            cert_icon  = "📎" if exists else "⚠️"
            cert_text  = (os.path.basename(cert_path) if exists
                          else "Certificate on record (file may have moved)")
            ctk.CTkLabel(cert_frame,
                         text=f"{cert_icon}  {cert_text}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=cert_color).pack(side="left", padx=(0, 10))
            if exists:
                def open_cert(p=cert_path):
                    import subprocess, sys
                    try:
                        if sys.platform == "win32":
                            import os as _os; _os.startfile(p)
                        elif sys.platform == "darwin":
                            subprocess.Popen(["open", p])
                        else:
                            subprocess.Popen(["xdg-open", p])
                    except Exception as ex:
                        alert_error(f"Cannot open file:\n{ex}")
                ctk.CTkButton(cert_frame, text="👁  View Certificate",
                              width=150, height=32,
                              fg_color=COLORS["primary"],
                              hover_color=COLORS["primary_dark"],
                              text_color="white",
                              command=open_cert).pack(side="left")
        else:
            ctk.CTkLabel(cert_frame,
                         text="⚠️  No certificate uploaded",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["danger"]).pack(anchor="w")

        # Action buttons
        actions = ctk.CTkFrame(body, fg_color="transparent")
        actions.grid(row=0, column=2, rowspan=2, padx=(16, 0), sticky="ne")

        SuccessBtn(actions, text="✅  Approve",
                   width=130, height=38,
                   font=ctk.CTkFont("Helvetica", 12, "bold"),
                   command=lambda cid=c['id'], cn=c['name']:
                       self._do_approve_clinic(cid, cn)
                   ).pack(pady=(0, 8))

        DangerBtn(actions, text="✕  Reject",
                  width=130, height=38,
                  font=ctk.CTkFont("Helvetica", 12, "bold"),
                  command=lambda cid=c['id'], cn=c['name']:
                      self._do_reject_clinic(cid, cn)
                  ).pack()

    def _do_approve_clinic(self, clinic_id, clinic_name):
        from controllers.admin_controller import approve_clinic
        if not alert_confirm(
            f"Approve '{clinic_name}'?\n\n"
            f"The clinic admin will receive an email notification\n"
            f"and their account will be immediately activated."
        ):
            return
        ok, msg = approve_clinic(clinic_id, self.user['id'])
        if ok:
            alert_success(msg + "\n\n📧 Approval email sent to the clinic admin.")
            self._show_page("pending_clinics")
        else:
            alert_error(msg)

    def _do_reject_clinic(self, clinic_id, clinic_name):
        from controllers.admin_controller import reject_clinic
        dlg = Dialog(self, f"Reject — {clinic_name}", width=500, height=340)

        ctk.CTkLabel(dlg.body,
                     text=f"Rejecting '{clinic_name}'",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(dlg.body,
                     text="The clinic admin will receive an email with the reason.\n"
                          "They may re-register after correcting the issue.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(anchor="w", pady=(6, 16))

        reason_f = FormField(dlg.body, "Reason for rejection (required)",
                             "e.g. Certificate invalid, Not a licensed facility...",
                             width=450)
        reason_f.pack(fill="x", pady=(0, 20))

        def confirm_reject():
            reason = reason_f.get().strip()
            if not reason:
                alert_error("Please provide a rejection reason.")
                return
            ok, msg = reject_clinic(clinic_id, self.user['id'], reason)
            dlg.destroy()
            if ok:
                alert_success(msg + "\n\n📧 Rejection email sent to the clinic admin.")
                self._show_page("pending_clinics")
            else:
                alert_error(msg)

        DangerBtn(dlg.body, text="Confirm Rejection",
                  command=confirm_reject).pack(fill="x")

    # ── All Clinics ─────────────────────────────────────────────

    def _page_clinics(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        hdr = ctk.CTkFrame(frame, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 8))
        SectionTitle(hdr, "🏥 All Clinics & Hospitals").pack(side="left")

        self._show_deleted = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(hdr, text="Show deleted",
                        variable=self._show_deleted,
                        fg_color=COLORS["primary"],
                        text_color=COLORS["text"],
                        font=ctk.CTkFont("Helvetica", 12),
                        command=lambda: self._show_page("clinics")
                        ).pack(side="right")

        clinics = get_all_clinics(include_deleted=self._show_deleted.get()) or []
        if not clinics:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No clinics registered yet.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for c in clinics:
                self._clinic_card(frame, c)

    def _clinic_card(self, parent, c):
        is_deleted = bool(c.get('deleted_at'))
        approval   = c.get('approval_status', 'approved')
        plan_colors = {
            'trial':      COLORS["confirmed"],
            'starter':    COLORS["primary_light"],
            'growth':     COLORS["accent"],
            'enterprise': COLORS["primary"],
        }
        color = plan_colors.get(c.get('subscription_plan', 'trial'), COLORS["primary"])
        if approval == 'pending':  color = COLORS["warning"]
        if approval == 'rejected': color = COLORS["danger"]
        if is_deleted:             color = "#999999"

        card = Card(parent)
        card.pack(fill="x", pady=6)
        ctk.CTkFrame(card, width=5, fg_color=color,
                     corner_radius=0).place(x=0, y=0, relheight=1)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=14)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(row, text="🏥" if not is_deleted else "🗑️",
                     font=ctk.CTkFont("Helvetica", 28)).grid(
            row=0, column=0, padx=(8, 16))

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")

        suffix = ("  [DELETED]" if is_deleted else
                  "  ⏳ PENDING" if approval == 'pending' else
                  "  ✕ REJECTED" if approval == 'rejected' else "")
        ctk.CTkLabel(info, text=c['name'] + suffix,
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=COLORS["text"] if not is_deleted else COLORS["text_muted"]
                     ).pack(anchor="w")

        plan_name = PLANS.get(c.get('subscription_plan', 'trial'), {}).get('name', 'Trial')
        ctk.CTkLabel(info,
                     text=f"Plan: {plan_name}  |  "
                          f"Status: {c.get('subscription_status','').title()}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w")
        ctk.CTkLabel(info,
                     text=f"📞 {c.get('phone','N/A')}  |  ✉️ {c.get('email','N/A')}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w")

        if is_deleted and c.get('deleted_at'):
            ctk.CTkLabel(info,
                         text=f"Deleted: {str(c['deleted_at'])[:10]}  —  "
                              f"{c.get('deletion_reason','No reason given')}",
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["danger"]).pack(anchor="w")

        actions = ctk.CTkFrame(row, fg_color="transparent")
        actions.grid(row=0, column=2, padx=8)

        if is_deleted:
            SuccessBtn(actions, text="Restore", width=110, height=36,
                       font=ctk.CTkFont("Helvetica", 12),
                       command=lambda cid=c['id']: self._do_restore(cid)
                       ).pack()
        else:
            DangerBtn(actions, text="Delete", width=110, height=36,
                      font=ctk.CTkFont("Helvetica", 12),
                      command=lambda clinic=c: self._do_delete(clinic)
                      ).pack()

    def _do_delete(self, clinic):
        from controllers.admin_controller import soft_delete_clinic
        dlg = Dialog(self, f"Delete {clinic['name']}", width=480, height=340)

        ctk.CTkLabel(dlg.body,
                     text=f"You are about to delete '{clinic['name']}'.",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(dlg.body,
                     text="Soft delete — all data preserved, clinic hidden from public.\n"
                          "Staff accounts deactivated. Can be restored later.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(anchor="w", pady=(8, 16))

        reason_f = FormField(dlg.body, "Reason for deletion (required)",
                             "e.g. Subscription expired, Clinic closed...", width=430)
        reason_f.pack(fill="x", pady=(0, 20))

        def confirm():
            reason = reason_f.get().strip()
            if not reason:
                alert_error("Please provide a reason for deletion.")
                return
            if not alert_confirm(
                f"Are you sure you want to delete '{clinic['name']}'?\n\n"
                f"All data is preserved and the clinic can be restored."
            ):
                return
            ok, msg = soft_delete_clinic(clinic['id'], self.user['id'], reason)
            dlg.destroy()
            if ok:
                alert_success(msg)
                self._show_page("clinics")
            else:
                alert_error(msg)

        DangerBtn(dlg.body, text="Confirm Delete", command=confirm).pack(fill="x")

    def _do_restore(self, clinic_id):
        from controllers.admin_controller import restore_clinic
        if alert_confirm("Restore this clinic? All staff accounts will be reactivated."):
            ok, msg = restore_clinic(clinic_id)
            if ok:
                alert_success(msg)
                self._show_page("clinics")
            else:
                alert_error(msg)

    # ── Users ───────────────────────────────────────────────────

    def _page_users(self):
        from database.connection import execute_query
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "👥 All Users").pack(anchor="w", pady=(0, 16))

        users = execute_query(
            """
            SELECT u.id, u.full_name, u.email, u.generated_email,
                   u.role, u.is_active, u.approval_status,
                   u.created_at, c.name AS clinic_name
            FROM   users u
            LEFT   JOIN clinics c ON c.id = u.clinic_id
            ORDER  BY u.created_at DESC
            LIMIT  200
            """, fetch='all') or []

        if not users:
            ctk.CTkLabel(frame, text="No users found.",
                         text_color=COLORS["text_muted"]).pack(pady=40)
            return

        for u in users:
            card = Card(frame)
            card.pack(fill="x", pady=4)
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=12)
            row.grid_columnconfigure(1, weight=1)

            role_icons = {
                'super_admin': '🛡️', 'clinic_admin': '👔',
                'doctor': '🩺', 'receptionist': '🗂️', 'patient': '🧑'
            }
            icon = role_icons.get(u['role'], '👤')
            ctk.CTkLabel(row, text=icon,
                         font=ctk.CTkFont("Helvetica", 22)
                         ).grid(row=0, column=0, padx=(4, 14))

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="w")

            ctk.CTkLabel(info,
                         text=f"{u['full_name']}  "
                              f"({u['role'].replace('_',' ').title()})",
                         font=ctk.CTkFont("Helvetica", 13, "bold"),
                         text_color=COLORS["text"]).pack(anchor="w")
            email_display = u.get('generated_email') or u.get('email', '')
            ctk.CTkLabel(info, text=email_display,
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["text_muted"]).pack(anchor="w")
            if u.get('clinic_name'):
                ctk.CTkLabel(info, text=f"🏥 {u['clinic_name']}",
                             font=ctk.CTkFont("Helvetica", 11),
                             text_color=COLORS["text_muted"]).pack(anchor="w")

            status_color = COLORS["success"] if u['is_active'] else COLORS["danger"]
            ctk.CTkLabel(row,
                         text="Active" if u['is_active'] else "Inactive",
                         font=ctk.CTkFont("Helvetica", 11, "bold"),
                         text_color="white",
                         fg_color=status_color,
                         corner_radius=6, padx=8, pady=3
                         ).grid(row=0, column=2, padx=8)

    # ── Stats ───────────────────────────────────────────────────

    def _page_stats(self):
        from controllers.admin_controller import get_global_stats, get_pending_clinics
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "📊  Platform Statistics").pack(anchor="w", pady=(0, 20))

        stats = get_global_stats() or {}
        pending_count = len(get_pending_clinics() or [])

        grid = ctk.CTkFrame(frame, fg_color="transparent")
        grid.pack(fill="x")
        for col in range(4):
            grid.grid_columnconfigure(col, weight=1)

        cards_data = [
            ("Total Clinics",  stats.get('clinics', 0),     "🏥", COLORS["primary"]),
            ("Pending Review", pending_count,                 "⏳", COLORS["warning"]),
            ("Total Patients", stats.get('patients', 0),     "🧑", COLORS["accent"]),
            ("Appointments",   stats.get('appointments', 0), "📅", COLORS["confirmed"]),
        ]
        for i, (label, value, icon, color) in enumerate(cards_data):
            StatCard(grid, label=label, value=value, icon=icon,
                     color=color).grid(row=0, column=i, padx=6, pady=6, sticky="ew")
