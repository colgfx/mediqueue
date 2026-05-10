import customtkinter as ctk
from utils.helpers import *
from controllers.clinic_controller import (
    register_clinic, subscribe_clinic, get_subscription_plans
)


class ClinicRegistrationView(ctk.CTkFrame):
    def __init__(self, parent, on_success, on_back):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.on_success = on_success
        self.on_back = on_back
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Left panel
        left = ctk.CTkFrame(self, fg_color=COLORS["primary"], corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        left.grid_rowconfigure(0, weight=1)
        left.grid_columnconfigure(0, weight=1)

        brand = ctk.CTkFrame(left, fg_color="transparent")
        brand.grid(row=0, column=0)
        
        ctk.CTkLabel(brand, text="🏥",
                     font=ctk.CTkFont("Helvetica", 72)).pack(pady=(0, 16))
        ctk.CTkLabel(brand, text="Join MediQueue",
                     font=ctk.CTkFont("Helvetica", 42, "bold"),
                     text_color="white").pack()
        ctk.CTkLabel(brand, text="Register Your Hospital or Clinic",
                     font=ctk.CTkFont("Helvetica", 15),
                     text_color="#A8D4E8").pack(pady=(6, 32))
        
        features = [
            "🔐 Secure Patient Management",
            "📅 Online Appointment Booking",
            "👨‍⚕️ Doctor Scheduling",
            "📊 Analytics & Reports"
        ]
        
        for feature in features:
            pill = ctk.CTkFrame(brand, fg_color=COLORS["primary_light"],
                                corner_radius=20)
            pill.pack(pady=5, ipadx=16, ipady=6)
            ctk.CTkLabel(pill, text=feature, text_color="white",
                         font=ctk.CTkFont("Helvetica", 13)).pack()

        # Right panel
        right = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(right, fg_color="transparent")
        scroll.pack(fill="both", expand=True, pady=40)

        self._build_form(scroll)

    def _build_form(self, parent):
        """Build registration form"""
        card = Card(parent, width=500)
        card.pack(padx=20, pady=0)
        card.pack_propagate(False)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=32, fill="both", expand=True)

        ctk.CTkLabel(inner, text="Clinic Information",
                     font=ctk.CTkFont("Helvetica", 24, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(inner, text="Register your hospital or clinic",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 24))

        # Clinic name
        self.clinic_name = FormField(inner, "Clinic Name", "Your Hospital Name", width=436)
        self.clinic_name.pack(fill="x", pady=(0, 14))

        # Clinic email
        self.clinic_email = FormField(inner, "Clinic Email", "clinic@example.com", width=436)
        self.clinic_email.pack(fill="x", pady=(0, 14))

        # Clinic phone
        self.clinic_phone = FormField(inner, "Clinic Phone", "+250 7XX XXX XXX", width=436)
        self.clinic_phone.pack(fill="x", pady=(0, 14))

        # Clinic address
        self.clinic_address = FormField(inner, "Address", "Street address", width=436)
        self.clinic_address.pack(fill="x", pady=(0, 14))

        # Admin name
        ctk.CTkLabel(inner, text="Admin Account",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(12, 12))
        
        self.admin_name = FormField(inner, "Full Name", "John Doe", width=436)
        self.admin_name.pack(fill="x", pady=(0, 14))

        # Admin password
        self.admin_pass = FormField(inner, "Password", "Min 8 characters",
                                    show="•", width=436)
        self.admin_pass.pack(fill="x", pady=(0, 14))

        self.admin_pass2 = FormField(inner, "Confirm Password", "Repeat password",
                                     show="•", width=436)
        self.admin_pass2.pack(fill="x", pady=(0, 24))

        # Subscription plan selection
        ctk.CTkLabel(inner, text="Choose Subscription Plan",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(12, 12))

        self._build_plan_selector(inner)

        # Register button
        PrimaryBtn(inner, text="Register Clinic →", width=436,
                   command=self._handle_register).pack(fill="x", pady=(20, 0))
        
        # Back button
        GhostBtn(inner, text="← Back", width=436,
                command=self.on_back).pack(fill="x", pady=(8, 0))

    def _build_plan_selector(self, parent):
        """Build subscription plan selector"""
        plans = get_subscription_plans()
        self.selected_plan = ctk.StringVar(value=plans[0]['name'] if plans else '')

        for plan in plans:
            frame = ctk.CTkFrame(parent, fg_color=COLORS["surface"],
                                 corner_radius=10, border_width=2,
                                 border_color=COLORS["border"])
            frame.pack(fill="x", pady=8)

            inner = ctk.CTkFrame(frame, fg_color="transparent")
            inner.pack(padx=16, pady=12, fill="x")

            # Radio button + plan info
            top_row = ctk.CTkFrame(inner, fg_color="transparent")
            top_row.pack(fill="x", pady=(0, 8))

            radio_var = ctk.StringVar(value=plan['name'])
            radio = ctk.CTkRadioButton(
                top_row, text=plan['name'],
                variable=self.selected_plan,
                value=plan['name'],
                font=ctk.CTkFont("Helvetica", 13, "bold"),
                text_color=COLORS["text"]
            )
            radio.pack(side="left")

            price_text = f"${plan['price']}/month" if plan['duration_days'] == 30 else \
                        f"${plan['price']}/year" if plan['duration_days'] == 365 else \
                        "Free"
            
            ctk.CTkLabel(top_row, text=price_text,
                         font=ctk.CTkFont("Helvetica", 12, "bold"),
                         text_color=COLORS["accent"]).pack(side="right")

            # Features list
            if plan.get('features'):
                for feature in plan['features'][:4]:
                    ctk.CTkLabel(inner, text=f"✓ {feature}",
                                 font=ctk.CTkFont("Helvetica", 11),
                                 text_color=COLORS["text_muted"]).pack(anchor="w", pady=2)

    def _handle_register(self):
        """Handle clinic registration"""
        clinic_name = self.clinic_name.get().strip()
        clinic_email = self.clinic_email.get().strip()
        clinic_phone = self.clinic_phone.get().strip()
        clinic_address = self.clinic_address.get().strip()
        admin_name = self.admin_name.get().strip()
        admin_pass = self.admin_pass.get()
        admin_pass2 = self.admin_pass2.get()

        # Validation
        if not all([clinic_name, clinic_email, clinic_phone, clinic_address, admin_name, admin_pass]):
            alert_error("Please fill in all required fields.")
            return

        if admin_pass != admin_pass2:
            alert_error("Passwords do not match.")
            return

        if len(admin_pass) < 8:
            alert_error("Password must be at least 8 characters.")
            return

        # Register clinic
        ok, clinic_id, error = register_clinic(
            clinic_name, clinic_email, clinic_phone,
            clinic_address, admin_name, admin_pass
        )

        if not ok:
            alert_error(f"Registration failed: {error}")
            return

        # Subscribe to plan
        plan_name = self.selected_plan.get()
        ok, msg = subscribe_clinic(clinic_id, plan_name)

        if not ok:
            alert_error(f"Subscription failed: {msg}")
            return

        alert_success(
            f"Clinic registered successfully!\n\n"
            f"Admin Email: {clinic_email}\n"
            f"Plan: {plan_name}\n\n"
            f"You can now login with these credentials."
        )
        self.on_success()
