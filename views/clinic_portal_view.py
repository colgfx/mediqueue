# ============================================================
#  MediQueue - Clinic Staff Portal
#  Staff browse to their clinic and log in from here
# ============================================================

import customtkinter as ctk
from utils.helpers import *
from controllers.auth_controller import login_staff_for_clinic
from controllers.admin_controller import get_clinic_services
from controllers.doctor_controller import get_clinic_doctors
from views.forgot_password_view import open_forgot_password


class ClinicPortalView(ctk.CTkFrame):
    """
    Shown when a user clicks on a clinic card on the landing page.
    Public info + Staff login button.
    """
    def __init__(self, parent, clinic: dict, on_staff_login, on_back):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.clinic         = clinic
        self.on_staff_login = on_staff_login   # called with user dict
        self.on_back        = on_back
        self._build()

    def _build(self):
        # ── Top nav ───────────────────────────────────────────
        nav = ctk.CTkFrame(self, fg_color=COLORS["primary"],
                           corner_radius=0, height=68)
        nav.pack(fill="x")
        nav.pack_propagate(False)
        inner = ctk.CTkFrame(nav, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40)

        ctk.CTkButton(inner, text="← Back to MediQueue",
                      fg_color="transparent",
                      text_color="white",
                      hover_color=COLORS["primary_light"],
                      border_width=0, height=36, width=180,
                      command=self.on_back).pack(side="left")

        ctk.CTkLabel(inner, text=f"🏥  {self.clinic['name']}",
                     font=ctk.CTkFont("Helvetica", 20, "bold"),
                     text_color="white").pack(side="left", padx=20)

        ctk.CTkButton(inner, text="🔐  Staff Login",
                      fg_color=COLORS["accent"],
                      hover_color=COLORS["accent_light"],
                      text_color="white",
                      corner_radius=8, height=36, width=140,
                      command=self._open_staff_login).pack(side="right")

        # ── Scrollable body ───────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg"])
        scroll.pack(fill="both", expand=True)

        # Hero
        hero = ctk.CTkFrame(scroll, fg_color=COLORS["primary"],
                            corner_radius=16)
        hero.pack(fill="x", padx=24, pady=20)
        h_inner = ctk.CTkFrame(hero, fg_color="transparent")
        h_inner.pack(padx=48, pady=40)

        ctk.CTkLabel(h_inner, text=self.clinic['name'],
                     font=ctk.CTkFont("Helvetica", 36, "bold"),
                     text_color="white").pack()

        if self.clinic.get('address'):
            ctk.CTkLabel(h_inner, text=f"📍  {self.clinic['address']}",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color="#A8D4E8").pack(pady=(8,0))
        if self.clinic.get('phone'):
            ctk.CTkLabel(h_inner, text=f"📞  {self.clinic['phone']}",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color="#A8D4E8").pack()
        if self.clinic.get('email'):
            ctk.CTkLabel(h_inner, text=f"✉️  {self.clinic['email']}",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color="#A8D4E8").pack()

        doc_count = self.clinic.get('doctor_count', 0)
        ctk.CTkLabel(h_inner, text=f"👨‍⚕️  {doc_count} doctor{'s' if doc_count != 1 else ''} on staff",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color="white").pack(pady=(16,0))

        # Stats row
        stats_row = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_row.pack(fill="x", padx=24, pady=(0,8))
        stats_row.grid_columnconfigure((0,1,2), weight=1)
        for col, (icon, label, val) in enumerate([
            ("👨‍⚕️", "Doctors",     str(self.clinic.get('doctor_count',0))),
            ("⭐",   "Rating",      "5.0 / 5.0"),
            ("📅",   "Appointment", "Available"),
        ]):
            card = Card(stats_row)
            card.grid(row=0, column=col, padx=6, sticky="nsew")
            ctk.CTkLabel(card, text=icon,
                         font=ctk.CTkFont("Helvetica", 28)).pack(pady=(16,4))
            ctk.CTkLabel(card, text=val,
                         font=ctk.CTkFont("Helvetica", 20, "bold"),
                         text_color=COLORS["primary"]).pack()
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(pady=(0,16))

        # Services
        services_raw = self.clinic.get('services') or ''
        services     = [s.strip() for s in services_raw.split('|') if s.strip()]

        if services:
            SectionTitle(scroll, "🔬  Services We Offer").pack(anchor="w", padx=24, pady=(8,12))
            grid = ctk.CTkFrame(scroll, fg_color="transparent")
            grid.pack(fill="x", padx=24, pady=(0,16))
            for i, svc in enumerate(services):
                col = i % 3
                row = i // 3
                grid.grid_columnconfigure(col, weight=1)
                card = ctk.CTkFrame(grid, fg_color=COLORS["surface"],
                                    corner_radius=10)
                card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
                ctk.CTkLabel(card, text="🔬",
                             font=ctk.CTkFont("Helvetica", 22)).pack(pady=(14,4))
                ctk.CTkLabel(card, text=svc,
                             font=ctk.CTkFont("Helvetica", 13, "bold"),
                             text_color=COLORS["text"],
                             wraplength=180).pack(pady=(0,14))

        # Doctors
        doctors = get_clinic_doctors(self.clinic['id']) or []
        if doctors:
            SectionTitle(scroll, "👨‍⚕️  Our Doctors").pack(anchor="w", padx=24, pady=(8,12))
            doc_grid = ctk.CTkFrame(scroll, fg_color="transparent")
            doc_grid.pack(fill="x", padx=24, pady=(0,16))
            for i, doc in enumerate(doctors):
                col = i % 3
                row = i // 3
                doc_grid.grid_columnconfigure(col, weight=1)
                card = Card(doc_grid)
                card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
                d_inner = ctk.CTkFrame(card, fg_color="transparent")
                d_inner.pack(padx=16, pady=16)
                ctk.CTkLabel(d_inner, text="👨‍⚕️",
                             font=ctk.CTkFont("Helvetica", 32)).pack()
                ctk.CTkLabel(d_inner, text=f"Dr. {doc['full_name']}",
                             font=ctk.CTkFont("Helvetica", 14, "bold"),
                             text_color=COLORS["text"]).pack(pady=(6,0))
                ctk.CTkLabel(d_inner, text=doc.get('specialization',''),
                             font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["primary"]).pack()
                status_txt   = "✅ Accepting" if doc.get('is_accepting_patients') else "❌ Not Accepting"
                status_color = COLORS["confirmed"] if doc.get('is_accepting_patients') else COLORS["danger"]
                ctk.CTkLabel(d_inner, text=status_txt,
                             font=ctk.CTkFont("Helvetica", 11),
                             text_color=status_color).pack(pady=(4,0))

        # CTA
        cta = ctk.CTkFrame(scroll, fg_color=COLORS["primary"], corner_radius=16)
        cta.pack(fill="x", padx=24, pady=(8,24))
        cta_in = ctk.CTkFrame(cta, fg_color="transparent")
        cta_in.pack(pady=32)
        ctk.CTkLabel(cta_in, text="Ready to book an appointment?",
                     font=ctk.CTkFont("Helvetica", 22, "bold"),
                     text_color="white").pack()
        ctk.CTkLabel(cta_in,
                     text="Create a MediQueue patient account or sign in to book.",
                     font=ctk.CTkFont("Helvetica", 14),
                     text_color="#A8D4E8").pack(pady=(8,20))
        ctk.CTkButton(cta_in, text="📅  Book Appointment",
                      fg_color="white",
                      hover_color=COLORS["bg"],
                      text_color=COLORS["primary"],
                      corner_radius=10, height=46, width=220,
                      command=lambda: self.on_staff_login(
                          None, book_clinic_id=self.clinic['id'])
                      ).pack()

    # ── Staff Login Dialog ────────────────────────────────────

    def _open_staff_login(self):
     dlg = Dialog(self, f"Staff Login — {self.clinic['name']}",
                 width=460, height=420, scrollable=True)

     ctk.CTkLabel(dlg.body,
                 text=f"Staff portal for {self.clinic['name']}",
                 font=ctk.CTkFont("Helvetica", 14, "bold"),
                 text_color=COLORS["text"]).pack(anchor="w", pady=(0, 4))
     ctk.CTkLabel(dlg.body,
                 text="Use the email generated for you by your clinic admin.",
                 font=ctk.CTkFont("Helvetica", 12),
                 text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 20))

     email_f = FormField(dlg.body, "Staff Email",
                        f"yourname@{self.clinic.get('slug','clinic')}.mediqueue",
                        width=412)
     email_f.pack(fill="x", pady=(0, 12))

     pass_f = FormField(dlg.body, "Password",
                       "Your password", show="•", width=412)
     pass_f.pack(fill="x", pady=(0, 6))

     ctk.CTkButton(dlg.body, text="Forgot password?",
                  fg_color="transparent",
                  text_color=COLORS["primary"],
                  hover_color=COLORS["surface"],
                  height=24, anchor="e",
                  command=lambda: (dlg.destroy(), open_forgot_password(self))
                  ).pack(anchor="e", pady=(0, 16))

     def do_login():
        email    = email_f.get().strip()
        password = pass_f.get()
        if not email or not password:
            alert_error("Enter your staff email and password.")
            return
        user, err = login_staff_for_clinic(
            email, password, self.clinic['id'])
        if not user:
            alert_error(err or "Login failed.")
            return
        dlg.destroy()
        self.on_staff_login(user)

     dlg.bind("<Return>", lambda e: do_login())

     PrimaryBtn(dlg.body, text="Sign In to Staff Portal →",
               command=do_login).pack(fill="x", pady=(0, 12))

     ctk.CTkFrame(dlg.body, height=1,
                 fg_color=COLORS["border"]).pack(fill="x", pady=(0, 12))

     ctk.CTkLabel(dlg.body,
                 text="Only staff of this clinic can log in here.\n"
                      "Patients use the main MediQueue login.",
                 font=ctk.CTkFont("Helvetica", 11),
                 text_color=COLORS["text_muted"],
                 justify="center").pack()