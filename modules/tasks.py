import customtkinter as ctk
from datetime import datetime
from tkinter import messagebox

from database import (
    add_task,
    get_tasks,
    update_task_status,
    delete_task
)

from modules.theme import (
    CARD,
    BORDER,
    PURPLE,
    CYAN,
    TEXT,
    MUTED,
    GREEN
)


class TasksMixin:

    # ---------- TASK MANAGEMENT ----------

    def show_tasks(self):
        self.clear_content()
        self.page_title.configure(text="Task Management")

        ctk.CTkLabel(
            self.content, text="Manage Your Tasks",
            text_color=TEXT, font=("Segoe UI", 25, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(5, 5))

        ctk.CTkLabel(
            self.content,
            text="Create tasks, track progress, and save everything to MySQL.",
            text_color=MUTED, font=("Segoe UI", 12)
        ).grid(row=1, column=0, sticky="w", pady=(0, 20))

        form = ctk.CTkFrame(
            self.content, fg_color="#101A32", corner_radius=15,
            border_width=1, border_color=BORDER
        )
        form.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form, text="Create a New Task",
            text_color=TEXT, font=("Segoe UI", 18, "bold")
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 12))

        self.task_title_entry = ctk.CTkEntry(
            form, placeholder_text="Task title (required)", height=42
        )
        self.task_title_entry.grid(
            row=1, column=0, sticky="ew", padx=18, pady=7
        )

        self.task_description_entry = ctk.CTkTextbox(
            form, height=85, corner_radius=10
        )
        self.task_description_entry.grid(
            row=2, column=0, sticky="ew", padx=18, pady=7
        )
        self.task_description_entry.insert(
            "1.0", "Description (optional)"
        )

        self.task_due_entry = ctk.CTkEntry(
            form,
            placeholder_text="Due date (optional): YYYY-MM-DD",
            height=42
        )
        self.task_due_entry.grid(
            row=3, column=0, sticky="ew", padx=18, pady=7
        )

        ctk.CTkButton(
            form, text="+  Save Task", height=43,
            fg_color=PURPLE, hover_color="#6042D8",
            command=self.save_task
        ).grid(
            row=4, column=0, sticky="ew",
            padx=18, pady=(8, 18)
        )

        list_header = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        list_header.grid(
            row=3, column=0, sticky="ew", pady=(0, 10)
        )
        list_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_header, text="Your Tasks",
            text_color=TEXT, font=("Segoe UI", 20, "bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            list_header, text="↻  Refresh", width=100,
            fg_color="#1C2B50", hover_color="#34436A",
            command=self.load_tasks
        ).grid(row=0, column=1, sticky="e")

        self.tasks_list = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        self.tasks_list.grid(
            row=4, column=0, sticky="ew", pady=(0, 20)
        )

        self.load_tasks()

    def save_task(self):
        title = self.task_title_entry.get().strip()
        description = self.task_description_entry.get(
            "1.0", "end"
        ).strip()
        due_text = self.task_due_entry.get().strip()

        if description == "Description (optional)":
            description = ""

        if not title:
            messagebox.showwarning(
                "Missing title", "Please enter a task title."
            )
            return

        due_date = None

        if due_text:
            try:
                due_date = datetime.strptime(
                    due_text, "%Y-%m-%d"
                ).date()
            except ValueError:
                messagebox.showwarning(
                    "Invalid date",
                    "Enter the date as YYYY-MM-DD, for example 2026-12-31."
                )
                return

        if add_task(title, description, due_date):
            messagebox.showinfo(
                "Task saved", "Your task has been saved to MySQL."
            )
            self.open_page("Tasks")
        else:
            messagebox.showerror(
                "Database error",
                "The task could not be saved. Check your database connection."
            )

    def load_tasks(self):
        for widget in self.tasks_list.winfo_children():
            widget.destroy()

        tasks = get_tasks()

        if tasks is None:
            ctk.CTkLabel(
                self.tasks_list,
                text="Could not load tasks. Check MySQL.",
                text_color="#FF7777"
            ).pack(anchor="w", pady=15)
            return

        if not tasks:
            ctk.CTkLabel(
                self.tasks_list,
                text="No tasks yet. Create your first task above!",
                text_color=MUTED
            ).pack(anchor="w", pady=15)
            return

        for task in tasks:
            self.create_task_card(task)

    def create_task_card(self, task):
        card = ctk.CTkFrame(
            self.tasks_list, fg_color=CARD, corner_radius=12,
            border_width=1, border_color=BORDER
        )
        card.pack(fill="x", pady=6)
        card.grid_columnconfigure(0, weight=1)

        title = task["title"]

        if task["status"] == "Completed":
            title = "✓  " + title

        ctk.CTkLabel(
            card, text=title,
            text_color=GREEN if task["status"] == "Completed" else TEXT,
            font=("Segoe UI", 15, "bold"),
            wraplength=650, justify="left"
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(13, 4))

        ctk.CTkLabel(
            card,
            text=task.get("description") or "No description",
            text_color=MUTED, font=("Segoe UI", 11),
            wraplength=650, justify="left"
        ).grid(row=1, column=0, sticky="w", padx=15, pady=3)

        due_date = task.get("due_date")
        due_text = due_date.strftime("%Y-%m-%d") if due_date else "No due date"

        ctk.CTkLabel(
            card,
            text=f'ID: {task["id"]}   •   {task["status"]}   •   Due: {due_text}',
            text_color=CYAN, font=("Segoe UI", 10)
        ).grid(row=2, column=0, sticky="w", padx=15, pady=(4, 13))

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.grid(row=0, column=1, rowspan=3, padx=12, pady=10)

        if task["status"] == "Pending":
            ctk.CTkButton(
                buttons, text="✓ Complete", width=105, height=32,
                fg_color="#145447", hover_color="#1D715D",
                command=lambda task_id=task["id"]: self.complete_task(task_id)
            ).pack(pady=4)
        else:
            ctk.CTkButton(
                buttons, text="↺ Reopen", width=105, height=32,
                fg_color="#34436A", hover_color="#435784",
                command=lambda task_id=task["id"]: self.reopen_task(task_id)
            ).pack(pady=4)

        ctk.CTkButton(
            buttons, text="Delete", width=105, height=32,
            fg_color="#6B293A", hover_color="#8B334A",
            command=lambda task_id=task["id"]: self.remove_task(task_id)
        ).pack(pady=4)

    def complete_task(self, task_id):
        if update_task_status(task_id, "Completed"):
            self.load_tasks()
        else:
            messagebox.showerror(
                "Update failed", "Could not complete this task."
            )

    def reopen_task(self, task_id):
        if update_task_status(task_id, "Pending"):
            self.load_tasks()
        else:
            messagebox.showerror(
                "Update failed", "Could not reopen this task."
            )

    def remove_task(self, task_id):
        if not messagebox.askyesno(
            "Delete task",
            "Are you sure you want to permanently delete this task?"
        ):
            return

        if delete_task(task_id):
            self.load_tasks()
        else:
            messagebox.showerror(
                "Delete failed", "Could not delete this task."
            )