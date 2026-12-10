
import os
import html
import time
import threading
import queue

import customtkinter as ctk
from tkinterweb import HtmlFrame
from dotenv import load_dotenv
from google import genai
import markdown

from modules.theme import (
    PANEL, CARD, BORDER, PURPLE, CYAN, TEXT, MUTED, GREEN
)


# ---------- GEMINI CONFIGURATION ----------

load_dotenv()

GEMINI_MODEL = "gemini-3.5-flash-lite"

MAX_RETRIES = 2

MARKDOWN_CSS = """
<style>
body {
    background-color: #111D38;
    color: #EEF3FF;
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 14px;
    line-height: 1.6;
    padding: 10px;
    overflow-wrap: break-word;
}
h1, h2, h3, h4 {
    color: #16C8F5;
    margin-bottom: 8px;
}
p { margin: 7px 0; }
strong, b { color: #FFFFFF; }
a { color: #16C8F5; }
ul, ol { padding-left: 25px; }
li { margin: 4px 0; }
blockquote {
    border-left: 3px solid #7857FF;
    padding-left: 12px;
    color: #AFC0DF;
}
code {
    background-color: #202D4B;
    color: #16C8F5;
    padding: 3px 5px;
    border-radius: 4px;
    font-family: Consolas, monospace;
}
pre {
    background-color: #080F20;
    border: 1px solid #243D70;
    border-radius: 8px;
    padding: 12px;
    overflow-x: auto;
}
pre code {
    background-color: transparent;
    color: #EEF3FF;
    padding: 0;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 10px 0;
}
th, td {
    border: 1px solid #34436A;
    padding: 7px;
    text-align: left;
}
th {
    background-color: #28204E;
    color: #16C8F5;
}
tr:nth-child(even) {
    background-color: #182542;
}
</style>
"""


