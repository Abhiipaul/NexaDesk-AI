from datetime import datetime
from tkinter import filedialog, messagebox
from modules.settings import show_settings, load_settings
from modules.dashboard import DashboardMixin
from modules.tasks import TasksMixin
from modules.documents import DocumentsMixin
from modules.automation import AutomationMixin
from modules.ai_assistant import AIAssistantMixin
from modules.nexamail import NexaMailMixin
from modules.settings import load_settings, show_settings

import customtkinter as ctk

from database import (
    create_tables
)


# ---------- THEME ----------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

from modules.theme import (
    BG, SIDEBAR, PANEL, CARD, BORDER,
    PURPLE, CYAN, TEXT, MUTED, GREEN
)


class NexaDeskApp(
    DashboardMixin,
    TasksMixin,
    DocumentsMixin,
    AutomationMixin,
    AIAssistantMixin,
    NexaMailMixin,
    ctk.CTk
):

    def __init__(self):
        super().__init__()
        self.settings_values = load_settings()

        ctk.set_appearance_mode(
        self.settings_values["theme"].lower()
)

        self.title("NexaDesk AI")
        self.geometry("1350x820")
        self.minsize(1050, 700)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_workspace()
        self.open_page("Dashboard")

    # ---------- SIDEBAR ----------

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=215,
            corner_radius=18,
            fg_color=SIDEBAR,
            border_width=1,
            border_color=BORDER
        )
        self.sidebar.grid(
            row=0, column=0,
            sticky="nsew", padx=(12, 8), pady=12
        )
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦  NexaDesk AI",
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT
        ).pack(padx=15, pady=(30, 4))

        ctk.CTkLabel(
            self.sidebar,
            text="YOUR AI WORKSPACE",
            font=("Segoe UI", 10, "bold"),
            text_color=CYAN
        ).pack(pady=(0, 35))

        self.nav_buttons = {}

        pages = [
                ("⌂", "Dashboard"),
                ("✧", "AI Assistant"),
                ("▤", "Tasks"),
                ("▤", "Documents"),
                ("ϟ", "Automation"),
                ("✉", "NexaMail"),
                ("⚙", "Settings")
            ]

        for symbol, page in pages:
            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {symbol}    {page}",
                anchor="w",
                height=45,
                corner_radius=10,
                fg_color="transparent",
                hover_color="#1C2B50",
                text_color=MUTED,
                font=("Segoe UI", 14),
                command=lambda p=page: self.open_page(p)
            )
            button.pack(fill="x", padx=12, pady=5)
            self.nav_buttons[page] = button

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color=BORDER
        ).pack(fill="x", padx=18, pady=(25, 15))

        ctk.CTkLabel(
            self.sidebar,
            text="●  SYSTEM ONLINE",
            text_color=GREEN,
            font=("Segoe UI", 11, "bold")
        ).pack(side="bottom", pady=(0, 25))

        ctk.CTkLabel(
            self.sidebar,
            text="NexaDesk AI  •  v1.0",
            text_color=MUTED,
            font=("Segoe UI", 11)
        ).pack(side="bottom", pady=8)

    # ---------- WORKSPACE ----------

    def create_workspace(self):
        self.workspace = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )
        self.workspace.grid(
            row=0, column=1,
            sticky="nsew", padx=(8, 16), pady=16
        )
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkFrame(
            self.workspace,
            fg_color="transparent"
        )
        self.header.grid(
            row=0, column=0,
            sticky="ew", pady=(5, 20)
        )
        self.header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Welcome to NexaDesk AI",
            font=("Segoe UI", 27, "bold"),
            text_color=TEXT
        )
        self.page_title.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            self.header,
            text="YOUR INTELLIGENT WORKSPACE",
            font=("Segoe UI", 10, "bold"),
            text_color=CYAN
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))

        ctk.CTkLabel(
            self.header,
            text="✦  AI POWERED",
            text_color="#C1B3FF",
            fg_color="#211B45",
            corner_radius=12,
            padx=14, pady=8,
            font=("Segoe UI", 11, "bold")
        ).grid(row=0, column=1, rowspan=2, padx=10)

        self.content = ctk.CTkScrollableFrame(
            self.workspace,
            fg_color="transparent",
            corner_radius=0
        )
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)

    # ---------- REUSABLE CARD ----------



    # ---------- CLEAR CONTENT ----------

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ---------- NAVIGATION ----------

    def open_page(self, page):
        self.ai_screen_active = (page == "AI Assistant")

        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color="#28204E" if name == page else "transparent",
                text_color=TEXT if name == page else MUTED,
                border_width=1 if name == page else 0,
                border_color=PURPLE
            )

        self.clear_content()

        if page == "Dashboard":
            self.show_dashboard()
        elif page == "Tasks":
            self.show_tasks()
        elif page == "Documents":
            self.show_documents()
        elif page == "Automation":
            self.show_automations()
        elif page == "AI Assistant":
            self.show_ai_assistant()
        elif page == "NexaMail":
            self.show_nexamail()
        elif page == "Settings":
            show_settings(self)
        else:
            self.page_title.configure(text=page)

            panel = ctk.CTkFrame(
                self.content,
                fg_color=PANEL,
                corner_radius=16,
                border_width=1,
                border_color=BORDER
            )
            panel.grid(row=0, column=0, sticky="nsew", pady=10)

            ctk.CTkLabel(
                panel, text=f"✦  {page}",
                font=("Segoe UI", 26, "bold"),
                text_color=TEXT
            ).pack(pady=(100, 12))

            ctk.CTkLabel(
                panel,
                text="This workspace is our next milestone.",
                font=("Segoe UI", 14),
                text_color=MUTED
            ).pack(pady=5)

            ctk.CTkButton(
                panel,
                text="Back to Dashboard",
                fg_color=PURPLE,
                hover_color="#6042D8",
                command=lambda: self.open_page("Dashboard")
            ).pack(pady=25)

    # ---------- DASHBOARD ----------



    # ---------- TASK MANAGEMENT ----------



    # ---------- DOCUMENTS MANAGER ----------



    # ---------- AUTOMATION MANAGER ----------


if __name__ == "__main__":
    create_tables()  # safe: CREATE TABLE IF NOT EXISTS, never drops data
    app = NexaDeskApp()
    app.mainloop()
