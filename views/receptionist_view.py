import customtkinter as ctk
from utils.helpers import *
from controllers.appointment_controller import (
    get_pending_appointments, get_clinic_appointments,
    approve_appointment, reject_appointment, get_available_slots
)
from controllers.doctor_controller import (
    get_doctors_by_specialization, get_all_specializations
)


class ReceptionistView(ctk.CTkFrame):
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
                          corner_radius=0, width=220)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        sb.grid_rowconfigure(10, weight=1)

        logo = ctk.CTkFrame(sb, fg_color=COLORS["primary_dark"], height=72)
        logo.grid(row=0, column=0, sticky="ew"); logo.grid_propagate(False)
        ctk.CTkLabel(logo, text="🏥 MediQueue",
                     font=ctk.CTkFont("Helvetica", 18, "bold"),
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(sb, fg_color=COLORS["primary_light"], corner_radius=10)
        info.grid(row=1, column=0, padx=12, pady=8, sticky="ew")
        ctk.CTkLabel(info, text="🗂️",
                     font=ctk.CTkFont("Helvetica", 28)).pack(pady=(10,4))
        ctk.CTkLabel(info, text=self.user['full_name'],
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color="white", wraplength=180).pack()
        ctk.CTkLabel(info, text=f"Receptionist\n{self.user.get('clinic_name','')}",
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8").pack(pady=(0,10))

        self.nav_btns = {}
        for i, (page, label) in enumerate([
            ("dashboard", "🏠  Dashboard"),
            ("pending",   "⏳  Pending Requests"),
            ("all",       "📋  All Appointments"),
        ], start=2):
            btn = SidebarBtn(sb, text=label, width=196,
                             command=lambda p=page: self._show_page(p))
            btn.grid(row=i, column=0, padx=12, pady=2, sticky="ew")
            self.nav_btns[page] = btn

        SidebarBtn(sb, text="🚪  Sign Out", width=196,
                   command=self.on_logout).grid(
            row=20, column=0, padx=12, pady=(0,20), sticky="ew")

    def _show_page(self, page):
        for k, btn in self.nav_btns.items():
            btn.configure(fg_color=COLORS["primary_light"] if k == page else "transparent")
        for w in self.content.winfo_children():
            w.destroy()
        if   page == "dashboard": self._page_dashboard()
        elif page == "pending":   self._page_pending()
        elif page == "all":       self._page_all()

    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        ctk.CTkLabel(frame, text="Receptionist Dashboard",
                     font=ctk.CTkFont("Helvetica", 26, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(frame, text=self.user.get('clinic_name',''),
                     font=ctk.CTkFont("Helvetica", 14),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,24))

        all_appts = get_clinic_appointments(self.clinic_id) or []
        pending   = [a for a in all_appts if a['status'] == 'pending']
        confirmed = [a for a in all_appts if a['status'] == 'confirmed']
        completed = [a for a in all_appts if a['status'] == 'completed']

        sf = ctk.CTkFrame(frame, fg_color="transparent")
        sf.pack(fill="x", pady=(0,24))
        sf.grid_columnconfigure((0,1,2,3), weight=1)
        for col, (label, val, icon, color) in enumerate([
            ("Total",     len(all_appts),  "📊", COLORS["primary"]),
            ("Pending",   len(pending),    "⏳", COLORS["pending"]),
            ("Confirmed", len(confirmed),  "✅", COLORS["confirmed"]),
            ("Completed", len(completed),  "🏁", COLORS["text_muted"]),
        ]):
            StatCard(sf, label=label, value=val, icon=icon,
                     color=color).grid(row=0, column=col, padx=6, sticky="nsew")

        SectionTitle(frame, f"⏳ Pending Requests ({len(pending)})").pack(anchor="w", pady=(0,12))
        if not pending:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No pending requests — all caught up! ✅",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=28)
        else:
            for appt in pending[:5]:
                self._pending_card(frame, appt)

    def _page_pending(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "⏳ Pending Appointment Requests").pack(anchor="w")
        ctk.CTkLabel(frame, text="Review each request, assign a doctor, and confirm or reject.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,20))
        pending = get_pending_appointments(self.clinic_id) or []
        if not pending:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No pending requests.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for appt in pending:
                self._pending_card(frame, appt)

    def _pending_card(self, parent, appt):
        card = Card(parent); card.pack(fill="x", pady=8)
        ctk.CTkFrame(card, width=5, fg_color=COLORS["pending"],
                     corner_radius=0).place(x=0, y=0, relheight=1)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)
        inner.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        info_left = ctk.CTkFrame(top, fg_color="transparent")
        info_left.grid(row=0, column=0, sticky="w", padx=(8,0))
        ctk.CTkLabel(info_left, text=appt.get('patient_name','Unknown'),
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(info_left,
                     text=f"📞 {appt.get('patient_phone','')}  |  "
                          f"⚥ {appt.get('patient_gender','')}  |  "
                          f"🎂 {str(appt.get('patient_dob',''))[:10]}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2,4))
        ctk.CTkLabel(info_left,
                     text=f"📅 Preferred: {appt['preferred_date']} ({appt['preferred_time_of_day']})",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["primary"]).pack(anchor="w")
        StatusBadge(top, "pending").grid(row=0, column=1, padx=8)

        cond_f = ctk.CTkFrame(inner, fg_color=COLORS["bg"], corner_radius=8)
        cond_f.grid(row=1, column=0, sticky="ew", pady=(12,0), padx=8)
        ctk.CTkLabel(cond_f, text="Described Condition:",
                     font=ctk.CTkFont("Helvetica", 11, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=12, pady=(8,2))
        ctk.CTkLabel(cond_f, text=appt['condition_description'],
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text"],
                     wraplength=680, justify="left").pack(anchor="w", padx=12, pady=(0,8))

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="w", pady=(14,0), padx=8)
        PrimaryBtn(btn_row, text="✅ Approve & Assign",
                   command=lambda a=appt: self._open_approve_dialog(a)).pack(side="left", padx=(0,10))
        DangerBtn(btn_row, text="❌ Reject",
                  command=lambda a=appt: self._open_reject_dialog(a)).pack(side="left")

    def _open_approve_dialog(self, appt):
        dlg = Dialog(self, "Approve Appointment", width=540, height=540, scrollable=True)
        ctk.CTkLabel(dlg.body, text=f"Patient: {appt.get('patient_name')}",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(dlg.body,
                     text=f"Condition: {appt['condition_description'][:100]}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"], wraplength=490).pack(anchor="w", pady=(4,16))

        specs     = get_all_specializations() or []
        spec_names= [s['name'] for s in specs]
        spec_map  = {s['name']: s['id'] for s in specs}

        ctk.CTkLabel(dlg.body, text="Matching Specialization",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        spec_var = ctk.CTkOptionMenu(dlg.body, values=spec_names,
                                      width=490, height=38,
                                      fg_color=COLORS["surface"],
                                      button_color=COLORS["primary"],
                                      text_color=COLORS["text"],
                                      font=ctk.CTkFont("Helvetica", 13))
        spec_var.pack(anchor="w", pady=(0,12))

        ctk.CTkLabel(dlg.body, text="Assign Doctor",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        self._dlg_doctors = []
        doctor_var = ctk.CTkOptionMenu(dlg.body,
                                        values=["Select specialization first"],
                                        width=490, height=38,
                                        fg_color=COLORS["surface"],
                                        button_color=COLORS["primary"],
                                        text_color=COLORS["text"],
                                        font=ctk.CTkFont("Helvetica", 13))
        doctor_var.pack(anchor="w", pady=(0,8))

        date_field = FormField(dlg.body, "Confirmed Date", "YYYY-MM-DD", width=490)
        date_field.pack(anchor="w", pady=(0,8))

        ctk.CTkLabel(dlg.body, text="Available Time Slot",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        slot_var = ctk.CTkOptionMenu(dlg.body,
                                      values=["Pick doctor & date first"],
                                      width=490, height=38,
                                      fg_color=COLORS["surface"],
                                      button_color=COLORS["primary"],
                                      text_color=COLORS["text"],
                                      font=ctk.CTkFont("Helvetica", 13))
        slot_var.pack(anchor="w", pady=(0,4))

        def load_doctors():
            spec_id = spec_map.get(spec_var.get())
            if not spec_id: return
            docs = get_doctors_by_specialization(self.clinic_id, spec_id) or []
            self._dlg_doctors = docs
            names = [f"Dr. {d['full_name']}" for d in docs]
            if names:
                doctor_var.configure(values=names); doctor_var.set(names[0])
            else:
                doctor_var.configure(values=["No doctors available"])
                doctor_var.set("No doctors available")

        def load_slots():
            doc_name = doctor_var.get()
            date_val = date_field.get().strip()
            if not date_val or not self._dlg_doctors: return
            doc = next((d for d in self._dlg_doctors
                        if f"Dr. {d['full_name']}" == doc_name), None)
            if not doc: return
            slots = get_available_slots(doc['doctor_id'], date_val)
            if slots:
                slot_var.configure(values=slots); slot_var.set(slots[0])
            else:
                slot_var.configure(values=["No slots available"])
                slot_var.set("No slots available")

        GhostBtn(dlg.body, text="🔍 Load Doctors by Specialization",
                 command=load_doctors, width=250).pack(anchor="w", pady=(0,4))
        GhostBtn(dlg.body, text="📅 Load Available Slots",
                 command=load_slots, width=200).pack(anchor="w", pady=(0,16))

        def confirm():
            doc_name = doctor_var.get()
            date_val = date_field.get().strip()
            slot     = slot_var.get()
            doc = next((d for d in self._dlg_doctors
                        if f"Dr. {d['full_name']}" == doc_name), None)
            if not doc:
                alert_error("Select a valid doctor."); return
            if not date_val:
                alert_error("Enter a confirmed date."); return
            if "No " in slot or "Pick " in slot:
                alert_error("Select a valid time slot."); return
            ok, msg = approve_appointment(
                appt['id'], self.user['id'], doc['doctor_id'], date_val, slot)
            dlg.destroy()
            if ok:
                alert_success(msg); self._show_page("pending")
            else:
                alert_error(msg)

        PrimaryBtn(dlg.body, text="Confirm Appointment ✅",
                   command=confirm).pack(fill="x")

    def _open_reject_dialog(self, appt):
        dlg = Dialog(self, "Reject Appointment", width=460, height=300, scrollable=True)
        ctk.CTkLabel(dlg.body,
                     text=f"Rejecting request from {appt.get('patient_name')}",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0,12))
        ctk.CTkLabel(dlg.body, text="Reason for rejection",
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(0,4))
        reason_box = ctk.CTkTextbox(dlg.body, width=410, height=100,
                                     fg_color=COLORS["surface"],
                                     border_color=COLORS["border"],
                                     border_width=1,
                                     font=ctk.CTkFont("Helvetica", 13),
                                     corner_radius=8)
        reason_box.pack(pady=(0,16))

        def do_reject():
            reason = reason_box.get("1.0","end").strip()
            if not reason:
                alert_error("Please provide a reason."); return
            ok, msg = reject_appointment(appt['id'], self.user['id'], reason)
            dlg.destroy()
            if ok:
                alert_success("Appointment rejected."); self._show_page("pending")
            else:
                alert_error(msg)

        DangerBtn(dlg.body, text="Confirm Rejection", command=do_reject).pack(fill="x")

    def _page_all(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "📋 All Clinic Appointments").pack(anchor="w")

        filter_row = ctk.CTkFrame(frame, fg_color="transparent")
        filter_row.pack(anchor="w", pady=(8,16))
        self.filter_status = ctk.StringVar(value="all")
        for val, label in [("all","All"),("pending","Pending"),
                            ("confirmed","Confirmed"),
                            ("completed","Completed"),("cancelled","Cancelled")]:
            ctk.CTkRadioButton(
                filter_row, text=label, variable=self.filter_status, value=val,
                text_color=COLORS["text"], fg_color=COLORS["primary"],
                font=ctk.CTkFont("Helvetica", 12),
                command=lambda: self._render_all_list()
            ).pack(side="left", padx=8)

        self.all_list = ctk.CTkFrame(frame, fg_color="transparent")
        self.all_list.pack(fill="x")
        self._render_all_list()

    def _render_all_list(self):
        for w in self.all_list.winfo_children():
            w.destroy()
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
                         text_color=COLORS["text"]).grid(row=0, column=0, sticky="w", padx=(8,24))
            mid = ctk.CTkFrame(row, fg_color="transparent")
            mid.grid(row=0, column=1, sticky="w")
            dr = f"Dr. {appt['doctor_name']}" if appt.get('doctor_name') else "Unassigned"
            ctk.CTkLabel(mid, text=dr,
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["primary"]).pack(anchor="w")
            date_str = str(appt.get('confirmed_date') or appt.get('preferred_date',''))[:10]
            ctk.CTkLabel(mid, text=date_str,
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(anchor="w")
            StatusBadge(row, appt['status']).grid(row=0, column=2, padx=8)