
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette, QColor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class NexaDeskApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NexaDesk AI")
        self.resize(1100, 720)
        self.setMinimumSize(850, 560)

        # Detect whether the current Qt system palette is dark.
        window_color = QApplication.palette().color(
            QPalette.ColorRole.Window
        )
        self.is_dark = window_color.lightness() < 128

        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        # Main horizontal layout.
        root_layout = QHBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar.
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(18, 24, 18, 20)
        sidebar_layout.setSpacing(12)

        logo = QLabel("✦  NEXADESK")
        logo.setObjectName("Logo")
        sidebar_layout.addWidget(logo)

        subtitle = QLabel("AI WORKSPACE")
        subtitle.setObjectName("Subtitle")
        sidebar_layout.addWidget(subtitle)

        sidebar_layout.addSpacing(24)

        self.page_title = QLabel("Dashboard")
        self.page_title.setObjectName("PageTitle")

        self.nav_buttons = {}

        pages = [
            ("◈", "Dashboard"),
            ("✧", "AI Assistant"),
            ("▤", "Documents"),
            ("⌘", "Automation"),
            ("⚙", "Settings"),
        ]

        for symbol, page_name in pages:
            button = QPushButton(f"{symbol}   {page_name}")
            button.setObjectName("NavButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, name=page_name:
                self.change_page(name)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons[page_name] = button

        sidebar_layout.addStretch()

        version = QLabel("NEXADESK AI  •  v0.1.0")
        version.setObjectName("Version")
        sidebar_layout.addWidget(version)

        # Main content area.
        content = QWidget()
        content.setObjectName("Content")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(32, 28, 32, 28)
        content_layout.setSpacing(22)

        # Top header.
        header = QHBoxLayout()

        heading_area = QVBoxLayout()
        heading_area.setSpacing(5)

        self.page_title.setObjectName("PageTitle")
        heading_area.addWidget(self.page_title)

        self.page_description = QLabel(
            "Your intelligent productivity command center."
        )
        self.page_description.setObjectName("MutedText")
        heading_area.addWidget(self.page_description)

        header.addLayout(heading_area)
        header.addStretch()

        self.status_badge = QLabel("●  SYSTEM READY")
        self.status_badge.setObjectName("StatusBadge")
        header.addWidget(self.status_badge)

        content_layout.addLayout(header)

        # Welcome banner.
        banner = QFrame()
        banner.setObjectName("Banner")

        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(24, 22, 24, 22)
        banner_layout.setSpacing(10)

        banner_label = QLabel("YOUR WORKSPACE. REIMAGINED.")
        banner_label.setObjectName("BannerEyebrow")

        banner_title = QLabel("Welcome to NexaDesk AI")
        banner_title.setObjectName("BannerTitle")

        banner_description = QLabel(
            "Bring your tasks, documents and automation together "
            "in one intelligent workspace."
        )
        banner_description.setObjectName("BannerDescription")
        banner_description.setWordWrap(True)

        self.start_button = QPushButton("Explore Workspace  →")
        self.start_button.setObjectName("PrimaryButton")
        self.start_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.start_button.clicked.connect(self.explore_workspace)

        banner_layout.addWidget(banner_label)
        banner_layout.addWidget(banner_title)
        banner_layout.addWidget(banner_description)
        banner_layout.addSpacing(8)
        banner_layout.addWidget(self.start_button, 0, Qt.AlignmentFlag.AlignLeft)

        content_layout.addWidget(banner)

        # Dashboard section.
        section_title = QLabel("Workspace Overview")
        section_title.setObjectName("SectionTitle")
        content_layout.addWidget(section_title)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        self.create_card(
            cards_layout, "01", "AI ASSISTANT",
            "Ready to configure", "Intelligent assistance"
        )
        self.create_card(
            cards_layout, "02", "DOCUMENTS",
            "No documents yet", "Knowledge workspace"
        )
        self.create_card(
            cards_layout, "03", "AUTOMATION",
            "No workflows yet", "Safe task automation"
        )

        content_layout.addLayout(cards_layout)

        # Activity panel.
        activity_panel = QFrame()
        activity_panel.setObjectName("Panel")

        activity_layout = QVBoxLayout(activity_panel)
        activity_layout.setContentsMargins(20, 18, 20, 18)
        activity_layout.setSpacing(10)

        activity_title = QLabel("Recent Activity")
        activity_title.setObjectName("SectionTitle")

        self.activity_message = QLabel(
            "✦   Your workspace is ready. "
            "Your activity will appear here as you use the app."
        )
        self.activity_message.setObjectName("MutedText")
        self.activity_message.setWordWrap(True)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(self.activity_message)

        content_layout.addWidget(activity_panel)
        content_layout.addStretch()

        # Assemble the application.
        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(content, 1)

        central_widget = QWidget()
        central_widget.setLayout(root_layout)
        self.setCentralWidget(central_widget)

        self.change_page("Dashboard")

    def create_card(self, layout, number, title, value, description):
        card = QFrame()
        card.setObjectName("DashboardCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(10)

        number_label = QLabel(number)
        number_label.setObjectName("CardNumber")

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")

        value_label = QLabel(value)
        value_label.setObjectName("CardValue")
        value_label.setWordWrap(True)

        description_label = QLabel(description)
        description_label.setObjectName("MutedText")
        description_label.setWordWrap(True)

        card_layout.addWidget(number_label)
        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()
        card_layout.addWidget(description_label)

        layout.addWidget(card, 1)

    def change_page(self, page_name):
        self.page_title.setText(page_name)

        descriptions = {
            "Dashboard": "Your intelligent productivity command center.",
            "AI Assistant": "Your future space for AI-powered assistance.",
            "Documents": "Your future searchable document workspace.",
            "Automation": "Your future hub for safe, repeatable workflows.",
            "Settings": "Configure your NexaDesk experience.",
        }

        self.page_description.setText(descriptions[page_name])

        for name, button in self.nav_buttons.items():
            button.setChecked(name == page_name)

        self.activity_message.setText(
            f"✦   {page_name} selected. "
            "We will build this module in a future step."
        )

    def explore_workspace(self):
        self.change_page("AI Assistant")

    def apply_theme(self):
        if self.is_dark:
            colors = {
                "window": "#10131B",
                "sidebar": "#0B0E15",
                "panel": "#171C28",
                "card": "#1B2230",
                "border": "#2B3548",
                "text": "#F0F3FA",
                "muted": "#A0ABC0",
                "accent": "#8B7CFF",
                "accent_hover": "#A197FF",
                "selected": "#282442",
            }
        else:
            colors = {
                "window": "#F4F6FC",
                "sidebar": "#FFFFFF",
                "panel": "#FFFFFF",
                "card": "#FFFFFF",
                "border": "#E0E5F0",
                "text": "#182033",
                "muted": "#69758D",
                "accent": "#6652D9",
                "accent_hover": "#5140BD",
                "selected": "#EEEAFE",
            }

        self.setStyleSheet(f"""
            QMainWindow, QWidget#Content {{
                background-color: {colors['window']};
                color: {colors['text']};
                font-family: "Segoe UI";
                font-size: 10pt;
            }}

            QFrame#Sidebar {{
                background-color: {colors['sidebar']};
                border-right: 1px solid {colors['border']};
            }}

            QLabel#Logo {{
                color: {colors['accent']};
                font-size: 19px;
                font-weight: 800;
            }}

            QLabel#Subtitle, QLabel#Version {{
                color: {colors['muted']};
                font-size: 9px;
                font-weight: 600;
            }}

            QPushButton#NavButton {{
                background-color: transparent;
                color: {colors['muted']};
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 12px;
                text-align: left;
            }}

            QPushButton#NavButton:hover {{
                background-color: {colors['panel']};
                color: {colors['text']};
            }}

            QPushButton#NavButton:checked {{
                background-color: {colors['selected']};
                color: {colors['accent']};
                border: 1px solid {colors['border']};
                font-weight: 700;
            }}

            QLabel#PageTitle {{
                color: {colors['text']};
                font-size: 25px;
                font-weight: 750;
            }}

            QLabel#MutedText {{
                color: {colors['muted']};
                font-size: 10pt;
            }}

            QLabel#StatusBadge {{
                color: {colors['accent']};
                background-color: {colors['selected']};
                border: 1px solid {colors['border']};
                border-radius: 10px;
                padding: 9px 12px;
                font-size: 9px;
                font-weight: 700;
            }}

            QFrame#Banner {{
                background-color: {colors['panel']};
                border: 1px solid {colors['accent']};
                border-radius: 16px;
            }}

            QLabel#BannerEyebrow {{
                color: {colors['accent']};
                font-size: 9px;
                font-weight: 800;
                letter-spacing: 2px;
            }}

            QLabel#BannerTitle {{
                color: {colors['text']};
                font-size: 25px;
                font-weight: 800;
            }}

            QLabel#BannerDescription {{
                color: {colors['muted']};
                font-size: 11pt;
            }}

            QPushButton#PrimaryButton {{
                background-color: {colors['accent']};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 18px;
                font-weight: 700;
            }}

            QPushButton#PrimaryButton:hover {{
                background-color: {colors['accent_hover']};
            }}

            QLabel#SectionTitle {{
                color: {colors['text']};
                font-size: 15px;
                font-weight: 750;
            }}

            QFrame#DashboardCard, QFrame#Panel {{
                background-color: {colors['card']};
                border: 1px solid {colors['border']};
                border-radius: 12px;
            }}

            QLabel#CardNumber {{
                color: {colors['accent']};
                font-size: 12px;
                font-weight: 800;
            }}

            QLabel#CardTitle {{
                color: {colors['muted']};
                font-size: 9px;
                font-weight: 800;
            }}

            QLabel#CardValue {{
                color: {colors['text']};
                font-size: 14px;
                font-weight: 700;
            }}
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = NexaDeskApp()
    window.show()

    sys.exit(app.exec())
