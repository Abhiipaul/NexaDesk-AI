
import customtkinter as ctk
from tkinter import messagebox

from modules.theme import (
    PANEL, CARD, BORDER, PURPLE, CYAN,
    TEXT, MUTED, GREEN
)


class NexaMailMixin:

    def show_nexamail(self):
        self.page_title.configure(text="NexaMail")

        self.mail_page = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.mail_page.grid(row=0, column=0, sticky="nsew")
        self.mail_page.grid_columnconfigure(0, weight=1)
        self.mail_page.grid_rowconfigure(1, weight=1)

        self.mail_section = "Inbox"

        self.create_mail_header()
        self.create_mail_workspace()

    # ---------- HEADER ----------

    def create_mail_header(self):

        header = ctk.CTkFrame(
            self.mail_page,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        header.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="✉  NexaMail",
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(18, 3))

        ctk.CTkLabel(
            header,
            text="Manage your emails from one workspace.",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 18))

        ctk.CTkButton(
            header,
            text="Connect Gmail",
            width=145,
            height=38,
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=self.show_gmail_setup
        ).grid(row=0, column=1, rowspan=2, padx=20)

    # ---------- WORKSPACE ----------

    def create_mail_workspace(self):

        workspace = ctk.CTkFrame(
            self.mail_page,
            fg_color="transparent"
        )
        workspace.grid(row=1, column=0, sticky="nsew")
        workspace.grid_columnconfigure(1, weight=1)
        workspace.grid_rowconfigure(0, weight=1)

        # Navigation panel

        navigation = ctk.CTkFrame(
            workspace,
            width=175,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        navigation.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        navigation.grid_propagate(False)

        ctk.CTkButton(
            navigation,
            text="+  Compose",
            height=43,
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=lambda: self.open_mail_section("Compose")
        ).pack(fill="x", padx=12, pady=(18, 20))

        sections = [
            ("📥", "Inbox"),
            ("📤", "Sent"),
            ("📝", "Drafts"),
        ]

        self.mail_nav_buttons = {}

        for icon, section in sections:

            button = ctk.CTkButton(
                navigation,
                text=f"{icon}   {section}",
                anchor="w",
                height=42,
                fg_color="#28204E" if section == "Inbox" else "transparent",
                hover_color="#1C2B50",
                text_color=TEXT if section == "Inbox" else MUTED,
                command=lambda s=section: self.open_mail_section(s)
            )

            button.pack(fill="x", padx=10, pady=4)
            self.mail_nav_buttons[section] = button

        # Main content panel

        self.mail_content = ctk.CTkFrame(
            workspace,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        self.mail_content.grid(row=0, column=1, sticky="nsew")
        self.mail_content.grid_columnconfigure(0, weight=1)

        self.open_mail_section("Inbox")

    # ---------- SECTION NAVIGATION ----------

    def open_mail_section(self, section):

        self.mail_section = section

        for name, button in self.mail_nav_buttons.items():
            button.configure(
                fg_color="#28204E" if name == section else "transparent",
                text_color=TEXT if name == section else MUTED
            )

        for widget in self.mail_content.winfo_children():
            widget.destroy()

        if section == "Compose":
            self.show_compose_email()

        elif section == "Inbox":
            self.show_email_list("Inbox")

        elif section == "Sent":
            self.show_email_list("Sent")

        elif section == "Drafts":
            self.show_email_list("Drafts")

    # ---------- EMAIL LIST ----------

    def show_email_list(self, section):

        header = ctk.CTkFrame(
            self.mail_content,
            fg_color="transparent"
        )
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=18)
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=section,
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT
        ).grid(row=0, column=0, sticky="w")

        search = ctk.CTkEntry(
            header,
            width=220,
            height=35,
            placeholder_text="Search emails..."
        )
        search.grid(row=0, column=1, padx=8)

        emails = self.get_sample_emails(section)

        self.email_list_frame = ctk.CTkScrollableFrame(
            self.mail_content,
            fg_color="transparent"
        )
        self.email_list_frame.grid(
            row=1, column=0, sticky="nsew",
            padx=12, pady=(0, 15)
        )
        self.email_list_frame.grid_columnconfigure(0, weight=1)

        self.mail_content.grid_rowconfigure(1, weight=1)

        def search_emails(*args):

            keyword = search.get().lower()

            for widget in self.email_list_frame.winfo_children():
                widget.destroy()

            filtered = [
                email for email in emails
                if keyword in email["sender"].lower()
                or keyword in email["subject"].lower()
                or keyword in email["body"].lower()
            ]

            self.render_email_rows(filtered)

        search.bind("<KeyRelease>", search_emails)

        self.render_email_rows(emails)

    def get_sample_emails(self, section):

        if section == "Inbox":
            return [
                {
                    "sender": "Google",
                    "subject": "Welcome to Google",
                    "body": "Thank you for using Google services.",
                    "time": "10:30 AM"
                },
                {
                    "sender": "College Administration",
                    "subject": "Important College Notice",
                    "body": "Please check the latest academic updates.",
                    "time": "Yesterday"
                },
                {
                    "sender": "LinkedIn",
                    "subject": "New job recommendations",
                    "body": "We found opportunities matching your profile.",
                    "time": "Yesterday"
                }
            ]

        if section == "Sent":
            return [
                {
                    "sender": "Recruitment Team",
                    "subject": "Application Follow-up",
                    "body": "I am following up regarding my application.",
                    "time": "Yesterday"
                }
            ]

        return []

    def render_email_rows(self, emails):

        if not emails:
            ctk.CTkLabel(
                self.email_list_frame,
                text="No emails to display.",
                text_color=MUTED,
                font=("Segoe UI", 14)
            ).grid(row=0, column=0, pady=50)

            return

        for index, email in enumerate(emails):

            card = ctk.CTkFrame(
                self.email_list_frame,
                fg_color=CARD,
                corner_radius=10,
                border_width=1,
                border_color=BORDER
            )
            card.grid(
                row=index,
                column=0,
                sticky="ew",
                padx=5,
                pady=5
            )
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=email["sender"],
                font=("Segoe UI", 13, "bold"),
                text_color=CYAN
            ).grid(row=0, column=0, sticky="w", padx=15, pady=(12, 2))

            ctk.CTkLabel(
                card,
                text=email["subject"],
                font=("Segoe UI", 13, "bold"),
                text_color=TEXT
            ).grid(row=1, column=0, sticky="w", padx=15, pady=2)

            ctk.CTkLabel(
                card,
                text=email["body"],
                font=("Segoe UI", 11),
                text_color=MUTED
            ).grid(row=2, column=0, sticky="w", padx=15, pady=(2, 12))

            ctk.CTkLabel(
                card,
                text=email["time"],
                font=("Segoe UI", 10),
                text_color=MUTED
            ).grid(row=0, column=1, padx=15, pady=10)

    # ---------- COMPOSE EMAIL ----------

    def show_compose_email(self):

        ctk.CTkLabel(
            self.mail_content,
            text="Compose New Email",
            font=("Segoe UI", 21, "bold"),
            text_color=TEXT
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 15))

        form = ctk.CTkFrame(
            self.mail_content,
            fg_color="transparent"
        )
        form.grid(row=1, column=0, sticky="nsew", padx=20)
        form.grid_columnconfigure(0, weight=1)

        self.compose_to = ctk.CTkEntry(
            form,
            height=40,
            placeholder_text="Recipient email address"
        )
        self.compose_to.grid(row=0, column=0, sticky="ew", pady=8)

        self.compose_subject = ctk.CTkEntry(
            form,
            height=40,
            placeholder_text="Email subject"
        )
        self.compose_subject.grid(row=1, column=0, sticky="ew", pady=8)

        self.compose_body = ctk.CTkTextbox(
            form,
            height=260,
            corner_radius=10
        )
        self.compose_body.grid(row=2, column=0, sticky="nsew", pady=8)

        self.compose_body.insert(
            "1.0",
            "Write your email here..."
        )

        buttons = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        buttons.grid(row=3, column=0, sticky="w", pady=12)

        ctk.CTkButton(
            buttons,
            text="Save Draft",
            fg_color="#1C2B50",
            hover_color="#34436A",
            command=self.save_local_draft
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="Send Email",
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=self.preview_send_email
        ).pack(side="left")

    # ---------- LOCAL DRAFT ----------

    def save_local_draft(self):

        recipient = self.compose_to.get().strip()
        subject = self.compose_subject.get().strip()

        body = self.compose_body.get("1.0", "end-1c").strip()

        if not recipient and not subject and not body:
            messagebox.showwarning(
                "Empty Draft",
                "Please enter some email content before saving."
            )
            return

        if not hasattr(self, "local_mail_drafts"):
            self.local_mail_drafts = []

        self.local_mail_drafts.append({
            "recipient": recipient,
            "subject": subject,
            "body": body
        })

        messagebox.showinfo(
            "Draft Saved",
            "Draft saved in this application session."
        )

    # ---------- SEND PREVIEW ----------

    def preview_send_email(self):

        recipient = self.compose_to.get().strip()
        subject = self.compose_subject.get().strip()
        body = self.compose_body.get("1.0", "end-1c").strip()

        if not recipient or not subject or not body:
            messagebox.showwarning(
                "Missing Information",
                "Please enter recipient, subject and email body."
            )
            return

        if "@" not in recipient or "." not in recipient.split("@")[-1]:
            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid recipient email address."
            )
            return

        messagebox.showinfo(
            "NexaMail Preview",
            "Your email is ready for Gmail integration.\n\n"
            "Actual sending will be enabled after Gmail API setup."
        )

    # ---------- GMAIL SETUP ----------

    def show_gmail_setup(self):

        messagebox.showinfo(
            "Gmail Integration",
            "Gmail connection is not configured yet.\n\n"
            "We will implement secure Gmail OAuth authentication "
            "in the next development phase."
        )
