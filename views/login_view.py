import customtkinter as ctk
from utils.helpers import *
from controllers.auth_controller import login, register_patient

SECURITY_QUESTIONS = [
    "What is the name of your first pet?",
    "What city were you born in?",
    "What is your mother's maiden name?",
    "What was the name of your primary school?",
    "What is your favourite childhood movie?",
    "What street did you grow up on?",
    "What was your childhood nickname?",
]


class LoginView(ctk.CTkFrame):
    def __init__(self, parent, on_login_success, on_back=None, show_register=False):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.on_login_success = on_login_success
        self.on_back = on_back
        self.show_register = show_register
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Left panel
        left = ctk.CTkFrame(self, fg_color=COLORS["primary"], corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_rowconfigure(0, weight=1)
        left.grid_columnconfigure(0, weight=1)

        brand = ctk.CTkFrame(left, fg_color="transparent")
        brand.grid(row=0, column=0)
        ctk.CTkLabel(brand, text="🏥",
                     font=ctk.CTkFont("Helvetica", 72)).pack(pady=(0, 16))
        ctk.CTkLabel(brand, text="MediQueue",
                     font=ctk.CTkFont("Helvetica", 42, "bold"),
                     text_color="white").pack()
        ctk.CTkLabel(brand, text="Clinic Appointment Management",
                     font=ctk.CTkFont("Helvetica", 15),
                     text_color="#A8D4E8").pack(pady=(6, 32))
        for f in ["🏥 Multi-Clinic Support","📅 Smart Scheduling",
                  "👨‍⚕️ Doctor Availability","✅ Instant Booking"]:
            pill = ctk.CTkFrame(brand, fg_color=COLORS["primary_light"],
                                corner_radius=20)
            pill.pack(pady=5, ipadx=16, ipady=6)
            ctk.CTkLabel(pill, text=f, text_color="white",
                         font=ctk.CTkFont("Helvetica", 13)).pack()

        # Right panel
        right = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        tab_frame = ctk.CTkFrame(right, fg_color="transparent")
        tab_frame.grid(row=0, column=0, sticky="n", pady=(60, 0))
        self._build_tabs(tab_frame)

    def _build_tabs(self, parent):
        tab_bar = ctk.CTkFrame(parent, fg_color=COLORS["surface"], corner_radius=10)
        tab_bar.pack(pady=(0, 24))

        self.login_tab_btn = ctk.CTkButton(
            tab_bar, text="Sign In", width=140, height=38,
            fg_color=COLORS["primary"], text_color="white",
            hover_color=COLORS["primary_dark"], corner_radius=8,
            command=lambda: self._switch_tab("login"))
        self.login_tab_btn.pack(side="left", padx=4, pady=4)

        self.reg_tab_btn = ctk.CTkButton(
            tab_bar, text="Register", width=140, height=38,
            fg_color="transparent", text_color=COLORS["text_muted"],
            hover_color=COLORS["surface2"], corner_radius=8,
            command=lambda: self._switch_tab("register"))
        self.reg_tab_btn.pack(side="left", padx=4, pady=4)

        self.form_container = ctk.CTkFrame(parent, fg_color="transparent")
        self.form_container.pack()
        
        if self.show_register:
            self._switch_tab("register")
        else:
            self._build_login_form()

    def _switch_tab(self, tab):
        for w in self.form_container.winfo_children():
            w.destroy()
        if tab == "login":
            self.login_tab_btn.configure(fg_color=COLORS["primary"], text_color="white")
            self.reg_tab_btn.configure(fg_color="transparent", text_color=COLORS["text_muted"])
            self._build_login_form()
        else:
            self.reg_tab_btn.configure(fg_color=COLORS["primary"], text_color="white")
            self.login_tab_btn.configure(fg_color="transparent", text_color=COLORS["text_muted"])
            self._build_register_form()

    def _build_login_form(self):
        card = Card(self.form_container)
        card.pack(padx=20, fill="x")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=32, fill="both", expand=True)

        ctk.CTkLabel(inner, text="Welcome Back",
                     font=ctk.CTkFont("Helvetica", 24, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(inner, text="Sign in to your MediQueue account",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 24))

        self.email_f = FormField(inner, "Email Address", "you@example.com", width=356)
        self.email_f.pack(fill="x", pady=(0, 14))
        self.pass_f = FormField(inner, "Password", "••••••••", show="•", width=356)
        self.pass_f.pack(fill="x", pady=(0, 8))

        # Forgot password link
        from views.forgot_password_view import open_forgot_password
        ctk.CTkButton(inner, text="Forgot password?",
                      fg_color="transparent", text_color=COLORS["primary"],
                      hover_color=COLORS["surface"],
                      height=24, anchor="e",
                      command=lambda: open_forgot_password(self)
                      ).pack(anchor="e", pady=(0, 16))

        PrimaryBtn(inner, text="🔐  Sign In", width=356, height=46,
                   font=ctk.CTkFont("Helvetica", 14, "bold"),
                   command=self._handle_login).pack(fill="x")

        # Enter key binding
        self.email_f.entry.bind("<Return>", lambda e: self._handle_login())
        self.pass_f.entry.bind("<Return>", lambda e: self._handle_login())

        ctk.CTkLabel(inner,
                     text="Patients: Register above  |  Staff: Contact your clinic admin",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"],
                     wraplength=356).pack(pady=(14, 0))

        if self.on_back:
            GhostBtn(inner, text="← Back", width=356,
                     command=self.on_back).pack(fill="x", pady=(10, 0))

    def _build_register_form(self):
        card = Card(self.form_container, width=420)
        card.pack(padx=20)
        scroll = ctk.CTkScrollableFrame(card, fg_color="transparent",
                                        width=380, height=480)
        scroll.pack(padx=20, pady=20)

        ctk.CTkLabel(scroll, text="Create Patient Account",
                     font=ctk.CTkFont("Helvetica", 22, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(scroll, text="Fill in your details to get started",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 20))

        self.r_name  = FormField(scroll, "Full Name",     "John Doe",        width=356)
        self.r_name.pack(fill="x", pady=(0, 12))
        self.r_email = FormField(scroll, "Email",         "you@example.com", width=356)
        self.r_email.pack(fill="x", pady=(0, 12))
        self.r_phone = FormField(scroll, "Phone Number",  "+250 7XX XXX XXX",width=356)
        self.r_phone.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(scroll, text="Gender",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.r_gender = ctk.CTkOptionMenu(
            scroll, values=["Male","Female","Other"],
            width=356, height=40,
            fg_color=COLORS["surface"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13))
        self.r_gender.pack(fill="x", pady=(0, 12))

        self.r_dob   = FormField(scroll, "Date of Birth", "YYYY-MM-DD",      width=356)
        self.r_dob.pack(fill="x", pady=(0, 12))
        self.r_pass  = FormField(scroll, "Password",      "Min 8 characters",
                                 show="•", width=356)
        self.r_pass.pack(fill="x", pady=(0, 12))
        self.r_pass2 = FormField(scroll, "Confirm Password","Repeat password",
                                 show="•", width=356)
        self.r_pass2.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(scroll, text="Security Question",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 4))
        self.r_sq = ctk.CTkOptionMenu(
            scroll, values=SECURITY_QUESTIONS,
            width=356, height=40,
            fg_color=COLORS["surface"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 12),
            dynamic_resizing=False)
        self.r_sq.pack(fill="x", pady=(0, 12))

        self.r_sa = FormField(scroll, "Security Answer", "Your answer", width=356)
        self.r_sa.pack(fill="x", pady=(0, 20))

        AccentBtn(scroll, text="Create Account →", width=356,
                  command=self._handle_register).pack(fill="x")
        
        if self.on_back:
            GhostBtn(scroll, text="← Back", width=356,
                    command=self.on_back).pack(fill="x", pady=(8, 0))

    def _handle_login(self):
        email    = self.email_f.get().strip()
        password = self.pass_f.get().strip()
        if not email or not password:
            alert_error("Please enter email and password.")
            return
        user, err = login(email, password)
        if not user:
            alert_error(err or "Invalid email or password.")
            return
        self.on_login_success(user)

    def _handle_register(self):
        name  = self.r_name.get().strip()
        email = self.r_email.get().strip()
        phone = self.r_phone.get().strip()
        gender= self.r_gender.get()
        dob   = self.r_dob.get().strip()
        pw1   = self.r_pass.get()
        pw2   = self.r_pass2.get()
        sq    = self.r_sq.get()
        sa    = self.r_sa.get().strip()
        if not all([name, email, phone, dob, pw1, sa]):
            alert_error("Please fill in all required fields.")
            return
        if pw1 != pw2:
            alert_error("Passwords do not match.")
            return
        if len(pw1) < 8:
            alert_error("Password must be at least 8 characters.")
            return
        ok, result = register_patient(name, email, phone, pw1, gender, dob,
                                      sq, sa)
        if ok:
            alert_success("Account created! You can now sign in.")
            self._switch_tab("login")
        else:
            alert_error(result)