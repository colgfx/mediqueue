# ============================================================
#  MediQueue - Public Landing Page
# ============================================================

import customtkinter as ctk
from utils.helpers import (
    COLORS, Card, SectionTitle, PrimaryBtn, AccentBtn,
    GhostBtn, FormField, alert_error, alert_success
)
from controllers.auth_controller import login, register_patient, register_clinic
from controllers.admin_controller import get_public_clinics, get_global_stats
from controllers.subscription_controller import PLANS
from views.forgot_password_view import open_forgot_password

SECURITY_QUESTIONS = [
    "What is the name of your first pet?",
    "What city were you born in?",
    "What is your mother's maiden name?",
    "What was the name of your primary school?",
    "What is your favourite childhood movie?",
    "What street did you grow up on?",
    "What was your childhood nickname?",
]


class LandingView(ctk.CTkFrame):
    def __init__(self, parent, on_enter_app, on_view_clinic):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.on_enter_app   = on_enter_app
        self.on_view_clinic = on_view_clinic
        self._build()

    # ──────────────────────────────────────────────────────────
    #  MAIN BUILD
    # ──────────────────────────────────────────────────────────

    def _build(self):
        self._build_nav()
        self.scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"]
        )
        self.scroll.pack(fill="both", expand=True)
        self._build_hero()
        self._build_stats_bar()
        self._build_how_it_works()
        self._build_clinics_section()
        self._build_plans_section()
        self._build_footer()

    # ──────────────────────────────────────────────────────────
    #  NAVIGATION BAR
    # ──────────────────────────────────────────────────────────

    def _build_nav(self):
        nav = ctk.CTkFrame(self, fg_color=COLORS["primary"],
                           corner_radius=0, height=68)
        nav.pack(fill="x", side="top")
        nav.pack_propagate(False)

        inner = ctk.CTkFrame(nav, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=48)

        ctk.CTkLabel(
            inner, text="🏥  MediQueue",
            font=ctk.CTkFont("Helvetica", 22, "bold"),
            text_color="white"
        ).pack(side="left")

        links_frame = ctk.CTkFrame(inner, fg_color="transparent")
        links_frame.pack(side="left", padx=40)
        nav_targets = {
            "Browse Clinics": lambda: self.scroll._parent_canvas.yview_moveto(0.28),
            "How It Works":   lambda: self.scroll._parent_canvas.yview_moveto(0.12),
            "Pricing":        lambda: self.scroll._parent_canvas.yview_moveto(0.72),
        }
        for label in ["Browse Clinics", "How It Works", "Pricing"]:
            ctk.CTkButton(
                links_frame, text=label,
                fg_color="transparent", text_color="#A8D4E8",
                hover_color=COLORS["primary_light"],
                border_width=0, height=30, width=120,
                command=nav_targets[label]
            ).pack(side="left", padx=4)

        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right")

        ctk.CTkButton(
            right, text="Register Clinic",
            fg_color="transparent", border_width=1,
            border_color="white", text_color="white",
            hover_color=COLORS["primary_light"],
            corner_radius=8, height=38, width=150,
            command=self._open_register_clinic
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            right, text="🏥  Staff / Admin",
            fg_color="transparent", border_width=1,
            border_color="white", text_color="white",
            hover_color=COLORS["primary_light"],
            corner_radius=8, height=38, width=150,
            command=self._open_staff_login
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            right, text="🧑  Patient Sign In",
            fg_color="transparent", border_width=1,
            border_color="white", text_color="white",
            hover_color=COLORS["primary_light"],
            corner_radius=8, height=38, width=160,
            command=self._open_login
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            right, text="Get Started Free →",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_light"],
            text_color="white",
            corner_radius=8, height=38, width=170,
            command=self._open_register_patient
        ).pack(side="left", padx=5)

    # ──────────────────────────────────────────────────────────
    #  HERO SECTION
    # ──────────────────────────────────────────────────────────

    def _build_hero(self):
        hero = ctk.CTkFrame(self.scroll, fg_color=COLORS["primary"],
                            corner_radius=16)
        hero.pack(fill="x", padx=24, pady=(24, 0))

        inner = ctk.CTkFrame(hero, fg_color="transparent")
        inner.pack(padx=80, pady=64)

        ctk.CTkLabel(
            inner,
            text="The Smarter Way to\nManage Clinic Appointments",
            font=ctk.CTkFont("Helvetica", 40, "bold"),
            text_color="white", justify="center"
        ).pack()

        ctk.CTkLabel(
            inner,
            text="Browse clinics and hospitals, discover their services,\n"
                 "and get matched with the right doctor in minutes.",
            font=ctk.CTkFont("Helvetica", 16),
            text_color="#A8D4E8", justify="center"
        ).pack(pady=(14, 36))

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack()

        ctk.CTkButton(
            btn_row, text="📅  Book an Appointment",
            fg_color=COLORS["accent"], hover_color=COLORS["accent_light"],
            text_color="white",
            corner_radius=10, height=52, width=230,
            command=self._open_register_patient
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_row, text="Register Your Clinic →",
            fg_color="transparent", border_width=2,
            border_color="white", text_color="white",
            hover_color=COLORS["primary_light"],
            corner_radius=10, height=52, width=230,
            command=self._open_register_clinic
        ).pack(side="left", padx=10)

        trust = ctk.CTkFrame(inner, fg_color="transparent")
        trust.pack(pady=(32, 0))
        badge_actions = {
            "Secure & Private": lambda: self.scroll._parent_canvas.yview_moveto(0.90),
            "Free to patients": lambda: self._open_register_patient(),
            "Instant booking":  lambda: self.scroll._parent_canvas.yview_moveto(0.12),
            "Verified clinics": lambda: self.scroll._parent_canvas.yview_moveto(0.28),
        }
        for icon, label in [
            ("🔒", "Secure & Private"),
            ("🆓", "Free to patients"),
            ("⚡", "Instant booking"),
            ("🏥", "Verified clinics"),
        ]:
            pill = ctk.CTkFrame(trust, fg_color=COLORS["primary_light"],
                                corner_radius=20, cursor="hand2")
            pill.pack(side="left", padx=8)
            lbl = ctk.CTkLabel(pill, text=f"{icon}  {label}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color="white", cursor="hand2")
            lbl.pack(padx=16, pady=6)
            lbl.bind("<Button-1>", lambda e, l=label: badge_actions[l]())
            pill.bind("<Button-1>", lambda e, l=label: badge_actions[l]())

    # ──────────────────────────────────────────────────────────
    #  STATS BAR
    # ──────────────────────────────────────────────────────────

    def _build_stats_bar(self):
        stats = get_global_stats()
        bar = ctk.CTkFrame(self.scroll, fg_color=COLORS["surface"],
                           corner_radius=14)
        bar.pack(fill="x", padx=24, pady=20)
        bar.grid_columnconfigure((0, 1, 2, 3), weight=1)

        items = [
            (str(stats.get("clinics", 0)),     "Clinics & Hospitals", "🏥", COLORS["primary"]),
            (str(stats.get("doctors", 0)),      "Registered Doctors",  "👨‍⚕️", COLORS["accent"]),
            (str(stats.get("patients", 0)),     "Patients Served",     "🧑",  COLORS["confirmed"]),
            (str(stats.get("appointments", 0)), "Appointments Booked", "📅",  COLORS["pending"]),
        ]
        for col, (val, label, icon, color) in enumerate(items):
            cell = ctk.CTkFrame(bar, fg_color="transparent")
            cell.grid(row=0, column=col, padx=20, pady=24, sticky="nsew")
            ctk.CTkLabel(cell, text=icon,
                         font=ctk.CTkFont("Helvetica", 30)).pack()
            ctk.CTkLabel(cell, text=val,
                         font=ctk.CTkFont("Helvetica", 30, "bold"),
                         text_color=color).pack()
            ctk.CTkLabel(cell, text=label,
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=COLORS["text_muted"]).pack()

    # ──────────────────────────────────────────────────────────
    #  HOW IT WORKS
    # ──────────────────────────────────────────────────────────

    def _build_how_it_works(self):
        section = ctk.CTkFrame(self.scroll, fg_color="transparent")
        section.pack(fill="x", padx=24, pady=(8, 16))

        ctk.CTkLabel(
            section, text="How MediQueue Works",
            font=ctk.CTkFont("Helvetica", 26, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(
            section, text="Get the care you need in three simple steps",
            font=ctk.CTkFont("Helvetica", 14),
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(0, 20))

        steps_row = ctk.CTkFrame(section, fg_color="transparent")
        steps_row.pack(fill="x")
        steps_row.grid_columnconfigure((0, 2, 4), weight=3)
        steps_row.grid_columnconfigure((1, 3), weight=1)

        steps = [
            ("1", "🔍", "Browse Clinics",
             "Search clinics and hospitals and see what they specialise in"),
            None,
            ("2", "📝", "Describe Your Condition",
             "Tell us what you are experiencing when requesting an appointment"),
            None,
            ("3", "✅", "Get Confirmed",
             "A receptionist reviews your request and assigns the right doctor"),
        ]

        col = 0
        for step in steps:
            if step is None:
                ctk.CTkLabel(steps_row, text="→",
                             font=ctk.CTkFont("Helvetica", 28),
                             text_color=COLORS["border"]).grid(
                    row=0, column=col, pady=40)
                col += 1
                continue

            num, icon, title, desc = step
            card = Card(steps_row)
            card.grid(row=0, column=col, padx=6, sticky="nsew")
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=20, pady=24)

            circle = ctk.CTkFrame(inner, fg_color=COLORS["primary"],
                                  corner_radius=20, width=40, height=40)
            circle.pack()
            circle.pack_propagate(False)
            ctk.CTkLabel(circle, text=num,
                         font=ctk.CTkFont("Helvetica", 16, "bold"),
                         text_color="white").place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(inner, text=icon,
                         font=ctk.CTkFont("Helvetica", 28)).pack(pady=(12, 4))
            ctk.CTkLabel(inner, text=title,
                         font=ctk.CTkFont("Helvetica", 14, "bold"),
                         text_color=COLORS["text"]).pack()
            ctk.CTkLabel(inner, text=desc,
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"],
                         wraplength=180, justify="center").pack(pady=(6, 0))
            col += 1

    # ──────────────────────────────────────────────────────────
    #  BROWSE CLINICS
    # ──────────────────────────────────────────────────────────

    def _build_clinics_section(self):
        section = ctk.CTkFrame(self.scroll, fg_color="transparent")
        section.pack(fill="x", padx=24, pady=8)

        hdr = ctk.CTkFrame(section, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(hdr, text="🏥  Clinics & Hospitals on MediQueue",
                     font=ctk.CTkFont("Helvetica", 24, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(hdr,
                     text="Click any clinic to see their full profile, services, and available doctors",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w")

        search_row = ctk.CTkFrame(section, fg_color="transparent")
        search_row.pack(fill="x", pady=(0, 20))

        self.search_entry = ctk.CTkEntry(
            search_row,
            placeholder_text="🔍  Search by clinic name or service...",
            height=46, width=460,
            fg_color=COLORS["surface"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 14),
            corner_radius=10
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda e: self._do_search())

        ctk.CTkButton(
            search_row, text="Search",
            height=46, width=110,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_dark"],
            text_color="white",
            corner_radius=10, command=self._do_search
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            search_row, text="Show All",
            height=46, width=100,
            fg_color="transparent", border_width=1,
            border_color=COLORS["border"], text_color=COLORS["text"],
            hover_color=COLORS["surface2"],
            corner_radius=10,
            command=lambda: self._load_clinics()
        ).pack(side="left")

        self.clinics_frame = ctk.CTkFrame(section, fg_color="transparent")
        self.clinics_frame.pack(fill="x")
        self._load_clinics()

    def _do_search(self):
        term = self.search_entry.get().strip()
        self._load_clinics(term if term else None)

    def _load_clinics(self, search=None):
        for w in self.clinics_frame.winfo_children():
            w.destroy()

        clinics = get_public_clinics(search) or []

        if not clinics:
            empty = Card(self.clinics_frame)
            empty.pack(fill="x", pady=20)
            ctk.CTkLabel(empty,
                         text="🔍  No clinics found. Try a different search.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
            return

        row_frame = None
        for i, clinic in enumerate(clinics):
            if i % 2 == 0:
                row_frame = ctk.CTkFrame(self.clinics_frame, fg_color="transparent")
                row_frame.pack(fill="x", pady=6)
                row_frame.grid_columnconfigure((0, 1), weight=1)
            self._clinic_card(row_frame, clinic, col=i % 2)

    def _clinic_card(self, parent, clinic, col):
        plan_colors = {
            "trial":      COLORS["confirmed"],
            "starter":    COLORS["primary_light"],
            "growth":     COLORS["accent"],
            "enterprise": COLORS["primary"],
        }
        bar_color = plan_colors.get(
            clinic.get("subscription_plan", "trial"), COLORS["primary"])

        card = ctk.CTkFrame(parent, fg_color=COLORS["surface"],
                            corner_radius=14, cursor="hand2")
        card.grid(row=0, column=col, padx=6, sticky="nsew")

        ctk.CTkFrame(card, height=5, fg_color=bar_color,
                     corner_radius=0).pack(fill="x")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", padx=20, pady=18)

        name_row = ctk.CTkFrame(inner, fg_color="transparent")
        name_row.pack(fill="x")
        name_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(name_row, text=clinic["name"],
                     font=ctk.CTkFont("Helvetica", 17, "bold"),
                     text_color=COLORS["text"]).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            name_row,
            text=f"  {clinic.get('subscription_plan','trial').title()}  ",
            font=ctk.CTkFont("Helvetica", 10, "bold"),
            text_color="white", fg_color=bar_color, corner_radius=6
        ).grid(row=0, column=1, padx=(8, 0))

        for icon, field in [("📍", "address"), ("📞", "phone"), ("✉️", "email")]:
            val = clinic.get(field)
            if val:
                ctk.CTkLabel(inner, text=f"{icon}  {val}",
                             font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))

        dc = clinic.get("doctor_count", 0)
        ctk.CTkLabel(inner,
                     text=f"👨‍⚕️  {dc} doctor{'s' if dc != 1 else ''}",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(10, 4))

        services_raw = clinic.get("services") or ""
        services = [s.strip() for s in services_raw.split("|") if s.strip()]

        if services:
            tags_outer = ctk.CTkFrame(inner, fg_color="transparent")
            tags_outer.pack(anchor="w", pady=(0, 8))
            row_f = ctk.CTkFrame(tags_outer, fg_color="transparent")
            row_f.pack(anchor="w")
            for j, svc in enumerate(services[:6]):
                if j == 3:
                    row_f = ctk.CTkFrame(tags_outer, fg_color="transparent")
                    row_f.pack(anchor="w", pady=(2, 0))
                ctk.CTkLabel(row_f, text=svc,
                             font=ctk.CTkFont("Helvetica", 11),
                             text_color=COLORS["primary"],
                             fg_color=COLORS["bg"],
                             corner_radius=6, padx=8, pady=3
                             ).pack(side="left", padx=(0, 4))
            if len(services) > 6:
                ctk.CTkLabel(inner, text=f"  +{len(services)-6} more",
                             font=ctk.CTkFont("Helvetica", 11),
                             text_color=COLORS["text_muted"]).pack(anchor="w")
        else:
            ctk.CTkLabel(inner, text="Services coming soon",
                         font=ctk.CTkFont("Helvetica", 11),
                         text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 8))

        ctk.CTkFrame(inner, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(8, 12))

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x")
        btn_row.grid_columnconfigure((0, 1), weight=1)

        PrimaryBtn(btn_row, text="View Profile",
                   height=38, font=ctk.CTkFont("Helvetica", 12, "bold"),
                   command=lambda c=clinic: self.on_view_clinic(c)
                   ).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        AccentBtn(btn_row, text="📅  Book",
                  height=38, font=ctk.CTkFont("Helvetica", 12, "bold"),
                  command=lambda c=clinic: self.on_enter_app(None, book_clinic_id=c["id"])
                  ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    # ──────────────────────────────────────────────────────────
    #  PRICING PLANS
    # ──────────────────────────────────────────────────────────

    def _build_plans_section(self):
        section = ctk.CTkFrame(self.scroll, fg_color=COLORS["primary"],
                               corner_radius=16)
        section.pack(fill="x", padx=24, pady=24)

        inner = ctk.CTkFrame(section, fg_color="transparent")
        inner.pack(fill="x", padx=48, pady=40)

        ctk.CTkLabel(inner, text="Simple, Transparent Pricing",
                     font=ctk.CTkFont("Helvetica", 28, "bold"),
                     text_color="white").pack()
        ctk.CTkLabel(inner,
                     text="Start free for 30 days. No credit card required. Upgrade anytime.",
                     font=ctk.CTkFont("Helvetica", 15),
                     text_color="#A8D4E8").pack(pady=(10, 32))

        plans_row = ctk.CTkFrame(inner, fg_color="transparent")
        plans_row.pack(fill="x")
        plans_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        for col, (pk, plan) in enumerate(PLANS.items()):
            self._plan_card(plans_row, pk, plan, col)

    def _plan_card(self, parent, pk, plan, col):
        is_popular = plan.get("popular", False)
        bg = COLORS["accent"] if is_popular else COLORS["primary_dark"]

        card = ctk.CTkFrame(parent, fg_color=bg, corner_radius=14)
        card.grid(row=0, column=col, padx=6, sticky="nsew")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=22, pady=22, fill="both")

        if is_popular:
            ctk.CTkLabel(inner, text="⭐  MOST POPULAR",
                         font=ctk.CTkFont("Helvetica", 10, "bold"),
                         text_color="white",
                         fg_color=COLORS["primary_dark"],
                         corner_radius=6, padx=8, pady=3).pack(pady=(0, 8))

        ctk.CTkLabel(inner, text=plan["icon"],
                     font=ctk.CTkFont("Helvetica", 30)).pack()
        ctk.CTkLabel(inner, text=plan["name"],
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color="white").pack(pady=(4, 0))
        ctk.CTkLabel(inner, text=plan["tagline"],
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8", wraplength=160).pack(pady=(4, 10))

        if plan["price_monthly"] == 0:
            ctk.CTkLabel(inner, text="FREE",
                         font=ctk.CTkFont("Helvetica", 34, "bold"),
                         text_color="white").pack()
            ctk.CTkLabel(inner, text="30 days  •  No card",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color="#A8D4E8").pack()
        else:
            ctk.CTkLabel(inner, text=f"${plan['price_monthly']}",
                         font=ctk.CTkFont("Helvetica", 34, "bold"),
                         text_color="white").pack()
            ctk.CTkLabel(inner,
                         text=f"per month  •  ${plan['price_annual']}/year",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color="#A8D4E8").pack()

        ctk.CTkFrame(inner, height=1, fg_color="#1A6A8C").pack(fill="x", pady=14)

        for feat in plan["features"]:
            feat_row = ctk.CTkFrame(inner, fg_color="transparent")
            feat_row.pack(anchor="w", pady=2)
            ctk.CTkLabel(feat_row, text="✓",
                         font=ctk.CTkFont("Helvetica", 12, "bold"),
                         text_color=COLORS["confirmed"]).pack(side="left", padx=(0, 6))
            ctk.CTkLabel(feat_row, text=feat,
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color="#D4EAF5").pack(side="left")

        ctk.CTkButton(
            inner,
            text="Start Free Trial" if pk == "trial" else f"Get {plan['name']}",
            fg_color="white", hover_color=COLORS["bg"],
            text_color=COLORS["primary"],
            corner_radius=8, height=42,
            command=self._open_register_clinic
        ).pack(fill="x", pady=(16, 0))

    # ──────────────────────────────────────────────────────────
    #  FOOTER
    # ──────────────────────────────────────────────────────────

    def _build_footer(self):
        footer = ctk.CTkFrame(self.scroll, fg_color=COLORS["text"],
                              corner_radius=0)
        footer.pack(fill="x", pady=(24, 0))

        outer = ctk.CTkFrame(footer, fg_color="transparent")
        outer.pack(padx=48, pady=32, fill="x")
        outer.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Logo column
        logo_col = ctk.CTkFrame(outer, fg_color="transparent")
        logo_col.grid(row=0, column=0, sticky="nw")
        ctk.CTkLabel(logo_col, text="🏥  MediQueue",
                     font=ctk.CTkFont("Helvetica", 20, "bold"),
                     text_color="white").pack(anchor="w")
        ctk.CTkLabel(logo_col,
                     text="Connecting patients\nwith the right care.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(anchor="w", pady=(8, 0))

        # Link columns
        for col, (title, links) in enumerate([
            ("For Patients",  ["Create Account", "Browse Clinics", "Book Appointment"]),
            ("For Clinics",   ["Register Clinic", "Pricing", "Staff Portal"]),
            ("Platform",      ["About MediQueue", "Privacy Policy", "Terms of Service"]),
        ], start=1):
            col_f = ctk.CTkFrame(outer, fg_color="transparent")
            col_f.grid(row=0, column=col, sticky="nw", padx=20)
            ctk.CTkLabel(col_f, text=title,
                         font=ctk.CTkFont("Helvetica", 13, "bold"),
                         text_color="white").pack(anchor="w")
            for link in links:
                ctk.CTkLabel(col_f, text=link,
                             font=ctk.CTkFont("Helvetica", 12),
                             text_color=COLORS["text_muted"],
                             cursor="hand2").pack(anchor="w", pady=2)

        # Bottom bar
        bottom = ctk.CTkFrame(footer, fg_color="#0D1520",
                              corner_radius=0, height=40)
        bottom.pack(fill="x")
        bottom.pack_propagate(False)
        ctk.CTkLabel(
            bottom,
            text="© 2025 MediQueue  •  All rights reserved  •  Built for Africa",
            font=ctk.CTkFont("Helvetica", 11),
            text_color=COLORS["text_muted"]
        ).place(relx=0.5, rely=0.5, anchor="center")

    # ──────────────────────────────────────────────────────────
    #  PATIENT LOGIN  — raw Toplevel, no Dialog wrapper
    #  This guarantees the Sign In button is ALWAYS visible
    # ──────────────────────────────────────────────────────────

    # ──────────────────────────────────────────────────────────
    #  STAFF / ADMIN LOGIN
    # ──────────────────────────────────────────────────────────

    def _open_staff_login(self):
        win = ctk.CTkToplevel(self)
        win.title("Staff & Admin Sign In")
        win.resizable(False, False)
        win.configure(fg_color=COLORS["bg"])
        win.grab_set()
        win.focus_set()

        W, H = 480, 560
        win.update_idletasks()
        try:
            px = self.winfo_rootx() + (self.winfo_width()  - W) // 2
            py = self.winfo_rooty() + (self.winfo_height() - H) // 2
            win.geometry(f"{W}x{H}+{max(px, 0)}+{max(py, 0)}")
        except Exception:
            win.geometry(f"{W}x{H}+200+100")

        hdr = ctk.CTkFrame(win, fg_color=COLORS["primary"],
                           corner_radius=0, height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🏥  Staff & Admin Sign In",
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(hdr, text="✕", width=34, height=34,
                      fg_color="transparent",
                      hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=win.destroy).pack(side="right", padx=12)

        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=24)

        ctk.CTkLabel(body, text="Welcome back",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(body,
                     text="Sign in as clinic admin, doctor, receptionist, or super admin.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"],
                     wraplength=420, justify="left").pack(anchor="w", pady=(4, 16))

        info_box = ctk.CTkFrame(body, fg_color=COLORS["surface"],
                                corner_radius=8, border_width=1,
                                border_color=COLORS["border"])
        info_box.pack(fill="x", pady=(0, 18))
        ctk.CTkLabel(info_box,
                     text="💡  Super Admin login: admin@mediqueue.com / admin123\n"
                          "   Clinic staff: use the email & password your clinic admin created for you.",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(padx=12, pady=10, anchor="w")

        ctk.CTkLabel(body, text="Email Address",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        email_entry = ctk.CTkEntry(
            body, placeholder_text="your@email.com",
            height=42, fg_color=COLORS["surface"],
            border_color=COLORS["border"], text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13), corner_radius=8
        )
        email_entry.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(body, text="Password",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        pass_entry = ctk.CTkEntry(
            body, placeholder_text="Your password",
            show="•", height=42,
            fg_color=COLORS["surface"],
            border_color=COLORS["border"], text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13), corner_radius=8
        )
        pass_entry.pack(fill="x", pady=(0, 24))

        def do_staff_login():
            email    = email_entry.get().strip()
            password = pass_entry.get()
            if not email or not password:
                alert_error("Please enter your email and password.")
                return
            user, err = login(email, password)
            if not user:
                alert_error(err or "Invalid email or password.")
                return
            if user["role"] == "patient":
                alert_error(
                    "This login is for staff and admins only.\n\n"
                    "Patients: please use the \'Patient Sign In\' button instead."
                )
                return
            win.destroy()
            self.on_enter_app(user)

        win.bind("<Return>",         lambda e: do_staff_login())
        email_entry.bind("<Return>", lambda e: do_staff_login())
        pass_entry.bind("<Return>",  lambda e: do_staff_login())

        ctk.CTkButton(
            body, text="🔐  Sign In",
            height=46,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            text_color="white",
            corner_radius=8,
            command=do_staff_login
        ).pack(fill="x")

    def _open_login_for_booking(self, book_clinic_id=None):
        """Opens patient login; on success routes directly to booking for that clinic."""
        win = ctk.CTkToplevel(self)
        win.title("Sign In to Book")
        win.resizable(False, False)
        win.configure(fg_color=COLORS["bg"])
        win.grab_set()
        win.focus_set()

        W, H = 460, 520
        win.update_idletasks()
        try:
            px = self.winfo_rootx() + (self.winfo_width()  - W) // 2
            py = self.winfo_rooty() + (self.winfo_height() - H) // 2
            win.geometry(f"{W}x{H}+{max(px,0)}+{max(py,0)}")
        except Exception:
            win.geometry(f"{W}x{H}+200+100")

        hdr = ctk.CTkFrame(win, fg_color=COLORS["primary"], corner_radius=0, height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🔐  Sign In to Book Appointment",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(hdr, text="✕", width=34, height=34,
                      fg_color="transparent", hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=win.destroy).pack(side="right", padx=12)

        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=24)

        ctk.CTkLabel(body, text="Patient Sign In",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(body,
                     text="Sign in to your patient account to continue booking.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 20))

        ctk.CTkLabel(body, text="Email Address",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        email_e = ctk.CTkEntry(body, placeholder_text="you@example.com",
                               height=42, fg_color=COLORS["surface"],
                               border_color=COLORS["border"], text_color=COLORS["text"],
                               font=ctk.CTkFont("Helvetica", 13), corner_radius=8)
        email_e.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(body, text="Password",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        pass_e = ctk.CTkEntry(body, placeholder_text="Your password",
                              show="•", height=42, fg_color=COLORS["surface"],
                              border_color=COLORS["border"], text_color=COLORS["text"],
                              font=ctk.CTkFont("Helvetica", 13), corner_radius=8)
        pass_e.pack(fill="x", pady=(0, 24))

        def do_login():
            em = email_e.get().strip()
            pw = pass_e.get()
            if not em or not pw:
                alert_error("Please enter your email and password.")
                return
            user, err = login(em, pw)
            if not user:
                alert_error(err or "Invalid email or password.")
                return
            if user["role"] != "patient":
                alert_error("This login is for patients only.\n\nStaff: use the Staff/Admin button.")
                return
            win.destroy()
            self.on_enter_app(user, book_clinic_id=book_clinic_id)

        win.bind("<Return>",       lambda e: do_login())
        email_e.bind("<Return>",   lambda e: do_login())
        pass_e.bind("<Return>",    lambda e: do_login())

        ctk.CTkButton(body, text="🔐  Sign In & Continue",
                      height=46, fg_color=COLORS["primary"],
                      hover_color=COLORS["primary_dark"], text_color="white",
                      corner_radius=8, command=do_login).pack(fill="x", pady=(0,14))

        ctk.CTkFrame(body, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(0,12))
        ctk.CTkLabel(body, text="No account yet?",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack()
        ctk.CTkButton(body, text="Create a Free Patient Account →",
                      height=40, fg_color="transparent", border_width=1,
                      border_color=COLORS["border"], text_color=COLORS["text"],
                      hover_color=COLORS["surface2"], corner_radius=8,
                      command=lambda: (win.destroy(), self._open_register_patient())
                      ).pack(fill="x", pady=(8, 0))

    def _open_login(self):
        win = ctk.CTkToplevel(self)
        win.title("Patient Sign In")
        win.resizable(False, False)
        win.configure(fg_color=COLORS["bg"])
        win.grab_set()
        win.focus_set()
        win.geometry("460x590+200+80")

        # ── Header ──────────────────────────────────────────
        hdr = ctk.CTkFrame(win, fg_color=COLORS["primary"],
                           corner_radius=0, height=56)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🧑  Patient Sign In",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(hdr, text="✕", width=36, height=36,
                      fg_color="transparent",
                      hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=win.destroy).pack(side="right", padx=10)

        # ── Sign In button at BOTTOM — packed first so it never gets cut ──
        btn_frame = ctk.CTkFrame(win, fg_color="transparent", height=130)
        btn_frame.pack(fill="x", side="bottom", padx=28, pady=(0, 20))
        btn_frame.pack_propagate(False)

        ctk.CTkButton(
            btn_frame, text="🔐   Sign In",
            height=50,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            text_color="white",
            corner_radius=10,
            command=lambda: do_login()
        ).pack(fill="x", pady=(0, 10))

        ctk.CTkFrame(btn_frame, height=1,
                     fg_color=COLORS["border"]).pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(btn_frame, text="No account yet?",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack()
        ctk.CTkButton(
            btn_frame, text="Create a Free Account →",
            height=38,
            fg_color="transparent", border_width=1,
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            hover_color=COLORS["surface2"],
            corner_radius=8,
            command=lambda: (win.destroy(), self._open_register_patient())
        ).pack(fill="x", pady=(6, 0))

        # ── Body fields — fills remaining space ─────────────
        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=(20, 8))

        ctk.CTkLabel(body, text="Welcome back to MediQueue",
                     font=ctk.CTkFont("Helvetica", 17, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(body,
                     text="Sign in to book appointments and track your health.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 22))

        ctk.CTkLabel(body, text="Email Address",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w")
        email_entry = ctk.CTkEntry(
            body, placeholder_text="you@example.com",
            height=44, fg_color=COLORS["surface"],
            border_color=COLORS["border"], text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13), corner_radius=8)
        email_entry.pack(fill="x", pady=(4, 16))

        ctk.CTkLabel(body, text="Password",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w")
        pass_entry = ctk.CTkEntry(
            body, placeholder_text="Your password",
            show="•", height=44,
            fg_color=COLORS["surface"],
            border_color=COLORS["border"], text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13), corner_radius=8)
        pass_entry.pack(fill="x", pady=(4, 6))

        ctk.CTkButton(
            body, text="Forgot password?",
            fg_color="transparent", text_color=COLORS["primary"],
            hover_color=COLORS["surface"],
            height=22, anchor="e",
            command=lambda: (win.destroy(), open_forgot_password(self))
        ).pack(anchor="e")

        def do_login():
            email    = email_entry.get().strip()
            password = pass_entry.get()
            if not email:
                alert_error("Please enter your email address.")
                return
            if not password:
                alert_error("Please enter your password.")
                return
            user, err = login(email, password)
            if not user:
                alert_error(err or "Login failed. Check your credentials.")
                return
            if user["role"] != "patient":
                alert_error(
                    "This login is for patients only.\n\n"
                    "Staff: please use the 'Staff / Admin' button instead."
                )
                return
            win.destroy()
            self.on_enter_app(user)

        win.bind("<Return>",         lambda e: do_login())
        email_entry.bind("<Return>", lambda e: do_login())
        pass_entry.bind("<Return>",  lambda e: do_login())
        email_entry.focus_set()


    # ──────────────────────────────────────────────────────────
    #  PATIENT REGISTRATION
    # ──────────────────────────────────────────────────────────

    def _open_register_patient(self):
        win = ctk.CTkToplevel(self)
        win.title("Create Patient Account")
        win.resizable(False, False)
        win.configure(fg_color=COLORS["bg"])
        win.grab_set()
        win.focus_set()

        W, H = 500, 700
        win.update_idletasks()
        try:
            px = self.winfo_rootx() + (self.winfo_width()  - W) // 2
            py = self.winfo_rooty() + (self.winfo_height() - H) // 2
            win.geometry(f"{W}x{H}+{max(px, 0)}+{max(py, 0)}")
        except Exception:
            win.geometry(f"{W}x{H}+200+30")

        hdr = ctk.CTkFrame(win, fg_color=COLORS["primary"],
                           corner_radius=0, height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="Create Patient Account",
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(hdr, text="✕", width=34, height=34,
                      fg_color="transparent",
                      hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=win.destroy).pack(side="right", padx=12)

        # Long form — scrollable is fine here, no buttons lost
        body = ctk.CTkScrollableFrame(win, fg_color="transparent",
                                      scrollbar_button_color=COLORS["border"])
        body.pack(fill="both", expand=True, padx=28, pady=20)

        ctk.CTkLabel(body, text="Create your free MediQueue account",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(body, text="Free forever for patients. No credit card needed.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 16))

        name_f  = FormField(body, "Full Name",        "John Doe",             width=440)
        name_f.pack(fill="x", pady=(0, 10))
        email_f = FormField(body, "Email Address",    "you@example.com",      width=440)
        email_f.pack(fill="x", pady=(0, 10))
        phone_f = FormField(body, "Phone Number",     "+250 7XX XXX XXX",     width=440)
        phone_f.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(body, text="Gender",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        gender_m = ctk.CTkOptionMenu(body, values=["Male", "Female", "Other"],
                                      width=440, height=42,
                                      fg_color=COLORS["surface"],
                                      button_color=COLORS["primary"],
                                      text_color=COLORS["text"],
                                      font=ctk.CTkFont("Helvetica", 13))
        gender_m.pack(fill="x", pady=(0, 10))

        dob_f   = FormField(body, "Date of Birth",    "YYYY-MM-DD",           width=440)
        dob_f.pack(fill="x", pady=(0, 10))
        pass_f  = FormField(body, "Password",         "Minimum 8 characters", show="•", width=440)
        pass_f.pack(fill="x", pady=(0, 10))
        pass2_f = FormField(body, "Confirm Password", "Repeat your password", show="•", width=440)
        pass2_f.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(body, text="Security Question  (for password recovery)",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        sec_q = ctk.CTkOptionMenu(body, values=SECURITY_QUESTIONS,
                                   width=440, height=42,
                                   fg_color=COLORS["surface"],
                                   button_color=COLORS["primary"],
                                   text_color=COLORS["text"],
                                   font=ctk.CTkFont("Helvetica", 12))
        sec_q.pack(fill="x", pady=(0, 10))
        sec_a = FormField(body, "Your Answer",
                          "Answer to the question above", width=440)
        sec_a.pack(fill="x", pady=(0, 20))

        def submit():
            if not all([name_f.get(), email_f.get(), phone_f.get(),
                        dob_f.get(), pass_f.get(), sec_a.get()]):
                alert_error("Please fill in all fields.")
                return
            if pass_f.get() != pass2_f.get():
                alert_error("Passwords do not match.")
                return
            if len(pass_f.get()) < 8:
                alert_error("Password must be at least 8 characters.")
                return
            ok, result = register_patient(
                name_f.get().strip(), email_f.get().strip(),
                phone_f.get().strip(), pass_f.get(),
                gender_m.get(), dob_f.get().strip(),
                sec_q.get(), sec_a.get().strip()
            )
            if not ok:
                alert_error(result)
                return
            win.destroy()
            alert_success("Account created! Signing you in...")
            user, _ = login(email_f.get().strip(), pass_f.get())
            if user:
                self.on_enter_app(user)

        ctk.CTkButton(
            body, text="Create Account — It's Free →",
            height=46,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_light"],
            text_color="white",
            corner_radius=8,
            command=submit
        ).pack(fill="x")

        ctk.CTkLabel(body,
                     text="By creating an account you agree to our Terms of Service.",
                     font=ctk.CTkFont("Helvetica", 10),
                     text_color=COLORS["text_muted"]).pack(pady=(8, 4))

    # ──────────────────────────────────────────────────────────
    #  CLINIC REGISTRATION
    # ──────────────────────────────────────────────────────────

    def _open_register_clinic(self):
        win = ctk.CTkToplevel(self)
        win.title("Register Your Clinic")
        win.resizable(False, False)
        win.configure(fg_color=COLORS["bg"])
        win.grab_set()
        win.focus_set()

        W, H = 560, 740
        win.update_idletasks()
        try:
            px = self.winfo_rootx() + (self.winfo_width()  - W) // 2
            py = self.winfo_rooty() + (self.winfo_height() - H) // 2
            win.geometry(f"{W}x{H}+{max(px, 0)}+{max(py, 0)}")
        except Exception:
            win.geometry(f"{W}x{H}+100+10")

        hdr = ctk.CTkFrame(win, fg_color=COLORS["primary"],
                           corner_radius=0, height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="Register Your Clinic / Hospital",
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(hdr, text="✕", width=34, height=34,
                      fg_color="transparent",
                      hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=win.destroy).pack(side="right", padx=12)

        body = ctk.CTkScrollableFrame(win, fg_color="transparent",
                                      scrollbar_button_color=COLORS["border"])
        body.pack(fill="both", expand=True, padx=28, pady=20)

        ctk.CTkLabel(body, text="Join MediQueue as a Healthcare Provider",
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(body,
                     text="Get started in minutes. 30 days free, no card required.",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 16))

        ctk.CTkLabel(body, text="Clinic Information",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 8))

        cname_f  = FormField(body, "Clinic / Hospital Name",
                             "City Medical Centre", width=500)
        cname_f.pack(fill="x", pady=(0, 10))
        cphone_f = FormField(body, "Phone Number",
                             "+250 7XX XXX XXX", width=500)
        cphone_f.pack(fill="x", pady=(0, 10))
        cemail_f = FormField(body, "Clinic Email",
                             "info@clinic.com", width=500)
        cemail_f.pack(fill="x", pady=(0, 10))
        caddr_f  = FormField(body, "Physical Address",
                             "123 Health Street, Kigali", width=500)
        caddr_f.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(body, text="Your Admin Account",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 8))

        aname_f  = FormField(body, "Your Full Name",
                             "Jane Doe", width=500)
        aname_f.pack(fill="x", pady=(0, 10))
        aemail_f = FormField(body, "Admin Email",
                             "admin@youremail.com", width=500)
        aemail_f.pack(fill="x", pady=(0, 10))
        apass_f  = FormField(body, "Admin Password",
                             "Minimum 8 characters", show="•", width=500)
        apass_f.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(body, text="Security Question  (for password recovery)",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        sec_q = ctk.CTkOptionMenu(body, values=SECURITY_QUESTIONS,
                                   width=500, height=42,
                                   fg_color=COLORS["surface"],
                                   button_color=COLORS["primary"],
                                   text_color=COLORS["text"],
                                   font=ctk.CTkFont("Helvetica", 12))
        sec_q.pack(fill="x", pady=(0, 10))
        sec_a = FormField(body, "Your Answer",
                          "Answer to the question above", width=500)
        sec_a.pack(fill="x", pady=(0, 20))

        # ── Certificate Upload ────────────────────────────────
        ctk.CTkLabel(body, text="📎  Clinic Certificate / License",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(body,
                     text="Upload your official clinic/hospital registration certificate.\n"
                          "Accepted formats: PDF, JPG, PNG. Required for approval.",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"],
                     justify="left").pack(anchor="w", pady=(0, 8))

        cert_path_var = ctk.StringVar(value="")
        cert_row = ctk.CTkFrame(body, fg_color=COLORS["surface"],
                                corner_radius=8, border_width=1,
                                border_color=COLORS["border"])
        cert_row.pack(fill="x", pady=(0, 4))
        cert_label = ctk.CTkLabel(cert_row,
                                  text="No file selected",
                                  font=ctk.CTkFont("Helvetica", 12),
                                  text_color=COLORS["text_muted"],
                                  anchor="w")
        cert_label.pack(side="left", padx=14, pady=10, fill="x", expand=True)

        def pick_cert():
            import os
            from tkinter import filedialog
            path = filedialog.askopenfilename(
                title="Select Clinic Certificate",
                filetypes=[
                    ("Documents & Images", "*.pdf *.PDF *.jpg *.jpeg *.JPG *.png *.PNG"),
                    ("PDF files", "*.pdf *.PDF"),
                    ("Images", "*.jpg *.jpeg *.png *.PNG"),
                    ("All files", "*.*"),
                ]
            )
            if path:
                cert_path_var.set(path)
                fname = os.path.basename(path)
                cert_label.configure(text=f"✅  {fname}", text_color=COLORS["success"])

        ctk.CTkButton(cert_row, text="Browse…", width=100,
                      fg_color=COLORS["primary"],
                      hover_color=COLORS["primary_dark"],
                      text_color="white",
                      height=34, corner_radius=6,
                      command=pick_cert).pack(side="right", padx=10, pady=8)

        ctk.CTkLabel(body,
                     text="⚠️  Your clinic will remain inactive until our team reviews\n"
                          "   your certificate and approves your registration.\n"
                          "   You will receive an email notification once approved.",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["warning"],
                     justify="left").pack(anchor="w", pady=(8, 16))

        ctk.CTkLabel(body, text="Choose Your Plan",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 8))

        plan_var = ctk.StringVar(value="trial")
        for pk, plan in PLANS.items():
            price = ("Free — 30 days" if plan["price_monthly"] == 0
                     else f"${plan['price_monthly']}/month")
            ctk.CTkRadioButton(
                body,
                text=f"{plan['icon']}  {plan['name']} — {price}",
                variable=plan_var, value=pk,
                text_color=COLORS["text"], fg_color=COLORS["primary"],
                font=ctk.CTkFont("Helvetica", 12)
            ).pack(anchor="w", pady=4)

        ctk.CTkFrame(body, height=20, fg_color="transparent").pack()

        def submit():
            import shutil, os
            cname   = cname_f.get().strip()
            aname   = aname_f.get().strip()
            aemail  = aemail_f.get().strip()
            apass   = apass_f.get()
            sec_ans = sec_a.get().strip()
            cphone  = cphone_f.get().strip() or None
            cemail  = cemail_f.get().strip() or None
            caddr   = caddr_f.get().strip()  or None
            cert    = cert_path_var.get()

            if not all([cname, aname, aemail, apass, sec_ans]):
                alert_error("All fields are required.")
                return
            if not cert:
                alert_error("Please upload your clinic certificate.\n\n"
                            "This is required to verify your clinic and get approved.")
                return
            if len(apass) < 8:
                alert_error("Password must be at least 8 characters.")
                return

            # Copy cert to a safe local folder
            cert_dest = None
            try:
                certs_dir = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "clinic_certificates"
                )
                os.makedirs(certs_dir, exist_ok=True)
                import time, re
                safe_name = re.sub(r'[^a-zA-Z0-9._-]', '_', cname)[:30]
                ext = os.path.splitext(cert)[1]
                cert_dest = os.path.join(certs_dir,
                                         f"{safe_name}_{int(time.time())}{ext}")
                shutil.copy2(cert, cert_dest)
            except Exception as e:
                cert_dest = cert  # fall back to original path

            ok, result = register_clinic(
                cname, caddr, cphone, cemail,
                aname, aemail, apass,
                sec_q.get(), sec_ans,
                plan_var.get(),
                certificate_path=cert_dest
            )
            if not ok:
                alert_error(result)
                return

            # Notify admin by email
            try:
                from utils.email_service import notify_admin_new_clinic
                notify_admin_new_clinic(
                    clinic_name=cname,
                    clinic_email=cemail or aemail,
                    admin_name=aname,
                    phone=cphone or "N/A",
                    certificate_path=cert_dest
                )
            except Exception as e:
                print(f"[Email] Admin notify failed: {e}")

            win.destroy()
            alert_success(
                f"Registration submitted!\n\n"
                f"'{cname}' is registered and pending approval.\n\n"
                f"📧  Our team has been notified and will review\n"
                f"    your certificate within 1–2 business days.\n\n"
                f"You will receive an email at:\n"
                f"  {aemail}\n\n"
                f"Once approved, you can log in and start using MediQueue."
            )

        ctk.CTkButton(
            body, text="Register & Start Free Trial →",
            height=46,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_dark"],
            text_color="white",
            corner_radius=8,
            command=submit
        ).pack(fill="x")

        ctk.CTkLabel(body,
                     text="By registering you agree to our Terms of Service and Privacy Policy.",
                     font=ctk.CTkFont("Helvetica", 10),
                     text_color=COLORS["text_muted"]).pack(pady=(8, 4))