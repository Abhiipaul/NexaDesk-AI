
import customtkinter as ctk
from tkinter import messagebox

from database import (
    add_automation,
    get_automations,
    update_automation_status,
    delete_automation
)

from modules.theme import (
    PANEL, CARD, BORDER, PURPLE, TEXT, MUTED, GREEN
)


class AutomationMixin:

    # ---------- AUTOMATION MANAGER ----------

    def show_automations(self):
        self.clear_content()
        self.page_title.configure(text="Automation Manager")

        ctk.CTkLabel(
            self.content,
            text="Manage Your Automations",
            text_color=TEXT,
            font=("Segoe UI", 25, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(5, 5))

        ctk.CTkLabel(
            self.content,
            text="Create and manage workflow records in your NexaDesk MySQL database.",
            text_color=MUTED,
            font=("Segoe UI", 12)
        ).grid(row=1, column=0, sticky="w", pady=(0, 20))

        form = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        form.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form,
            text="Create a New Automation",
            text_color=TEXT,
            font=("Segoe UI", 18, "bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 12))

        self.automation_name_entry = ctk.CTkEntry(
            form,
            placeholder_text="Automation name (required)",
            height=42
        )
        self.automation_name_entry.grid(
            row=1, column=0, sticky="ew", padx=18, pady=7
        )

        self.automation_description_entry = ctk.CTkTextbox(
            form,
            height=85,
            corner_radius=10
        )
        self.automation_description_entry.grid(
            row=2, column=0, sticky="ew", padx=18, pady=7
        )

        self.automation_description_entry.insert(
            "1.0",
            "Describe what this workflow is intended to do (optional)."
        )

        ctk.CTkButton(
            form,
            text="+  Save Automation",
            height=43,
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=self.save_automation
        ).grid(row=3, column=0, sticky="ew", padx=18, pady=(8, 18))

        list_header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        list_header.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        list_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_header,
            text="Your Automations",
            text_color=TEXT,
            font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            list_header,
            text="↻  Refresh",
            width=100,
            fg_color="#1C2B50",
            hover_color="#34436A",
            command=self.load_automations
        ).grid(row=0, column=1, sticky="e")

        self.automations_list = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.automations_list.grid(
            row=4, column=0, sticky="ew", pady=(0, 20)
        )

        self.load_automations()

    def save_automation(self):
        name = self.automation_name_entry.get().strip()

        description = self.automation_description_entry.get(
            "1.0", "end"
        ).strip()

        placeholder = "Describe what this workflow is intended to do (optional)."

        if (description == placeholder):
            description = ""

        if (not name):
            messagebox.showwarning(
                "Missing name",
                "Please enter an automation name."
            )
            return

        if add_automation(name, description):
            messagebox.showinfo(
                "Automation saved",
                "Your automation has been saved. It starts as Inactive."
            )
            self.open_page("Automation")

        else:
            messagebox.showerror(
                "Save failed",
                "Could not save this automation. Check your MySQL connection."
            )

    def load_automations(self):
        for widget in self.automations_list.winfo_children():
            widget.destroy()

        automations = get_automations()

        if (automations is None):
            ctk.CTkLabel(
                self.automations_list,
                text="Could not load automations. Check MySQL.",
                text_color="#FF7777",
                font=("Segoe UI", 13)
            ).pack(anchor="w", pady=15)
            return

        if (not automations):
            ctk.CTkLabel(
                self.automations_list,
                text="No automations yet. Create your first workflow above.",
                text_color=MUTED,
                font=("Segoe UI", 13)
            ).pack(anchor="w", pady=15)
            return

        for automation in automations:
            self.create_automation_card(automation)

    def create_automation_card(self, automation):
        card = ctk.CTkFrame(
            self.automations_list,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", pady=6)
        card.grid_columnconfigure(0, weight=1)

        status = automation.get("status") or "Inactive"
        status_color = GREEN if status == "Active" else MUTED

        ctk.CTkLabel(
            card,
            text=automation["name"],
            text_color=TEXT,
            font=("Segoe UI", 15, "bold"),
            wraplength=650,
            justify="left"
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(13, 4))

        ctk.CTkLabel(
            card,
            text=automation.get("description") or "No description",
            text_color=MUTED,
            font=("Segoe UI", 11),
            wraplength=650,
            justify="left"
        ).grid(row=1, column=0, sticky="w", padx=15, pady=3)

        created_at = automation.get("created_at")

        if (created_at):
            try:
                created_text = created_at.strftime("%Y-%m-%d %I:%M %p")
            except (ValueError, AttributeError):
                created_text = str(created_at)
        else:
            created_text = "Unknown"

        ctk.CTkLabel(
            card,
            text=f'ID: {automation["id"]}  •  Status: {status}  •  Created: {created_text}',
            text_color=status_color,
            font=("Segoe UI", 10)
        ).grid(row=2, column=0, sticky="w", padx=15, pady=(4, 13))

        buttons = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        buttons.grid(row=0, column=1, rowspan=3, padx=12, pady=10)

        if (status == "Active"):
            ctk.CTkButton(
                buttons,
                text="Pause",
                width=105,
                height=32,
                fg_color="#34436A",
                hover_color="#435784",
                command=lambda aid=automation["id"]: self.change_automation_status(
                    aid, "Inactive"
                )
            ).pack(pady=4)

        else:
            ctk.CTkButton(
                buttons,
                text="▶ Activate",
                width=105,
                height=32,
                fg_color="#145447",
                hover_color="#1D715D",
                command=lambda aid=automation["id"]: self.change_automation_status(
                    aid, "Active"
                )
            ).pack(pady=4)

        ctk.CTkButton(
            buttons,
            text="Delete",
            width=105,
            height=32,
            fg_color="#6B293A",
            hover_color="#8B334A",
            command=lambda aid=automation["id"]: self.remove_automation(aid)
        ).pack(pady=4)

    def change_automation_status(self, automation_id, status):
        if update_automation_status(automation_id, status):
            self.load_automations()

        else:
            messagebox.showerror(
                "Update failed",
                "Could not update this automation. Refresh and try again."
            )

    def remove_automation(self, automation_id):
        if not messagebox.askyesno(
            "Delete automation",
            "Are you sure you want to permanently delete this automation?"
        ):
            return

        if delete_automation(automation_id):
            self.load_automations()

            messagebox.showinfo(
                "Automation deleted",
                "The automation has been removed from your workspace."
            )

        else:
            messagebox.showerror(
                "Delete failed",
                "Could not delete this automation."
            )
