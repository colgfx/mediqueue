# ============================================================
#  MediQueue - UI Helpers & Reusable Components
# ============================================================

import customtkinter as ctk
from tkinter import messagebox

# ── Brand Colors ──────────────────────────────────────────────
COLORS = {
    "primary":       "#0B4F6C",
    "primary_dark":  "#083A50",
    "primary_light": "#1A7A9E",
    "accent":        "#E05C2A",
    "accent_light":  "#F07A4A",
    "success":       "#2D9E6B",
    "warning":       "#E8A020",
    "danger":        "#D94040",
    "bg":            "#F0F4F8",
    "surface":       "#FFFFFF",
    "surface2":      "#E8EDF2",
    "sidebar":       "#0B4F6C",
    "text":          "#1A2330",
    "text_muted":    "#5A6A7A",
    "text_light":    "#FFFFFF",
    "border":        "#CED6DE",
    "pending":       "#E8A020",
    "confirmed":     "#2D9E6B",
    "completed":     "#5A6A7A",
    "cancelled":     "#D94040",
    "no_show":       "#9B59B6",
}

STATUS_COLORS = {
    "pending":   COLORS["pending"],
    "confirmed": COLORS["confirmed"],
    "completed": COLORS["completed"],
    "cancelled": COLORS["cancelled"],
    "no_show":   COLORS["no_show"],
}


class Card(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color", COLORS["surface"])
        kwargs.setdefault("corner_radius", 12)
        super().__init__(parent, **kwargs)


class SectionTitle(ctk.CTkLabel):
    def __init__(self, parent, text, **kwargs):
        kwargs.setdefault("font", ctk.CTkFont("Helvetica", 18, "bold"))
        kwargs.setdefault("text_color", COLORS["primary"])
        super().__init__(parent, text=text, **kwargs)


class PrimaryBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",    COLORS["primary"])
        kwargs.setdefault("hover_color", COLORS["primary_dark"])
        kwargs.setdefault("text_color",  COLORS["text_light"])
        kwargs.setdefault("font",        ctk.CTkFont("Helvetica", 13, "bold"))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 42)
        super().__init__(parent, **kwargs)


class AccentBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",    COLORS["accent"])
        kwargs.setdefault("hover_color", COLORS["accent_light"])
        kwargs.setdefault("text_color",  COLORS["text_light"])
        kwargs.setdefault("font",        ctk.CTkFont("Helvetica", 13, "bold"))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 42)
        super().__init__(parent, **kwargs)

class LoginBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
         kwargs.setdefault("fg_color",    COLORS["primary"])
         kwargs.setdefault("hover_color", COLORS["primary_dark"])
         kwargs.setdefault("text_color",  COLORS["text_light"])
         kwargs.setdefault("font",        ctk.CTkFont("Helvetica", 13, "bold"))
         kwargs.setdefault("corner_radius", 8)
         kwargs.setdefault("height", 42)
         super().__init__(parent, **kwargs)


class DangerBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",    COLORS["danger"])
        kwargs.setdefault("hover_color", "#B03030")
        kwargs.setdefault("text_color",  COLORS["text_light"])
        kwargs.setdefault("font",        ctk.CTkFont("Helvetica", 13, "bold"))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 42)
        super().__init__(parent, **kwargs)


class SuccessBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",    COLORS["success"])
        kwargs.setdefault("hover_color", "#1E7A50")
        kwargs.setdefault("text_color",  COLORS["text_light"])
        kwargs.setdefault("font",        ctk.CTkFont("Helvetica", 13, "bold"))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 42)
        super().__init__(parent, **kwargs)


class GhostBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",     "transparent")
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", COLORS["border"])
        kwargs.setdefault("text_color",   COLORS["text"])
        kwargs.setdefault("hover_color",  COLORS["surface2"])
        kwargs.setdefault("font",         ctk.CTkFont("Helvetica", 13))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 42)
        super().__init__(parent, **kwargs)


