#!/usr/bin/env python3
# ============================================================
#  MediQueue - Entry Point
# ============================================================

import customtkinter as ctk
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_NAME, APP_THEME, WINDOW_WIDTH, WINDOW_HEIGHT
from database.connection import test_connection
from controllers.auth_controller import ensure_super_admin
from utils.helpers import COLORS, alert_error

from views.landing_view       import LandingView
from views.clinic_portal_view import ClinicPortalView
from views.patient_view       import PatientView
from views.receptionist_view  import ReceptionistView
from views.doctor_view        import DoctorView
from views.admin_view         import ClinicAdminView, SuperAdminView


class MediQueueApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} — Clinic Appointment Management")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(1000, 650)
        self.configure(fg_color=COLORS["bg"])

        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - WINDOW_WIDTH)  // 2
        y  = (sh - WINDOW_HEIGHT) // 2
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme(APP_THEME)
        self.current_view = None
        self._startup()

    def _startup(self):
        ok, err = test_connection()
        if not ok:
            alert_error(
                f"Cannot connect to the database.\n\n{err}\n\n"
                f"Make sure XAMPP MySQL is running and port in config.py is correct."
            )
            self.destroy()
            return
        try:
            ensure_super_admin()
        except Exception as e:
            print(f"[Warning] {e}")
        self._show_landing()

    def _clear(self):
        if self.current_view:
            self.current_view.destroy()
            self.current_view = None

    # ── Landing Page ──────────────────────────────────────────

    def _show_landing(self):
        self._clear()
        view = LandingView(
            self,
            on_enter_app=self._on_enter_app,
            on_view_clinic=self._show_clinic_portal
        )
        view.pack(fill="both", expand=True)
        self.current_view = view

    # ── Clinic Portal (public clinic page + staff login) ──────

    def _show_clinic_portal(self, clinic: dict):
        self._clear()
        view = ClinicPortalView(
            self,
            clinic=clinic,
            on_staff_login=self._on_enter_app,
            on_back=self._show_landing
        )
        view.pack(fill="both", expand=True)
        self.current_view = view

    # ── After login or register ────────────────────────────────

    def _on_enter_app(self, user, book_clinic_id=None):
        """
        Route after login/register.
        - user=None means patient clicked Book without being logged in → show patient login
        - book_clinic_id is set when a patient came from a clinic card or portal
        """
        if user is None:
            # Not logged in yet — show patient registration/login
            self._show_patient_login_prompt(book_clinic_id)
            return

        self._clear()
        role = user.get('role')

        if role == 'patient':
            view = PatientView(self, user,
                               on_logout=self._show_landing,
                               pre_clinic_id=book_clinic_id)
            view.pack(fill="both", expand=True)
            self.current_view = view
            return

        builders = {
            'super_admin':  lambda: SuperAdminView(self,  user, self._show_landing),
            'clinic_admin': lambda: ClinicAdminView(self, user, self._show_landing),
            'receptionist': lambda: ReceptionistView(self,user, self._show_landing),
            'doctor':       lambda: DoctorView(self,      user, self._show_landing),
        }
        builder = builders.get(role)
        if not builder:
            alert_error(f"Unknown role: {role}")
            self._show_landing()
            return

        view = builder()
        view.pack(fill="both", expand=True)
        self.current_view = view
        print(f"[MediQueue] → {user['full_name']} ({role})")

    def _show_patient_login_prompt(self, book_clinic_id=None):
        """Shown when unauthenticated user clicks Book — opens patient login directly."""
        from views.landing_view import LandingView
        # Find the landing view and open patient login on it
        if self.current_view and isinstance(self.current_view, LandingView):
            self.current_view._open_login_for_booking(book_clinic_id)
        else:
            self._show_landing()


if __name__ == "__main__":
    app = MediQueueApp()
    app.mainloop()