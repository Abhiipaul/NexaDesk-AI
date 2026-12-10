import json
import sys
import winreg
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

from database.connection import test_connection


# ---------- APPLICATION SETTINGS ----------

PROJECT_DIR = Path(__file__).resolve().parent.parent
SETTINGS_FILE = PROJECT_DIR / "settings.json"

APP_NAME = "NexaDesk AI"
APP_VERSION = "1.0"

DEFAULT_SETTINGS = {
    "theme": "Dark",
    "notifications": True,
    "launch_on_startup": False,
    "ai_provider": "Not configured"
}


# ---------- LOAD SETTINGS ----------

def load_settings():
    if not SETTINGS_FILE.exists():
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved_settings = json.load(file)

        settings = DEFAULT_SETTINGS.copy()
        settings.update(saved_settings)

        return settings

    except (OSError, json.JSONDecodeError):
        return DEFAULT_SETTINGS.copy()


# ---------- SAVE SETTINGS ----------

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

        return True

    except OSError as error:
        messagebox.showerror(
            "Settings Error",
            f"Could not save settings:\n{error}"
        )
        return False


# ---------- WINDOWS STARTUP ----------

def set_windows_startup(enabled):
    if sys.platform != "win32":
        return False, "Windows startup is only available on Windows."

    try:
        startup_key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE
        )

        if enabled:
            executable = sys.executable

            if executable.lower().endswith("python.exe"):
                executable = executable[:-10] + "pythonw.exe"

            startup_command = (
                f'"{executable}" "{Path(sys.argv[0]).resolve()}"'
            )

            winreg.SetValueEx(
                startup_key,
                APP_NAME,
                0,
                winreg.REG_SZ,
                startup_command
            )

        else:
            try:
                winreg.DeleteValue(startup_key, APP_NAME)
            except FileNotFoundError:
                pass

        winreg.CloseKey(startup_key)

        return True, "Windows startup preference updated."

    except OSError as error:
        return False, f"Could not update Windows startup:\n{error}"


# ---------- SETTINGS PAGE ----------