class FormField(ctk.CTkFrame):
    def __init__(self, parent, label, placeholder="",
                 show="", width=300, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        ctk.CTkLabel(self, text=label,
                     font=ctk.CTkFont("Helvetica", 12, "bold"),
                     text_color=COLORS["text_muted"],
                     anchor="w").pack(anchor="w", pady=(0, 4))
        self.entry = ctk.CTkEntry(
            self, placeholder_text=placeholder, show=show,
            width=width, height=42,
            fg_color=COLORS["surface"],
            border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Helvetica", 13),
            corner_radius=8
        )
        self.entry.pack(fill="x")

    def get(self):    return self.entry.get()
    def set(self, v): self.entry.delete(0, "end"); self.entry.insert(0, v)
    def clear(self):  self.entry.delete(0, "end")


class StatusBadge(ctk.CTkLabel):
    def __init__(self, parent, status, **kwargs):
        color   = STATUS_COLORS.get(status, COLORS["text_muted"])
        display = status.upper().replace("_", " ")
        kwargs.setdefault("font", ctk.CTkFont("Helvetica", 11, "bold"))
        super().__init__(parent, text=display,
                         text_color="white", fg_color=color,
                         corner_radius=6, padx=10, pady=3, **kwargs)


class StatCard(ctk.CTkFrame):
    def __init__(self, parent, label, value, icon="📊",
                 color=None, subtitle=None, **kwargs):
        kwargs.setdefault("fg_color", COLORS["surface"])
        kwargs.setdefault("corner_radius", 12)
        super().__init__(parent, **kwargs)
        accent = color or COLORS["primary"]
        ctk.CTkFrame(self, height=4, fg_color=accent,
                     corner_radius=2).pack(fill="x")
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=16)
        ctk.CTkLabel(inner, text=icon,
                     font=ctk.CTkFont("Helvetica", 26)).pack(anchor="w")
        ctk.CTkLabel(inner, text=str(value),
                     font=ctk.CTkFont("Helvetica", 28, "bold"),
                     text_color=accent).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(inner, text=label,
                     font=ctk.CTkFont("Helvetica", 12),
                     text_color=COLORS["text_muted"]).pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(inner, text=subtitle,
                         font=ctk.CTkFont("Helvetica", 10),
                         text_color=COLORS["text_muted"]).pack(anchor="w")


class SidebarBtn(ctk.CTkButton):
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("fg_color",     "transparent")
        kwargs.setdefault("hover_color",  COLORS["primary_light"])
        kwargs.setdefault("text_color",   COLORS["text_light"])
        kwargs.setdefault("anchor",       "w")
        kwargs.setdefault("font",         ctk.CTkFont("Helvetica", 14))
        kwargs.setdefault("corner_radius", 8)
        kwargs.setdefault("height", 44)
        super().__init__(parent, **kwargs)


class Dialog(ctk.CTkToplevel):
    """
    Professional modal dialog.
    body is a plain frame — no scroll cutting off buttons.
    Use Dialog(..., scrollable=True) only when you have long forms.
    """
    def __init__(self, parent, title, width=500, height=440, scrollable=True):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.grab_set()
        self.focus_set()

        # Center on parent
        self.update_idletasks()
        try:
            px = parent.winfo_rootx() + (parent.winfo_width()  - width)  // 2
            py = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
            px = max(px, 0)
            py = max(py, 0)
        except Exception:
            px, py = 100, 100
        self.geometry(f"{width}x{height}+{px}+{py}")

        # Header bar
        header = ctk.CTkFrame(self, fg_color=COLORS["primary"],
                              corner_radius=0, height=58)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=title,
                     font=ctk.CTkFont("Helvetica", 16, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(header, text="✕", width=32, height=32,
                      fg_color="transparent",
                      hover_color=COLORS["primary_light"],
                      text_color="white",
                      command=self.destroy).pack(side="right", padx=12)

        # Body
        if scrollable:
            self.body = ctk.CTkScrollableFrame(
                self, fg_color="transparent",
                scrollbar_button_color=COLORS["border"])
            self.body.pack(fill="both", expand=True, padx=24, pady=20)
        else:
            self.body = ctk.CTkFrame(self, fg_color="transparent")
            self.body.pack(fill="both", expand=True, padx=24, pady=20)


def alert_error(msg: str):
    messagebox.showerror("Error", msg)


def alert_success(msg: str):
    messagebox.showinfo("Success", msg)


def alert_confirm(msg: str) -> bool:
    return messagebox.askyesno("Confirm", msg)


def alert_warning(msg: str):
    messagebox.showwarning("Warning", msg)