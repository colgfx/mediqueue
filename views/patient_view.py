import customtkinter as ctk
from utils.helpers import *
from controllers.appointment_controller import (
    submit_appointment_request, get_patient_appointments
)
from controllers.admin_controller import get_all_clinics


class PatientView(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout, pre_clinic_id=None):
     super().__init__(parent, fg_color=COLORS["bg"])
     self.user          = user
     self.on_logout     = on_logout
     self.pre_clinic_id = pre_clinic_id
     self.clinic_map    = {}
     self._build()
     if pre_clinic_id:
        self._show_page("book")
     else:
        self._show_page("dashboard")

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, fg_color=COLORS["sidebar"],
                          corner_radius=0, width=220)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(10, weight=1)

        logo = ctk.CTkFrame(sb, fg_color=COLORS["primary_dark"], height=72)
        logo.grid(row=0, column=0, sticky="ew")
        logo.grid_propagate(False)
        ctk.CTkLabel(logo, text="🏥 MediQueue",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(sb, fg_color=COLORS["primary_light"], corner_radius=10)
        info.grid(row=1, column=0, padx=12, pady=(0, 16), sticky="ew")
        ctk.CTkLabel(info, text="👤",
                     font=ctk.CTkFont("Helvetica", 28)).pack(pady=(10, 4))
        ctk.CTkLabel(info, text=self.user['full_name'],
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color="white", wraplength=180).pack()
        ctk.CTkLabel(info, text="Patient",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8").pack(pady=(0, 10))

        self.nav_btns = {}
        for i, (page, label) in enumerate([
            ("dashboard",       "🏠  Dashboard"),
            ("book",            "📅  Book Appointment"),
            ("my_appointments", "📋  My Appointments"),
        ], start=2):
            btn = SidebarBtn(sb, text=label, width=196,
                             command=lambda p=page: self._show_page(p))
            btn.grid(row=i, column=0, padx=12, pady=2, sticky="ew")
            self.nav_btns[page] = btn

        SidebarBtn(sb, text="🚪  Sign Out", width=196,
                   command=self.on_logout).grid(
            row=20, column=0, padx=12, pady=(0, 20), sticky="ew")

    def _show_page(self, page):
        for k, btn in self.nav_btns.items():
            btn.configure(fg_color=COLORS["primary_light"] if k == page else "transparent")
        for w in self.content.winfo_children():
            w.destroy()
        if   page == "dashboard":       self._page_dashboard()
        elif page == "book":            self._page_book()
        elif page == "my_appointments": self._page_appointments()

    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        ctk.CTkLabel(frame, text=f"Welcome, {self.user['full_name'].split()[0]}! 👋",
                     font=ctk.CTkFont("Helvetica", 26, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(frame, text="Here's your appointment summary",
                     font=ctk.CTkFont("Helvetica", 14),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 24))

        appts  = get_patient_appointments(self.user['id']) or []
        counts = {"pending": 0, "confirmed": 0, "completed": 0, "cancelled": 0}
        for a in appts:
            if a['status'] in counts: counts[a['status']] += 1

        sf = ctk.CTkFrame(frame, fg_color="transparent")
        sf.pack(fill="x", pady=(0, 24))
        sf.grid_columnconfigure((0,1,2,3), weight=1)
        for col, (label, val, icon, color) in enumerate([
            ("Total",     len(appts),           "📊", COLORS["primary"]),
            ("Pending",   counts["pending"],    "⏳", COLORS["pending"]),
            ("Confirmed", counts["confirmed"],  "✅", COLORS["confirmed"]),
            ("Completed", counts["completed"],  "🏁", COLORS["text_muted"]),
        ]):
            StatCard(sf, label=label, value=val, icon=icon,
                     color=color).grid(row=0, column=col, padx=6, sticky="nsew")

        SectionTitle(frame, "Recent Appointments").pack(anchor="w", pady=(0, 12))
        if not appts:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No appointments yet. Book your first one!",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=32)
        else:
            for appt in appts[:5]:
                self._appt_card(frame, appt)
        AccentBtn(frame, text="+ Book New Appointment",
                  command=lambda: self._show_page("book")).pack(anchor="w", pady=(16, 0))

    def _page_book(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)

        SectionTitle(frame, "📅 Book an Appointment").pack(anchor="w")
        ctk.CTkLabel(frame,
                     text="Describe your condition and a receptionist will assign you to the right doctor.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"], wraplength=700).pack(anchor="w", pady=(6, 24))

        card  = Card(frame); card.pack(fill="x")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=32, pady=28, fill="x")

        ctk.CTkLabel(inner, text="Select Clinic",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        clinics    = get_all_clinics(approved_only=True) or []
        names      = [c['name'] for c in clinics] if clinics else ["No approved clinics yet"]
        self.clinic_map = {c['name']: c['id'] for c in clinics}
        self.book_clinic = ctk.CTkOptionMenu(
            inner, values=names, width=500, height=40,
            fg_color=COLORS["surface"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            text_color=COLORS["text"], font=ctk.CTkFont("Helvetica", 13))
        self.book_clinic.pack(anchor="w", pady=(0, 16))
        # Auto-select clinic if patient came from a clinic card
        if self.pre_clinic_id:
            for name, cid in self.clinic_map.items():
                if cid == self.pre_clinic_id:
                    self.book_clinic.set(name)
                    break

        self.book_date = FormField(inner, "Preferred Date", "YYYY-MM-DD", width=500)
        self.book_date.pack(anchor="w", pady=(0, 16))

        ctk.CTkLabel(inner, text="Preferred Time of Day",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.book_time = ctk.CTkOptionMenu(
            inner, values=["Morning","Afternoon","Evening"],
            width=500, height=40,
            fg_color=COLORS["surface"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_dark"],
            text_color=COLORS["text"], font=ctk.CTkFont("Helvetica", 13))
        self.book_time.pack(anchor="w", pady=(0, 16))

        ctk.CTkLabel(inner, text="Describe Your Condition / Symptoms",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0, 4))
        self.book_condition = ctk.CTkTextbox(
            inner, width=500, height=120,
            fg_color=COLORS["surface"], border_color=COLORS["border"],
            border_width=1, text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13), corner_radius=8)
        self.book_condition.pack(anchor="w", pady=(0, 24))
        PrimaryBtn(inner, text="Submit Appointment Request →", width=240,
                   command=self._handle_book).pack(anchor="w")

    def _handle_book(self):
        clinic_name = self.book_clinic.get()
        date_val    = self.book_date.get().strip()
        time_pref   = self.book_time.get()
        condition   = self.book_condition.get("1.0", "end").strip()
        if not all([clinic_name, date_val, condition]):
            alert_error("Please fill in all fields."); return
        if clinic_name not in self.clinic_map:
            alert_error("Select a valid clinic."); return
        ok, result = submit_appointment_request(
            self.user['id'], self.clinic_map[clinic_name],
            condition, date_val, time_pref)
        if ok:
            alert_success("Appointment request submitted!\n\nA receptionist will review it and confirm your slot shortly.")
            self._show_page("my_appointments")
        else:
            alert_error(f"Failed to submit: {result}")

    def _page_appointments(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "📋 My Appointments").pack(anchor="w")
        ctk.CTkLabel(frame, text="Track all your requests and statuses.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 24))
        appts = get_patient_appointments(self.user['id']) or []
        if not appts:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No appointments found.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for appt in appts:
                self._appt_card(frame, appt)

    def _appt_card(self, parent, appt):
        card = Card(parent); card.pack(fill="x", pady=6)
        color = STATUS_COLORS.get(appt['status'], COLORS["text_muted"])
        ctk.CTkFrame(card, width=5, fg_color=color,
                     corner_radius=0).place(x=0, y=0, relheight=1)
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=16)
        row.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(row, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w", padx=(8, 0))
        ctk.CTkLabel(left, text=appt.get('clinic_name','N/A'),
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        cond = appt['condition_description'][:80] + ("..." if len(appt['condition_description']) > 80 else "")
        ctk.CTkLabel(left, text=f"Condition: {cond}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"], wraplength=500).pack(anchor="w", pady=(2,4))

        if appt['status'] == 'confirmed' and appt.get('doctor_name'):
            ctk.CTkLabel(left, text=f"👨‍⚕️ Dr. {appt['doctor_name']}  •  {appt.get('specialization','')}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["primary"]).pack(anchor="w")
            slot = str(appt['confirmed_time_slot'])[:5] if appt.get('confirmed_time_slot') else ''
            ctk.CTkLabel(left, text=f"📅 {appt.get('confirmed_date','')}  🕐 {slot}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["success"]).pack(anchor="w")
        elif appt['status'] == 'cancelled' and appt.get('rejection_note'):
            ctk.CTkLabel(left, text=f"❌ Reason: {appt['rejection_note']}",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["danger"]).pack(anchor="w")
        else:
            ctk.CTkLabel(left, text=f"Preferred: {appt['preferred_date']} ({appt['preferred_time_of_day']})",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w")

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e")
        StatusBadge(right, appt['status']).pack()
        ctk.CTkLabel(right, text=str(appt['requested_at'])[:10],
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color=COLORS["text_muted"]).pack(pady=(4,0))