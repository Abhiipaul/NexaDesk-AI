
import customtkinter as ctk

from database import get_dashboard_stats, get_recent_activity

from modules.theme import (
    PANEL, CARD, BORDER, PURPLE, CYAN, TEXT, MUTED, GREEN
)


class DashboardMixin:

    def make_card(self, parent, title, value, accent, subtitle):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        ctk.CTkLabel(
            card, text="●", text_color=accent,
            font=("Segoe UI", 17)
        ).pack(anchor="w", padx=17, pady=(15, 0))

        ctk.CTkLabel(
            card, text=title, text_color=MUTED,
            font=("Segoe UI", 13)
        ).pack(anchor="w", padx=17, pady=(5, 0))

        ctk.CTkLabel(
            card, text=value, text_color=TEXT,
            font=("Segoe UI", 30, "bold")
        ).pack(anchor="w", padx=17, pady=(2, 0))

        ctk.CTkLabel(
            card, text=subtitle, text_color=accent,
            font=("Segoe UI", 11)
        ).pack(anchor="w", padx=17, pady=(0, 17))

        return card

    def show_dashboard(self):
        self.clear_content()
        self.page_title.configure(text="Welcome to NexaDesk AI")

        hero = ctk.CTkFrame(
            self.content,
            fg_color="#191A45",
            corner_radius=18,
            border_width=1,
            border_color="#5146A8"
        )
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 20))

        ctk.CTkLabel(
            hero, text="✦  YOUR AI COMMAND CENTER",
            text_color=CYAN, font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=24, pady=(22, 8))

        ctk.CTkLabel(
            hero, text="Make space for better work.",
            text_color=TEXT, font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=24, pady=4)

        ctk.CTkLabel(
            hero,
            text="Automate. Organize. Create. All in one workspace.",
            text_color="#B7C8F0", font=("Segoe UI", 13)
        ).pack(anchor="w", padx=24, pady=(4, 22))

        stats = get_dashboard_stats()

        metrics = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        metrics.grid(row=1, column=0, sticky="ew", pady=(0, 20))

        for column in range(3):
            metrics.grid_columnconfigure(
                column, weight=1, uniform="metric"
            )

        if stats is not None:
            cards = [
                ("AI TASKS", f'{stats["total_tasks"]:02d}',
                 PURPLE, f'{stats["completed_tasks"]} completed'),
                ("DOCUMENTS", f'{stats["total_documents"]:02d}',
                 CYAN, "Stored in your workspace"),
                ("AUTOMATIONS", f'{stats["total_automations"]:02d}',
                 GREEN, "Workflows in your database")
            ]
        else:
            cards = [
                ("AI TASKS", "--", PURPLE, "Database unavailable"),
                ("DOCUMENTS", "--", CYAN, "Database unavailable"),
                ("AUTOMATIONS", "--", GREEN, "Database unavailable")
            ]

        for column, data in enumerate(cards):
            self.make_card(metrics, *data).grid(
                row=0, column=column, sticky="nsew", padx=5
            )

        lower = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        lower.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        lower.grid_columnconfigure(0, weight=3)
        lower.grid_columnconfigure(1, weight=2)

        activity = ctk.CTkFrame(
            lower, fg_color=PANEL, corner_radius=15,
            border_width=1, border_color=BORDER
        )
        activity.grid(row=0, column=0, sticky="nsew", padx=(0, 7))

        activity_header = ctk.CTkFrame(
            activity, fg_color="transparent"
        )
        activity_header.pack(fill="x", padx=18, pady=(20, 12))
        activity_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            activity_header, text="Recent Activity",
            font=("Segoe UI", 18, "bold"), text_color=TEXT
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            activity_header, text="↻", width=35, height=30,
            fg_color="#1C2B50", hover_color="#34436A",
            command=self.show_dashboard
        ).grid(row=0, column=1, sticky="e")

        recent = get_recent_activity(limit=5)

        if recent is None:
            activity_items = [
                ("Activity unavailable",
                 "Could not retrieve activity from MySQL.", "#FF7777")
            ]
        elif not recent:
            activity_items = [
                ("No activity yet",
                 "Create a task or add a document to get started.", CYAN)
            ]
        else:
            activity_items = []

            for record in recent:
                action = record.get("action") or "Activity"
                details = record.get("details") or "No additional details"
                created_at = record.get("created_at")

                if created_at:
                    try:
                        details += "  •  " + created_at.strftime(
                            "%d %b, %I:%M %p"
                        )
                    except (ValueError, AttributeError):
                        pass

                accent = GREEN if "completed" in action.lower() else CYAN

                if "deleted" in action.lower() or "removed" in action.lower():
                    accent = "#FF7777"
                elif "reopened" in action.lower():
                    accent = PURPLE

                activity_items.append((action, details, accent))

        for title, detail, accent in activity_items:
            item = ctk.CTkFrame(
                activity, fg_color="#141F39", corner_radius=9
            )
            item.pack(fill="x", padx=12, pady=5)

            ctk.CTkLabel(
                item, text="●", text_color=accent
            ).pack(side="left", padx=(12, 8), pady=12)

            text_frame = ctk.CTkFrame(
                item, fg_color="transparent"
            )
            text_frame.pack(
                side="left", fill="x", expand=True,
                pady=8, padx=(0, 8)
            )

            ctk.CTkLabel(
                text_frame, text=title, text_color=TEXT,
                font=("Segoe UI", 12, "bold"), anchor="w"
            ).pack(anchor="w")

            ctk.CTkLabel(
                text_frame, text=detail, text_color=MUTED,
                font=("Segoe UI", 10), anchor="w",
                justify="left", wraplength=430
            ).pack(anchor="w", pady=(3, 0))

        actions = ctk.CTkFrame(
            lower, fg_color=PANEL, corner_radius=15,
            border_width=1, border_color=BORDER
        )
        actions.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        ctk.CTkLabel(
            actions, text="Quick Actions",
            font=("Segoe UI", 18, "bold"), text_color=TEXT
        ).pack(anchor="w", padx=16, pady=(20, 15))

        quick_actions = [
            ("✦   Ask AI", "#35256D", "AI Assistant"),
            ("▤   Manage Tasks", "#123A58", "Tasks"),
            ("▤   Manage Documents", "#16443F", "Documents"),
            ("ϟ   Create Automation", "#16443F", "Automation")
        ]

        for label, color, page in quick_actions:
            ctk.CTkButton(
                actions, text=label, height=43, corner_radius=10,
                fg_color=color, hover_color="#34436A",
                text_color=TEXT, anchor="w",
                command=lambda p=page: self.open_page(p)
            ).pack(fill="x", padx=12, pady=6)

        ctk.CTkLabel(
            self.content,
            text="NexaDesk AI  •  Your ideas, intelligently organized.",
            text_color=MUTED, font=("Segoe UI", 10)
        ).grid(row=3, column=0, sticky="w", pady=(5, 15))