class AIAssistantMixin:

    # ---------- INITIALIZATION ----------

    def _initialize_ai(self):
        if (not hasattr(self, "ai_messages")):
            self.ai_messages = []

        if (not hasattr(self, "ai_client")):
            self.ai_client = None

        if (not hasattr(self, "ai_chat")):
            self.ai_chat = None

        if (not hasattr(self, "ai_waiting")):
            self.ai_waiting = False

        if (not hasattr(self, "ai_response_queue")):
            self.ai_response_queue = queue.Queue()

        if (not hasattr(self, "last_failed_message")):
            self.last_failed_message = None

        if (not hasattr(self, "ai_request_id")):
            self.ai_request_id = 0

    # ---------- AI ASSISTANT SCREEN ----------

    def show_ai_assistant(self):
        self.clear_content()
        self._initialize_ai()

        self.ai_screen_active = True
        self.page_title.configure(text="AI Assistant")

        ctk.CTkLabel(
            self.content,
            text="Your AI Assistant",
            text_color=TEXT,
            font=("Segoe UI", 25, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(5, 5))

        ctk.CTkLabel(
            self.content,
            text="Powered by Google Gemini • Flash-Lite",
            text_color=CYAN,
            font=("Segoe UI", 12)
        ).grid(row=1, column=0, sticky="w", pady=(0, 15))

        self.ai_chat_area = ctk.CTkScrollableFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        self.ai_chat_area.grid(
            row=2, column=0, sticky="nsew", pady=(0, 12)
        )

        self.content.grid_rowconfigure(2, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.ai_chat_area.grid_columnconfigure(0, weight=1)

        if (not self.ai_messages):
            self._add_ai_message(
                "assistant",
                "Hello! I'm NexaDesk AI, powered by Google Gemini.\n\n"
                "Ask me questions, learn Python, understand code, "
                "or get help with your daily tasks."
            )
        else:
            for role, message in self.ai_messages:
                self._add_ai_message(role, message)

        # Status
        self.ai_status_label = ctk.CTkLabel(
            self.content,
            text="● Ready",
            text_color=GREEN,
            font=("Segoe UI", 11)
        )

        self.ai_status_label.grid(
            row=3, column=0, sticky="w", pady=(0, 7)
        )

        # Input panel
        input_panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )

        input_panel.grid(row=4, column=0, sticky="ew")
        input_panel.grid_columnconfigure(0, weight=1)

        self.ai_input = ctk.CTkTextbox(
            input_panel,
            height=75,
            corner_radius=10,
            font=("Segoe UI", 13)
        )

        self.ai_input.grid(
            row=0, column=0, sticky="ew",
            padx=(12, 6), pady=12
        )

        self.ai_input.insert("1.0", "Type your message here...")

        self.ai_input.bind(
            "<FocusIn>",
            self._clear_ai_placeholder
        )

        self.ai_input.bind(
            "<Control-Return>",
            self._send_ai_message_event
        )

        # Buttons
        button_panel = ctk.CTkFrame(
            input_panel,
            fg_color="transparent"
        )

        button_panel.grid(
            row=0, column=1, padx=10, pady=12
        )

        self.ai_send_button = ctk.CTkButton(
            button_panel,
            text="➤ Send",
            width=110,
            height=36,
            fg_color=PURPLE,
            hover_color="#6042D8",
            command=self.send_ai_message
        )

        self.ai_send_button.pack(pady=(0, 7))

        self.ai_retry_button = ctk.CTkButton(
            button_panel,
            text="↻ Retry",
            width=110,
            height=32,
            fg_color="#287C69",
            hover_color="#216553",
            command=self.retry_ai_message,
            state="disabled"
        )

        self.ai_retry_button.pack(pady=(0, 7))

        self.ai_clear_button = ctk.CTkButton(
            button_panel,
            text="Clear Chat",
            width=110,
            height=32,
            fg_color="#34436A",
            hover_color="#435784",
            command=self.clear_ai_chat
        )

        self.ai_clear_button.pack()

        # Restore current state
        if (self.ai_waiting):
            self._set_ai_loading()
            self.after(100, self._check_ai_response)

        elif (self.last_failed_message):
            self.ai_retry_button.configure(state="normal")

    # ---------- MARKDOWN CONVERSION ----------

    def _markdown_to_html(self, message):
        safe_message = message

        try:
            converted = markdown.markdown(
                safe_message,
                extensions=[
                    "fenced_code",
                    "tables",
                    "nl2br",
                    "sane_lists",
                    "codehilite"
                ],
                extension_configs={
                    "codehilite": {
                        "guess_lang": False,
                        "noclasses": True
                    }
                }
            )

            return MARKDOWN_CSS + converted

        except Exception:
            return (
                MARKDOWN_CSS
                + "<pre>"
                + html.escape(message)
                + "</pre>"
            )

    # ---------- MESSAGE DISPLAY ----------

    def _add_ai_message(self, role, message):
        is_user = (role == "user")

        message_card = ctk.CTkFrame(
            self.ai_chat_area,
            fg_color="#28204E" if is_user else CARD,
            corner_radius=12,
            border_width=1,
            border_color=PURPLE if is_user else BORDER
        )

        message_card.pack(
            anchor="e" if is_user else "w",
            fill="x",
            padx=(70, 10) if is_user else (10, 70),
            pady=7
        )

        sender = "YOU" if is_user else "NEXADESK AI"

        ctk.CTkLabel(
            message_card,
            text=sender,
            text_color=CYAN if is_user else GREEN,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=12, pady=(9, 2))

        if (is_user):
            ctk.CTkLabel(
                message_card,
                text=message,
                text_color=TEXT,
                font=("Segoe UI", 13),
                justify="left",
                anchor="w",
                wraplength=700
            ).pack(
                anchor="w",
                fill="x",
                padx=12,
                pady=(2, 10)
            )

        else:
            # Render assistant response as formatted HTML
            html_content = self._markdown_to_html(message)

            message_height = min(
                500,
                max(100, len(message) // 3 + 100)
            )

            html_frame = HtmlFrame(
                message_card,
                messages_enabled=False,
                horizontal_scrollbar="auto",
                vertical_scrollbar=False,
                height=message_height
            )

            html_frame.pack(
                fill="x",
                expand=True,
                padx=8,
                pady=(2, 10)
            )

            html_frame.load_html(html_content)

        # Scroll to latest message
        self.ai_chat_area.after(
            150,
            lambda: self.ai_chat_area._parent_canvas.yview_moveto(1.0)
        )

    # ---------- INPUT HANDLING ----------

    def _clear_ai_placeholder(self, event=None):
        if (
            self.ai_input.get("1.0", "end").strip()
            == "Type your message here..."
        ):
            self.ai_input.delete("1.0", "end")

    def _send_ai_message_event(self, event=None):
        self.send_ai_message()
        return "break"

    def send_ai_message(self):
        if (self.ai_waiting):
            return

        message = self.ai_input.get("1.0", "end").strip()

        if (
            (not message)
            or (message == "Type your message here...")
        ):
            return

        self.ai_input.delete("1.0", "end")

        self.ai_messages.append(("user", message))
        self._add_ai_message("user", message)

        self.last_failed_message = None
        self.ai_retry_button.configure(state="disabled")

        self._start_ai_request(message)

    # ---------- START AI REQUEST ----------

    def _start_ai_request(self, message):
        self.ai_waiting = True
        self.ai_request_id += 1

        request_id = self.ai_request_id

        self.ai_send_button.configure(state="disabled")
        self.ai_clear_button.configure(state="disabled")
        self.ai_retry_button.configure(state="disabled")

        self.ai_response_queue = queue.Queue()

        self._set_ai_loading()

        worker = threading.Thread(
            target=self._get_gemini_response,
            args=(message, request_id),
            daemon=True
        )

        worker.start()

        self.after(
            100,
            lambda: self._check_ai_response(request_id)
        )

    # ---------- LOADING INDICATOR ----------

    def _set_ai_loading(self):
        if (not self.ai_screen_active):
            return

        self.ai_status_label.configure(
            text="● Gemini is thinking...",
            text_color=CYAN
        )

        self._animate_ai_loading(0)

    def _animate_ai_loading(self, count):
        if (not self.ai_waiting):
            return

        if (not self.ai_screen_active):
            return

        dots = "." * ((count % 3) + 1)

        self.ai_status_label.configure(
            text=f"● Gemini is thinking{dots}",
            text_color=CYAN
        )

        self.after(
            450,
            lambda: self._animate_ai_loading(count + 1)
        )

    # ---------- GEMINI API REQUEST ----------

    def _get_gemini_response(self, message, request_id):
        try:
            api_key = os.getenv("GEMINI_API_KEY")

            if (not api_key):
                raise ValueError("GEMINI_API_KEY is missing.")

            # Keep the client alive for the application session.
            # Initialize it once before sending messages.
            if (self.ai_client is None):
                self.ai_client = genai.Client(api_key=api_key)

            if (self.ai_chat is None):
                self.ai_chat = self.ai_client.chats.create(
                    model=GEMINI_MODEL
                )

            for attempt in range(MAX_RETRIES + 1):
                try:
                    response = self.ai_chat.send_message(message)

                    answer = response.text

                    if (not answer):
                        answer = (
                            "Gemini returned an empty response. "
                            "Please try again."
                        )

                    self.ai_response_queue.put(
                        (request_id, "success", answer)
                    )

                    return

                except Exception as error:
                    error_text = str(error).upper()

                    temporary_error = (
                        ("503" in error_text)
                        or ("UNAVAILABLE" in error_text)
                        or ("429" in error_text)
                        or ("RESOURCE_EXHAUSTED" in error_text)
                    )

                    if (
                        temporary_error
                        and (attempt < MAX_RETRIES)
                    ):
                        time.sleep(2 ** (attempt + 1))
                        continue

                    raise error

        except Exception as error:
            print("Gemini API Error:", error)

            error_text = str(error).upper()

            if (
                ("503" in error_text)
                or ("UNAVAILABLE" in error_text)
            ):
                friendly_message = (
                    "Gemini is experiencing high demand.\n\n"
                    "Automatic retries were unsuccessful. "
                    "Please try again in a moment."
                )

            elif (
                ("429" in error_text)
                or ("RESOURCE_EXHAUSTED" in error_text)
            ):
                friendly_message = (
                    "Gemini has temporarily reached its request limit.\n\n"
                    "Please wait before trying again."
                )

            elif ("404" in error_text) or ("NOT_FOUND" in error_text):
                friendly_message = (
                    "The selected Gemini model is unavailable. "
                    "Please check the model configuration."
                )

            elif ("403" in error_text) or ("PERMISSION_DENIED" in error_text):
                friendly_message = (
                    "Gemini access was denied. Please check your API key "
                    "and API permissions."
                )

            elif ("GEMINI_API_KEY" in error_text):
                friendly_message = (
                    "Gemini API key is missing. "
                    "Please check your local .env configuration."
                )

            else:
                friendly_message = (
                    "I couldn't connect to Gemini right now.\n\n"
                    "Please check your internet connection and retry."
                )

            self.ai_response_queue.put(
                (request_id, "error", friendly_message)
            )

    # ---------- RESPONSE HANDLING ----------

    def _check_ai_response(self, request_id):
        if (request_id != self.ai_request_id):
            return

        try:
            result_id, result_type, result = (
                self.ai_response_queue.get_nowait()
            )

            if (result_id != request_id):
                return

            self.ai_waiting = False

            if (result_type == "success"):
                self.ai_messages.append(("assistant", result))
                self.last_failed_message = None

                if (self.ai_screen_active):
                    self._add_ai_message("assistant", result)

                    self.ai_status_label.configure(
                        text="● Connected to Gemini",
                        text_color=GREEN
                    )

                    self.ai_retry_button.configure(
                        state="disabled"
                    )

            else:
                self.last_failed_message = (
                    self.ai_messages[-1][1]
                    if (
                        self.ai_messages
                        and self.ai_messages[-1][0] == "user"
                    )
                    else None
                )

                self.ai_messages.append(("assistant", result))

                if (self.ai_screen_active):
                    self._add_ai_message("assistant", result)

                    self.ai_status_label.configure(
                        text="● Request failed",
                        text_color="#FF7777"
                    )

                    if (self.last_failed_message):
                        self.ai_retry_button.configure(
                            state="normal"
                        )

            if (self.ai_screen_active):
                self.ai_send_button.configure(state="normal")
                self.ai_clear_button.configure(state="normal")

        except queue.Empty:
            self.after(
                100,
                lambda: self._check_ai_response(request_id)
            )

    # ---------- MANUAL RETRY ----------

    def retry_ai_message(self):
        if (self.ai_waiting):
            return

        if (not self.last_failed_message):
            return

        message = self.last_failed_message

        # Remove the previous error message from chat history.
        if (
            self.ai_messages
            and self.ai_messages[-1][0] == "assistant"
        ):
            self.ai_messages.pop()

        # Remove the previous error card from the interface.
        if (self.ai_screen_active):
            children = self.ai_chat_area.winfo_children()

            if children:
                children[-1].destroy()

        self.last_failed_message = None

        self._start_ai_request(message)

    # ---------- CLEAR CONVERSATION ----------

    def clear_ai_chat(self):
        if (self.ai_waiting):
            return

        self.ai_messages = []
        self.ai_chat = None
        self.last_failed_message = None

        for widget in self.ai_chat_area.winfo_children():
            widget.destroy()

        self._add_ai_message(
            "assistant",
            "Chat cleared! I'm ready for a new conversation."
        )

        self.ai_retry_button.configure(
            state="disabled"
        )

        self.ai_status_label.configure(
            text="● Ready for a new conversation",
            text_color=GREEN
        )
