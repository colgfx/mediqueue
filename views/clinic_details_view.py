import customtkinter as ctk
from utils.helpers import *
from controllers.clinic_controller import get_clinic_details, get_clinic_services


class ClinicDetailsView(ctk.CTkFrame):
    def __init__(self, parent, clinic_id, on_book_appointment, on_back):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.clinic_id = clinic_id
        self.on_book_appointment = on_book_appointment
        self.on_back = on_back
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main scrollable area
        scroll = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg"])
        scroll.grid(row=0, column=0, sticky="nsew")

        # Header with back button
        header = ctk.CTkFrame(scroll, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)

        ctk.CTkButton(header, text="← Back to Clinics", width=150,
                     fg_color="transparent", text_color=COLORS["primary"],
                     hover_color=COLORS["surface2"],
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     command=self.on_back).pack(side="left")

        # Get clinic details
        clinic = get_clinic_details(self.clinic_id)
        
        if not clinic:
            ctk.CTkLabel(scroll, text="Clinic not found",
                        font=ctk.CTkFont("Helvetica", 16),
                        text_color=COLORS["text"]).pack(pady=40)
            return

        # Clinic hero card
        self._build_clinic_header(scroll, clinic)

        # Info cards
        self._build_info_cards(scroll, clinic)

        # Services section
        self._build_services_section(scroll, clinic)

        # CTA button
        ctk.CTkButton(scroll, text="📞 Contact Clinic",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     command=lambda: alert_success(f"Contact: {clinic['phone']}\nEmail: {clinic['email']}")
                     ).pack(pady=40)

    def _build_clinic_header(self, parent, clinic):
        """Build clinic header section"""
        card = Card(parent, fg_color=COLORS["surface"], corner_radius=16)
        card.pack(fill="x", padx=20, pady=(0, 24))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=32, fill="both")

        # Top row - name and badges
        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x", pady=(0, 16))

        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(left, text=clinic['name'],
                     font=ctk.CTkFont("Helvetica", 32, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")

        badges = ctk.CTkFrame(top, fg_color="transparent")
        badges.pack(side="right")

        # Subscription badge
        plan_color = {
            'annual': COLORS["success"],
            'monthly': COLORS["primary"],
            'free': COLORS["text_muted"]
        }.get(clinic.get('subscription_plan'), COLORS["text_muted"])

        plan_text = clinic.get('subscription_plan', 'free').title() + " Plan"
        ctk.CTkLabel(badges, text=plan_text,
                     font=ctk.CTkFont("Helvetica", 11, "bold"),
                     text_color="white", fg_color=plan_color,
                     corner_radius=6, padx=12, pady=4).pack(side="left", padx=(0, 8))

        if clinic.get('is_verified'):
            ctk.CTkLabel(badges, text="✓ Verified",
                         font=ctk.CTkFont("Helvetica", 11, "bold"),
                         text_color="white", fg_color=COLORS["success"],
                         corner_radius=6, padx=12, pady=4).pack(side="left")

        # Description
        if clinic.get('description'):
            ctk.CTkLabel(inner, text=clinic['description'],
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text"],
                         wraplength=800).pack(anchor="w", pady=(0, 16))

        # Contact info
        info_frame = ctk.CTkFrame(inner, fg_color="transparent")
        info_frame.pack(fill="x", pady=(8, 0))

        if clinic.get('address'):
            ctk.CTkLabel(info_frame, text=f"📍 {clinic['address']}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=4)

        if clinic.get('phone'):
            ctk.CTkLabel(info_frame, text=f"📞 {clinic['phone']}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=4)

        if clinic.get('email'):
            ctk.CTkLabel(info_frame, text=f"✉️ {clinic['email']}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=4)

    def _build_info_cards(self, parent, clinic):
        """Build statistics cards"""
        cards_frame = ctk.CTkFrame(parent, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=(0, 24))

        stats = [
            ("👨‍⚕️", clinic.get('doctors_count', 0), "Doctors"),
            ("📅", sum(clinic.get('appointment_stats', {}).values()), "Total Appointments"),
        ]

        for icon, value, label in stats:
            StatCard(cards_frame, label, value, icon=icon).pack(side="left", padx=8, fill="x", expand=True)

    def _build_services_section(self, parent, clinic):
        """Build services section"""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", padx=20, pady=(0, 24))

        ctk.CTkLabel(section, text="Services Offered",
                     font=ctk.CTkFont("Helvetica", 20, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 16))

        services = get_clinic_services(self.clinic_id)

        if services:
            for service in services:
                self._build_service_item(section, service)
        else:
            # Show services from JSON if available
            try:
                import json
                services_list = json.loads(clinic['services']) if clinic.get('services') else []
                
                if services_list:
                    for service_name in services_list:
                        service_card = Card(section, fg_color=COLORS["surface"], corner_radius=10)
                        service_card.pack(fill="x", pady=8)

                        inner = ctk.CTkFrame(service_card, fg_color="transparent")
                        inner.pack(padx=16, pady=12, fill="x")

                        ctk.CTkLabel(inner, text=f"✓ {service_name}",
                                     font=ctk.CTkFont("Helvetica", 13),
                                     text_color=COLORS["text"]).pack(anchor="w")
                else:
                    ctk.CTkLabel(section, text="No services listed yet",
                                 font=ctk.CTkFont("Helvetica", 12),
                                 text_color=COLORS["text_muted"]).pack(anchor="w", pady=20)
            except:
                ctk.CTkLabel(section, text="No services listed yet",
                             font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["text_muted"]).pack(anchor="w", pady=20)

    def _build_service_item(self, parent, service):
        """Build a single service item"""
        card = Card(parent, fg_color=COLORS["surface"], corner_radius=10)
        card.pack(fill="x", pady=8)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=16, pady=12, fill="x")

        ctk.CTkLabel(inner, text=f"✓ {service['service_name']}",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")

        if service.get('description'):
            ctk.CTkLabel(inner, text=service['description'],
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["text_muted"],
                         wraplength=700).pack(anchor="w", pady=(4, 0))
