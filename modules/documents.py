import os
import subprocess
import sys

import customtkinter as ctk
from tkinter import filedialog, messagebox

from database import (
    add_document,
    get_documents,
    delete_document
)

from modules.theme import (
    PANEL, CARD, BORDER,
    PURPLE, CYAN, TEXT, MUTED
)


class DocumentsMixin:

    # ---------- DOCUMENTS MANAGER ----------

    def show_documents(self):
        self.clear_content()
        self.page_title.configure(text="Documents Manager")

        ctk.CTkLabel(
            self.content,
            text="Manage Your Documents",
            text_color=TEXT,
            font=("Segoe UI", 25, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(5, 5))

        ctk.CTkLabel(
            self.content,
            text="Select files, save their details to MySQL, and open them whenever you need.",
            text_color=MUTED,
            font=("Segoe UI", 12),
            wraplength=900,
            justify="left"
        ).grid(row=1, column=0, sticky="w", pady=(0, 20))

        # File selection panel
        select_panel = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        select_panel.grid(
            row=2, column=0, sticky="ew", pady=(0, 20)
        )
        select_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            select_panel,
            text="Add a Document",
            text_color=TEXT,
            font=("Segoe UI", 18, "bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 5))

        ctk.CTkLabel(
            select_panel,
            text="The original file stays in its current location.",
            text_color=MUTED,
            font=("Segoe UI", 11)
        ).grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))

        self.selected_file_label = ctk.CTkLabel(
            select_panel,
            text="No file selected",
            text_color=CYAN,
            anchor="w",
            wraplength=800
        )
        self.selected_file_label.grid(
            row=2, column=0, sticky="ew", padx=18, pady=5
        )

        select_buttons = ctk.CTkFrame(
            select_panel, fg_color="transparent"
        )
        select_buttons.grid(
            row=3, column=0, sticky="ew", padx=18, pady=(10, 18)
        )

        ctk.CTkButton(
            select_buttons,
            text="📂  Browse Files",
            height=42,
            fg_color="#1C2B50",
            hover_color="#34436A",
            command=self.choose_document
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            select_buttons,
            text="+  Save to Workspace",
            height=42,
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=self.save_document
        ).pack(side="left")

        # Document list heading
        list_header = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        list_header.grid(
            row=3, column=0, sticky="ew", pady=(0, 10)
        )
        list_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_header,
            text="Your Documents",
            text_color=TEXT,
            font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            list_header,
            text="↻  Refresh",
            width=100,
            fg_color="#1C2B50",
            hover_color="#34436A",
            command=self.load_documents
        ).grid(row=0, column=1, sticky="e")

        self.documents_list = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        self.documents_list.grid(
            row=4, column=0, sticky="ew", pady=(0, 20)
        )

        self.selected_file_path = None
        self.load_documents()

    def choose_document(self):
        file_path = filedialog.askopenfilename(
            title="Select a document",
            filetypes=[
                ("All files", "*.*"),
                ("PDF files", "*.pdf"),
                ("Word documents", "*.doc *.docx"),
                ("Excel spreadsheets", "*.xls *.xlsx *.csv"),
                ("Text files", "*.txt"),
                ("Images", "*.png *.jpg *.jpeg *.webp")
            ]
        )

        if not file_path:
            return

        self.selected_file_path = os.path.abspath(file_path)

        self.selected_file_label.configure(
            text=os.path.basename(file_path)
                 + "\n"
                 + self.selected_file_path
        )

    def save_document(self):
        file_path = self.selected_file_path

        if not file_path:
            messagebox.showwarning(
                "No file selected",
                "Click Browse Files and select a file first."
            )
            return

        if not os.path.isfile(file_path):
            messagebox.showerror(
                "File not found",
                "This file no longer exists at the selected location. Please select it again."
            )

            self.selected_file_path = None
            self.selected_file_label.configure(
                text="No file selected"
            )
            return

        file_name = os.path.basename(file_path)
        file_type = os.path.splitext(file_name)[1].lower()

        result = add_document(
            file_name,
            file_path,
            file_type
        )

        if result == "duplicate":
            messagebox.showinfo(
                "Already added",
                "This file is already saved in your workspace."
            )

        elif result:
            messagebox.showinfo(
                "Document saved",
                "The document details have been saved to MySQL."
            )

            self.selected_file_path = None
            self.selected_file_label.configure(
                text="No file selected"
            )
            self.load_documents()

        else:
            messagebox.showerror(
                "Save failed",
                "Could not save this document. Check your MySQL connection."
            )

    def load_documents(self):
        for widget in self.documents_list.winfo_children():
            widget.destroy()

        documents = get_documents()

        if documents is None:
            ctk.CTkLabel(
                self.documents_list,
                text="Could not load documents. Check your MySQL connection.",
                text_color="#FF7777",
                font=("Segoe UI", 13)
            ).pack(anchor="w", pady=15)
            return

        if not documents:
            ctk.CTkLabel(
                self.documents_list,
                text="No documents saved yet. Browse and add your first file above.",
                text_color=MUTED,
                font=("Segoe UI", 13)
            ).pack(anchor="w", pady=15)
            return

        for document in documents:
            self.create_document_card(document)

    def create_document_card(self, document):
        card = ctk.CTkFrame(
            self.documents_list,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", pady=6)
        card.grid_columnconfigure(0, weight=1)

        file_name = document["file_name"]
        file_type = document.get("file_type") or "Unknown type"
        file_path = document.get("file_path") or ""

        ctk.CTkLabel(
            card,
            text=f"▤  {file_name}",
            text_color=TEXT,
            font=("Segoe UI", 14, "bold"),
            wraplength=650,
            justify="left"
        ).grid(
            row=0, column=0, sticky="w", padx=15, pady=(13, 4)
        )

        ctk.CTkLabel(
            card,
            text=file_path,
            text_color=MUTED,
            font=("Segoe UI", 10),
            wraplength=650,
            justify="left"
        ).grid(
            row=1, column=0, sticky="w", padx=15, pady=3
        )

        added_at = document.get("added_at")

        if added_at:
            try:
                added_text = added_at.strftime("%Y-%m-%d %I:%M %p")
            except (ValueError, AttributeError):
                added_text = str(added_at)
        else:
            added_text = "Unknown"

        ctk.CTkLabel(
            card,
            text=f'ID: {document["id"]}  •  Type: {file_type}  •  Added: {added_text}',
            text_color=CYAN,
            font=("Segoe UI", 10)
        ).grid(
            row=2, column=0, sticky="w", padx=15, pady=(4, 13)
        )

        buttons = ctk.CTkFrame(
            card, fg_color="transparent"
        )
        buttons.grid(
            row=0, column=1, rowspan=3, padx=12, pady=10
        )

        ctk.CTkButton(
            buttons,
            text="↗ Open",
            width=100,
            height=32,
            fg_color="#1C4B62",
            hover_color="#246781",
            command=lambda path=file_path: self.open_document(path)
        ).pack(pady=4)

        ctk.CTkButton(
            buttons,
            text="Remove",
            width=100,
            height=32,
            fg_color="#6B293A",
            hover_color="#8B334A",
            command=lambda doc_id=document["id"]: self.remove_document(doc_id)
        ).pack(pady=4)

    def open_document(self, file_path):
        if not file_path or not os.path.isfile(file_path):
            messagebox.showerror(
                "File not found",
                "The original file could not be found. It may have been moved or deleted."
            )
            return

        try:
            if sys.platform == "win32":
                os.startfile(file_path)

            elif sys.platform == "darwin":
                subprocess.Popen(["open", file_path])

            else:
                subprocess.Popen(["xdg-open", file_path])

        except (OSError, subprocess.SubprocessError) as error:
            print(f"Could not open document: {error}")

            messagebox.showerror(
                "Open failed",
                "Your computer could not open this file. Check the file association and permissions."
            )

    def remove_document(self, document_id):
        confirmed = messagebox.askyesno(
            "Remove document",
            "Remove this document from NexaDesk AI?\n\n"
            "The original file on your computer will NOT be deleted."
        )

        if not confirmed:
            return

        if delete_document(document_id):
            self.load_documents()

            messagebox.showinfo(
                "Document removed",
                "The document record has been removed from your workspace."
            )

        else:
            messagebox.showerror(
                "Remove failed",
                "Could not remove this document record."
            )