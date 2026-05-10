import customtkinter as ctk
from datetime import date
from utils.helpers import *
from controllers.doctor_controller import (
    get_doctor_by_user_id, get_doctor_schedule, get_blocked_dates,
    set_doctor_schedule, remove_schedule_day, block_date, unblock_date, DAYS
)
from controllers.appointment_controller import (
    get_doctor_appointments, update_appointment_status
)


class DoctorView(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user      = user
        self.on_logout = on_logout
        self.doctor    = get_doctor_by_user_id(user['id'])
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
        ctk.CTkLabel(info, text="👨‍⚕️",
                     font=ctk.CTkFont("Helvetica", 28)).pack(pady=(10,4))
        ctk.CTkLabel(info, text=f"Dr. {self.user['full_name']}",
                     font=ctk.CTkFont("Helvetica", 13, "bold"),
                     text_color="white", wraplength=180).pack()
        spec = self.doctor.get('specialization_name','') if self.doctor else ''
        ctk.CTkLabel(info, text=spec,
                     font=ctk.CTkFont("Helvetica", 11),
                     text_color="#A8D4E8").pack(pady=(0,10))

        self.nav_btns = {}
        for i, (page, label) in enumerate([
            ("dashboard", "🏠  Dashboard"),
            ("today",     "📅  Today's Patients"),
            ("upcoming",  "🗓️  Upcoming"),
            ("schedule",  "⏰  My Schedule"),
            ("blocked",   "🚫  Block Dates"),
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
        elif page == "today":     self._page_today()
        elif page == "upcoming":  self._page_upcoming()
        elif page == "schedule":  self._page_schedule()
        elif page == "blocked":   self._page_blocked()

    def _doc_id(self):
        return self.doctor['id'] if self.doctor else None

    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        ctk.CTkLabel(frame,
                     text=f"Good day, Dr. {self.user['full_name'].split()[0]}! 👨‍⚕️",
                     font=ctk.CTkFont("Helvetica", 26, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(frame, text=date.today().strftime("%A, %B %d %Y"),
                     font=ctk.CTkFont("Helvetica", 14),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,24))

        if not self.doctor:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card,
                         text="⚠️ Doctor profile not set up yet. Contact your clinic admin.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["warning"]).pack(pady=32)
            return

        today_str = date.today().strftime("%Y-%m-%d")
        all_appts = get_doctor_appointments(self._doc_id()) or []
        today_ap  = [a for a in all_appts if str(a.get('confirmed_date',''))[:10] == today_str]
        upcoming  = [a for a in all_appts if str(a.get('confirmed_date',''))[:10] > today_str
                     and a['status'] == 'confirmed']

        sf = ctk.CTkFrame(frame, fg_color="transparent")
        sf.pack(fill="x", pady=(0,24))
        sf.grid_columnconfigure((0,1,2), weight=1)
        for col, (label, val, icon, color) in enumerate([
            ("Today's Patients", len(today_ap),  "🧑‍⚕️", COLORS["accent"]),
            ("Upcoming",         len(upcoming),  "📅",   COLORS["primary"]),
            ("Total Completed",  len([a for a in all_appts if a['status']=='completed']),
             "✅", COLORS["confirmed"]),
        ]):
            StatCard(sf, label=label, value=val, icon=icon,
                     color=color).grid(row=0, column=col, padx=6, sticky="nsew")

        SectionTitle(frame, "Today's Appointments").pack(anchor="w", pady=(0,12))
        if not today_ap:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No appointments scheduled for today.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=28)
        else:
            for appt in today_ap:
                self._appt_card(frame, appt, show_actions=True)

    def _page_today(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame,
                     f"📅 Today's Patients — {date.today().strftime('%B %d, %Y')}").pack(anchor="w")
        today_str = date.today().strftime("%Y-%m-%d")
        appts = get_doctor_appointments(self._doc_id(), today_str) or []
        if not appts:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No appointments today.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for appt in appts:
                self._appt_card(frame, appt, show_actions=True)

    def _page_upcoming(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "🗓️ Upcoming Appointments").pack(anchor="w")
        today_str = date.today().strftime("%Y-%m-%d")
        all_ap = get_doctor_appointments(self._doc_id()) or []
        upcoming = [a for a in all_ap
                    if str(a.get('confirmed_date',''))[:10] > today_str
                    and a['status'] == 'confirmed']
        if not upcoming:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No upcoming appointments.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for appt in upcoming:
                self._appt_card(frame, appt, show_actions=False)

    def _appt_card(self, parent, appt, show_actions=False):
        card = Card(parent); card.pack(fill="x", pady=6)
        color = STATUS_COLORS.get(appt['status'], COLORS["text_muted"])
        ctk.CTkFrame(card, width=5, fg_color=color,
                     corner_radius=0).place(x=0, y=0, relheight=1)
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=14)
        row.grid_columnconfigure(1, weight=1)

        slot = str(appt.get('confirmed_time_slot',''))[:5]
        time_box = ctk.CTkFrame(row, fg_color=COLORS["primary"],
                                corner_radius=8, width=70, height=52)
        time_box.grid(row=0, column=0, padx=(8,16), sticky="w")
        time_box.pack_propagate(False)
        ctk.CTkLabel(time_box, text=slot,
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(info, text=appt.get('patient_name',''),
                     font=ctk.CTkFont("Helvetica", 15, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w")
        ctk.CTkLabel(info,
                     text=f"⚥ {appt.get('patient_gender','')}  |  "
                          f"📞 {appt.get('patient_phone','')}",
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(2,0))

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.grid(row=0, column=2, sticky="e", padx=8)
        StatusBadge(right, appt['status']).pack()

        if show_actions and appt['status'] == 'confirmed':
            br = ctk.CTkFrame(right, fg_color="transparent")
            br.pack(pady=(8,0))
            ctk.CTkButton(br, text="✅ Done", width=80, height=30,
                          fg_color=COLORS["success"], hover_color="#1E7A50",
                          text_color="white",
                          corner_radius=6,
                          command=lambda a=appt: self._mark(a['id'],'completed')
                          ).pack(side="left", padx=2)
            ctk.CTkButton(br, text="No Show", width=80, height=30,
                          fg_color=COLORS["text_muted"], hover_color="#3A4A5A",
                          text_color="white",
                          corner_radius=6,
                          command=lambda a=appt: self._mark(a['id'],'no_show')
                          ).pack(side="left", padx=2)

    def _mark(self, appt_id, status):
        ok, msg = update_appointment_status(appt_id, status)
        if ok: self._show_page("today")
        else:  alert_error(msg)

    def _page_schedule(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "⏰ My Weekly Schedule").pack(anchor="w")
        ctk.CTkLabel(frame,
                     text="Set the days and hours you are available. 30-minute slots will be auto-generated.",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"], wraplength=700).pack(anchor="w", pady=(4,24))

        schedule = {r['day_of_week']: r for r in (get_doctor_schedule(self._doc_id()) or [])}

        for day_num, day_name in enumerate(DAYS):
            card = Card(frame); card.pack(fill="x", pady=6)
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=14)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text=day_name, width=100,
                         font=ctk.CTkFont("Helvetica", 14, "bold"),
                         text_color=COLORS["text"]).grid(row=0, column=0, sticky="w", padx=(8,20))

            existing  = schedule.get(day_num)
            is_active = existing and existing.get('is_active')
            if is_active:
                st = str(existing['start_time'])[:5]
                et = str(existing['end_time'])[:5]
                status_txt   = f"  ✅  {st} — {et}"
                status_color = COLORS["confirmed"]
            else:
                status_txt   = "  ❌  Not working"
                status_color = COLORS["text_muted"]

            ctk.CTkLabel(row, text=status_txt,
                         font=ctk.CTkFont("Helvetica", 13),
                         text_color=status_color).grid(row=0, column=1, sticky="w")

            ctrl = ctk.CTkFrame(row, fg_color="transparent")
            ctrl.grid(row=0, column=2, sticky="e")

            s_entry = ctk.CTkEntry(ctrl, placeholder_text="09:00", width=70, height=32,
                                   fg_color=COLORS["surface"], border_color=COLORS["border"],
                                   font=ctk.CTkFont("Helvetica", 12))
            s_entry.pack(side="left", padx=4)
            if is_active: s_entry.insert(0, str(existing['start_time'])[:5])

            ctk.CTkLabel(ctrl, text="to",
                         font=ctk.CTkFont("Helvetica", 12),
                         text_color=COLORS["text_muted"]).pack(side="left")

            e_entry = ctk.CTkEntry(ctrl, placeholder_text="17:00", width=70, height=32,
                                   fg_color=COLORS["surface"], border_color=COLORS["border"],
                                   font=ctk.CTkFont("Helvetica", 12))
            e_entry.pack(side="left", padx=4)
            if is_active: e_entry.insert(0, str(existing['end_time'])[:5])

            PrimaryBtn(ctrl, text="Set", width=60, height=32,
                       font=ctk.CTkFont("Helvetica", 12),
                       command=lambda d=day_num, s=s_entry, e=e_entry:
                           self._save_day(d, s.get(), e.get())
                       ).pack(side="left", padx=4)

            if is_active:
                DangerBtn(ctrl, text="Remove", width=70, height=32,
                          font=ctk.CTkFont("Helvetica", 12),
                          command=lambda d=day_num: self._remove_day(d)
                          ).pack(side="left", padx=2)

    def _save_day(self, day, start, end):
        if not start or not end:
            alert_error("Enter both start and end times (HH:MM)."); return
        ok, msg = set_doctor_schedule(self._doc_id(), day, start, end)
        if ok: self._show_page("schedule")
        else:  alert_error(msg)

    def _remove_day(self, day):
        if alert_confirm(f"Remove {DAYS[day]} from your schedule?"):
            remove_schedule_day(self._doc_id(), day)
            self._show_page("schedule")

    def _page_blocked(self):
        frame = ctk.CTkScrollableFrame(self.content, fg_color=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=28, pady=24)
        SectionTitle(frame, "🚫 Block Dates").pack(anchor="w")
        ctk.CTkLabel(frame, text="Mark dates you are unavailable (leave, holidays, etc).",
                     font=ctk.CTkFont("Helvetica", 13),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4,20))

        add_card = Card(frame); add_card.pack(fill="x", pady=(0,16))
        add_inner = ctk.CTkFrame(add_card, fg_color="transparent")
        add_inner.pack(padx=24, pady=20, fill="x")
        ctk.CTkLabel(add_inner, text="Add Blocked Date",
                     font=ctk.CTkFont("Helvetica", 14, "bold"),
                     text_color=COLORS["text"]).pack(anchor="w", pady=(0,12))

        fields_row = ctk.CTkFrame(add_inner, fg_color="transparent")
        fields_row.pack(anchor="w")
        date_field = ctk.CTkEntry(fields_row, placeholder_text="YYYY-MM-DD",
                                   width=160, height=38,
                                   fg_color=COLORS["surface"],
                                   border_color=COLORS["border"],
                                   font=ctk.CTkFont("Helvetica", 13))
        date_field.pack(side="left", padx=(0,10))
        reason_field = ctk.CTkEntry(fields_row, placeholder_text="Reason (optional)",
                                     width=300, height=38,
                                     fg_color=COLORS["surface"],
                                     border_color=COLORS["border"],
                                     font=ctk.CTkFont("Helvetica", 13))
        reason_field.pack(side="left", padx=(0,10))

        def do_block():
            d = date_field.get().strip()
            r = reason_field.get().strip()
            if not d: alert_error("Enter a date."); return
            ok, msg = block_date(self._doc_id(), d, r or None)
            if ok: self._show_page("blocked")
            else:  alert_error(msg)

        DangerBtn(fields_row, text="Block Date", width=110, height=38,
                  command=do_block).pack(side="left")

        SectionTitle(frame, "Currently Blocked Dates").pack(anchor="w", pady=(16,12))
        blocked = get_blocked_dates(self._doc_id()) or []
        if not blocked:
            card = Card(frame); card.pack(fill="x")
            ctk.CTkLabel(card, text="No blocked dates.",
                         font=ctk.CTkFont("Helvetica", 14),
                         text_color=COLORS["text_muted"]).pack(pady=28)
        else:
            for b in blocked:
                card = Card(frame); card.pack(fill="x", pady=4)
                row = ctk.CTkFrame(card, fg_color="transparent")
                row.pack(fill="x", padx=20, pady=12)
                row.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(row, text=str(b['blocked_date']),
                             font=ctk.CTkFont("Helvetica", 14, "bold"),
                             text_color=COLORS["danger"]).grid(row=0, column=0, padx=(8,24), sticky="w")
                ctk.CTkLabel(row, text=b.get('reason') or "No reason given",
                             font=ctk.CTkFont("Helvetica", 13),
                             text_color=COLORS["text_muted"]).grid(row=0, column=1, sticky="w")
                GhostBtn(row, text="Unblock", width=90, height=32,
                         command=lambda d=str(b['blocked_date']): self._unblock(d)
                         ).grid(row=0, column=2, padx=8)

    def _unblock(self, d):
        if alert_confirm(f"Unblock {d}?"):
            ok, msg = unblock_date(self._doc_id(), d)
            if ok: self._show_page("blocked")
            else:  alert_error(msg)