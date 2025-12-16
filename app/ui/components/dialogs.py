#!/usr/bin/env python3
"""Ortak Dialog bileşenleri"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit
)
from PySide6.QtCore import QThread, Signal

from app.config.theme import modern_theme
from app.config.firebase import firebase_manager
from app.ui.widgets import ModernButton
from app.ui.styles import Styles


class CodeInputDialog(QDialog):
    """Kod girişi için özel dialog"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kod Gir")
        self.setModal(True)
        self.setMinimumWidth(360)
        
        self._setup_ui()
        self.setStyleSheet(f"background-color: {modern_theme.BACKGROUND};")

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Label
        label = QLabel("Lütfen kodunuzu girin:")
        label.setStyleSheet(Styles.label())
        layout.addWidget(label)

        # Input
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Kod")
        self.input_field.setStyleSheet(Styles.INPUT_WITH_BORDER)
        layout.addWidget(self.input_field)

        # Butonlar
        button_row = QHBoxLayout()
        button_row.setSpacing(modern_theme.SPACING_SM)
        button_row.addStretch()

        self.cancel_btn = ModernButton("İptal", variant="secondary", size="sm")
        self.cancel_btn.setMinimumWidth(100)
        self.cancel_btn.clicked.connect(self.reject)
        button_row.addWidget(self.cancel_btn)

        self.ok_btn = ModernButton("Onayla", variant="primary", size="sm")
        self.ok_btn.setMinimumWidth(120)
        button_row.addWidget(self.ok_btn)

        button_row.addStretch()
        layout.addLayout(button_row)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet(Styles.LABEL_SECONDARY)
        self.status_label.setVisible(False)
        layout.addWidget(self.status_label)

    def get_code(self) -> str:
        return self.input_field.text().strip()

    def set_status(self, message: str, *, is_error: bool = False):
        if not message:
            self.status_label.setVisible(False)
            return
        color = modern_theme.DANGER if is_error else modern_theme.TEXT_SECONDARY
        self.status_label.setStyleSheet(f"color: {color};")
        self.status_label.setText(message)
        self.status_label.setVisible(True)

    def set_busy(self, busy: bool):
        self.input_field.setEnabled(not busy)
        self.ok_btn.setEnabled(not busy)
        self.cancel_btn.setEnabled(not busy)


class CreditCodeThread(QThread):
    """Kredi kodu doğrulama için arka plan thread'i"""
    
    success = Signal(int)
    error = Signal(str)

    def __init__(self, code: str, user_id: str):
        super().__init__()
        self.code = code.strip().upper()
        self.user_id = user_id

    def run(self):
        try:
            success, message, credits_added = firebase_manager.verify_credit_code(
                self.code, self.user_id
            )
            if success:
                self.success.emit(credits_added)
            else:
                self.error.emit(message or "Kod kullanılmadı")
        except Exception as exc:
            self.error.emit(str(exc))