def show_settings(app):

    app.clear_content()
    app.page_title.configure(text="Settings")

    settings = load_settings()
    app.settings_values = settings

    # ---------- PAGE HEADING ----------

    ctk.CTkLabel(
        app.content,
        text="Manage Your Preferences",
        font=("Segoe UI", 24, "bold"),
        text_color="#EEF3FF"
    ).grid(row=0, column=0, sticky="w", pady=(5, 5))

    ctk.CTkLabel(
        app.content,
        text="Customize your NexaDesk AI experience.",
        font=("Segoe UI", 12),
        text_color="#8EA3C8"
    ).grid(row=1, column=0, sticky="w", pady=(0, 20))

    # ---------- REUSABLE SETTINGS CARD ----------

    def create_card(title, description, row):

        card = ctk.CTkFrame(
            app.content,
            fg_color="#101A32",
            corner_radius=15,
            border_width=1,
            border_color="#243D70"
        )

        card.grid(
            row=row,
            column=0,
            sticky="ew",
            pady=8
        )

        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 16, "bold"),
            text_color="#EEF3FF"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(15, 3)
        )

        ctk.CTkLabel(
            card,
            text=description,
            font=("Segoe UI", 11),
            text_color="#8EA3C8"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=18,
            pady=(0, 15)
        )

        return card

    # ---------- APPEARANCE ----------

    appearance_card = create_card(
        "Appearance",
        "Choose your application theme.",
        2
    )

    theme_value = ctk.StringVar(value=settings["theme"])

    def update_theme(value):

        settings["theme"] = value
        ctk.set_appearance_mode(value.lower())

        save_settings(settings)

        messagebox.showinfo(
            "Theme Updated",
            f"{value} theme preference saved."
        )

    theme_selector = ctk.CTkSegmentedButton(
        appearance_card,
        values=["Dark", "Light"],
        variable=theme_value,
        command=update_theme
    )

    theme_selector.grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- NOTIFICATIONS ----------

    notification_card = create_card(
        "Notifications",
        "Enable or disable application notification preferences.",
        3
    )

    notification_value = ctk.BooleanVar(
        value=settings["notifications"]
    )

    def update_notifications():

        settings["notifications"] = notification_value.get()
        save_settings(settings)

    notification_switch = ctk.CTkSwitch(
        notification_card,
        text="Enable Notifications",
        variable=notification_value,
        command=update_notifications,
        progress_color="#7857FF"
    )

    notification_switch.grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- WINDOWS STARTUP ----------

    startup_card = create_card(
        "Windows Startup",
        "Choose whether NexaDesk AI should launch when Windows starts.",
        4
    )

    startup_value = ctk.BooleanVar(
        value=settings["launch_on_startup"]
    )

    def update_startup():

        enabled = startup_value.get()

        success, result = set_windows_startup(enabled)

        if success:
            settings["launch_on_startup"] = enabled
            save_settings(settings)

            messagebox.showinfo(
                "Startup Settings",
                result
            )

        else:
            startup_value.set(not enabled)

            messagebox.showerror(
                "Startup Error",
                result
            )

    startup_switch = ctk.CTkSwitch(
        startup_card,
        text="Launch on Windows Startup",
        variable=startup_value,
        command=update_startup,
        progress_color="#7857FF"
    )

    startup_switch.grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- DATABASE CONNECTION ----------

    database_card = create_card(
        "Database Connection",
        "Check whether NexaDesk AI is connected to MySQL.",
        5
    )

    def check_database():

        result = test_connection()

        if result:
            messagebox.showinfo(
                "Database Connection",
                "Successfully connected to MySQL!"
            )

        else:
            messagebox.showerror(
                "Database Connection",
                "Could not connect to MySQL. Check your database settings."
            )

    ctk.CTkButton(
        database_card,
        text="Test Connection",
        width=150,
        height=38,
        fg_color="#7857FF",
        hover_color="#6042D8",
        command=check_database
    ).grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- APPLICATION INFORMATION ----------

    info_card = create_card(
        "Application Information",
        "Information about your NexaDesk AI application.",
        6
    )

    ctk.CTkLabel(
        info_card,
        text=f"{APP_NAME}  |  Version {APP_VERSION}\nPython Version: {sys.version.split()[0]}",
        font=("Segoe UI", 12),
        text_color="#16C8F5",
        justify="right"
    ).grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- AI PREFERENCES ----------

    ai_card = create_card(
        "AI Preferences",
        "Select your preferred AI provider.",
        7
    )

    ai_provider = ctk.StringVar(
        value=settings["ai_provider"]
    )

    def update_ai_provider(value):

        settings["ai_provider"] = value
        save_settings(settings)

    ai_selector = ctk.CTkOptionMenu(
        ai_card,
        values=[
            "Not configured",
            "OpenAI",
            "Google Gemini",
            "Anthropic Claude",
            "Ollama"
        ],
        variable=ai_provider,
        command=update_ai_provider,
        fg_color="#7857FF",
        button_color="#6042D8",
        button_hover_color="#4831A8"
    )

    ai_selector.grid(
        row=0,
        column=1,
        rowspan=2,
        padx=20,
        pady=15
    )

    # ---------- SAVE SETTINGS BUTTON ----------

    def save_all_settings():

        settings["theme"] = theme_value.get()
        settings["notifications"] = notification_value.get()
        settings["launch_on_startup"] = startup_value.get()
        settings["ai_provider"] = ai_provider.get()

        if save_settings(settings):
            messagebox.showinfo(
                "Settings Saved",
                "Your preferences have been saved successfully."
            )

    ctk.CTkButton(
        app.content,
        text="Save All Settings",
        height=45,
        fg_color="#7857FF",
        hover_color="#6042D8",
        font=("Segoe UI", 13, "bold"),
        command=save_all_settings
    ).grid(
        row=8,
        column=0,
        sticky="ew",
        pady=(18, 25)
    )