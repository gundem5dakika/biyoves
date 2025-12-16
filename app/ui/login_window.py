#!/usr/bin/env python3
"""Login Window - Giriş, kayıt ve şifre sıfırlama ekranları"""

import re
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QGridLayout,
    QSpacerItem, QSizePolicy, QScrollArea
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QCloseEvent
from firebase_admin import auth as firebase_auth

from app.config import firebase_manager, modern_theme
from app.services import WorkerThread
from app.services.auth_service import AuthService
from app.services.email_service import email_sender
from app.ui.styles import Styles
from app.ui.widgets import show_styled_message


# Mod sabitleri
MODE_LOGIN = "login"
MODE_REGISTER = "register"
MODE_VERIFY = "verify"
MODE_RESET_PASSWORD = "reset_password"
MODE_RESET_CODE = "reset_code"
MODE_RESET_NEW_PASSWORD = "reset_new_password"


class LoginWindow(QWidget):
    """Modern ve sade giriş ekranı"""
    
    login_success = Signal(object)
    window_closed = Signal()

    # Validasyon sabitleri
    EMAIL_MAX_LENGTH = 254
    PASSWORD_MIN_LENGTH = 6
    PASSWORD_MAX_LENGTH = 128
    _EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    COMMON_PASSWORDS = {
        '123456', 'password', '123456789', '12345678', '12345',
        '1234567', '1234567890', 'qwerty', 'abc123', 'password123'
    }

    def __init__(self):
        super().__init__()
        self.current_mode = MODE_LOGIN
        self.pending_email: Optional[str] = None
        self.reset_code: Optional[str] = None
        self.current_user = None
        
        # Active threads
        self._active_thread: Optional[WorkerThread] = None
        
        self.setObjectName("loginWindow")
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("BiyoVes - Giriş")
        self.setMinimumSize(400, 500)
        self.resize(420, 600)
        self.setStyleSheet(f"background-color: {modern_theme.BACKGROUND_SECONDARY};")
        self._center_window()
        
        # Root layout
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet(Styles.SCROLL_AREA)
        
        # Content widget
        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(
            modern_theme.SPACING_XL, modern_theme.SPACING_XL,
            modern_theme.SPACING_XL, modern_theme.SPACING_XL
        )
        self.content_layout.setSpacing(modern_theme.SPACING_MD)
        
        # Header
        self._create_header()
        
        # Form card
        self._create_card()
        
        # Error area
        self._create_error_area()
        
        self.content_layout.addStretch(1)
        self.scroll_area.setWidget(self.content_widget)
        root_layout.addWidget(self.scroll_area)
        
        # Initial form
        self._create_login_form()

    def _create_header(self):
        """Header oluşturur"""
        header_layout = QVBoxLayout()
        header_layout.setSpacing(modern_theme.SPACING_XS)
        header_layout.setAlignment(Qt.AlignHCenter)
        
        # Title
        self.title = QLabel("BiyoVes")
        self.title.setFont(QFont(modern_theme.FONT_FAMILY, 28, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet(Styles.LABEL_TITLE)
        header_layout.addWidget(self.title)
        
        # Subtitle
        self.subtitle = QLabel("Hesabınıza giriş yapın")
        self.subtitle.setFont(QFont(modern_theme.FONT_FAMILY, 13))
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setStyleSheet(Styles.LABEL_SECONDARY)
        header_layout.addWidget(self.subtitle)
        
        self.content_layout.addLayout(header_layout)

    def _create_card(self):
        """Form kartı oluşturur"""
        self.card = QFrame()
        self.card.setStyleSheet(Styles.CARD)
        self.card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        
        self.card_layout = QGridLayout(self.card)
        self.card_layout.setVerticalSpacing(modern_theme.SPACING_XS)
        self.card_layout.setHorizontalSpacing(modern_theme.SPACING_MD)
        self.card_layout.setContentsMargins(
            modern_theme.CARD_PADDING, modern_theme.CARD_PADDING,
            modern_theme.CARD_PADDING, modern_theme.CARD_PADDING
        )
        self.card_layout.setColumnStretch(0, 1)
        
        self.content_layout.addWidget(self.card)

    def _create_error_area(self):
        """Hata mesajı alanı oluşturur"""
        self.error_label = QLabel()
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        self.error_label.setMinimumHeight(40)
        self._hide_error()
        
        self.content_layout.addWidget(self.error_label)

    def _center_window(self):
        screen = self.screen().availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(screen.center())
        self.move(frame.topLeft())

    def _clear_card(self):
        """Form kartını temizler"""
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ═══════════════════════════════════════════════════════════
    # FORM OLUŞTURMA
    # ═══════════════════════════════════════════════════════════

    def _create_form_field(self, row: int, label_text: str, placeholder: str, 
                           is_password: bool = False, attr_name: str = None) -> int:
        """Form alanı oluşturur, sonraki satır numarasını döndürür"""
        # Label
        label = QLabel(label_text)
        label.setStyleSheet(Styles.label(bold=True))
        label.setMinimumHeight(24)
        self.card_layout.addWidget(label, row, 0)
        
        # Entry
        entry = QLineEdit()
        entry.setPlaceholderText(placeholder)
        if is_password:
            entry.setEchoMode(QLineEdit.Password)
        entry.setMinimumHeight(42)
        entry.setStyleSheet(Styles.INPUT)
        self.card_layout.addWidget(entry, row + 1, 0)
        
        # Spacer
        spacer = QSpacerItem(20, modern_theme.SPACING_MD, QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.card_layout.addItem(spacer, row + 2, 0)
        
        if attr_name:
            setattr(self, attr_name, entry)
        
        return row + 3

    def _create_button(self, row: int, text: str, command, is_primary: bool = True) -> int:
        """Buton oluşturur, sonraki satır numarasını döndürür"""
        btn = QPushButton(text)
        btn.setMinimumHeight(48)
        btn.setStyleSheet(Styles.button("primary" if is_primary else "secondary"))
        btn.clicked.connect(command)
        self.card_layout.addWidget(btn, row, 0)
        
        spacer = QSpacerItem(20, modern_theme.SPACING_SM, QSizePolicy.Minimum, QSizePolicy.Fixed)
        self.card_layout.addItem(spacer, row + 1, 0)
        
        return row + 2

    def _create_login_form(self):
        """Giriş formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_LOGIN
        self.subtitle.setText("Hesabınıza giriş yapın")
        
        row = 0
        row = self._create_form_field(row, "E-posta", "ornek@email.com", False, "email_entry")
        row = self._create_form_field(row, "Şifre", "********", True, "password_entry")
        
        self.main_button = QPushButton("Giriş Yap")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._handle_main_action)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        row = self._create_button(row, "Şifremi Unuttum", self._show_forgot_password, False)
        self._create_button(row, "Hesabınız yok mu? Kayıt olun", self._toggle_mode, False)
        
        self.email_entry.returnPressed.connect(lambda: self.password_entry.setFocus())
        self.password_entry.returnPressed.connect(self._handle_main_action)

    def _create_register_form(self):
        """Kayıt formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_REGISTER
        self.subtitle.setText("Yeni hesap oluşturun")
        
        row = 0
        row = self._create_form_field(row, "E-posta", "ornek@email.com", False, "email_entry")
        row = self._create_form_field(row, "Şifre", "********", True, "password_entry")
        row = self._create_form_field(row, "Şifre Tekrar", "********", True, "password_confirm_entry")
        
        self.main_button = QPushButton("Kayıt Ol")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._handle_main_action)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        self._create_button(row, "Zaten hesabınız var mı? Giriş yapın", self._toggle_mode, False)
        
        self.email_entry.returnPressed.connect(lambda: self.password_entry.setFocus())
        self.password_entry.returnPressed.connect(lambda: self.password_confirm_entry.setFocus())
        self.password_confirm_entry.returnPressed.connect(self._handle_main_action)

    def _create_verification_form(self):
        """Email doğrulama formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_VERIFY
        self.subtitle.setText("E-posta doğrulama kodu girin")
        
        row = 0
        row = self._create_form_field(row, "Doğrulama Kodu", "6 haneli kodu girin", False, "code_entry")
        
        self.main_button = QPushButton("Doğrula")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._verify_code)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        row = self._create_button(row, "Kodu Yeniden Gönder", self._resend_code, False)
        self._create_button(row, "Geri Dön", self.reset_to_login_view, False)
        
        self.code_entry.returnPressed.connect(self._verify_code)

    def _create_forgot_password_form(self):
        """Şifre sıfırlama formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_RESET_PASSWORD
        self.subtitle.setText("Şifre sıfırlama")
        
        row = 0
        row = self._create_form_field(row, "E-posta Adresiniz", "ornek@email.com", False, "reset_email_entry")
        
        self.main_button = QPushButton("Sıfırlama Kodu Gönder")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._send_reset_code)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        self._create_button(row, "Geri Dön", self.reset_to_login_view, False)
        
        self.reset_email_entry.returnPressed.connect(self._send_reset_code)

    def _create_reset_code_form(self):
        """Şifre sıfırlama kodu formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_RESET_CODE
        self.subtitle.setText("Şifre sıfırlama kodu")
        
        row = 0
        row = self._create_form_field(row, "6 Haneli Kod", "123456", False, "reset_code_entry")
        
        self.main_button = QPushButton("Kodu Doğrula")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._verify_reset_code)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        row = self._create_button(row, "Kodu Yeniden Gönder", self._resend_reset_code, False)
        self._create_button(row, "Geri Dön", self.reset_to_login_view, False)
        
        self.reset_code_entry.returnPressed.connect(self._verify_reset_code)

    def _create_new_password_form(self):
        """Yeni şifre formunu oluşturur"""
        self._clear_card()
        self.current_mode = MODE_RESET_NEW_PASSWORD
        self.subtitle.setText("Yeni şifre belirleyin")
        
        row = 0
        row = self._create_form_field(row, "Yeni Şifre", "********", True, "new_password_entry")
        row = self._create_form_field(row, "Şifre Tekrar", "********", True, "new_password_confirm_entry")
        
        self.main_button = QPushButton("Şifreyi Sıfırla")
        self.main_button.setMinimumHeight(48)
        self.main_button.setStyleSheet(Styles.BUTTON_PRIMARY)
        self.main_button.clicked.connect(self._reset_password)
        self.card_layout.addWidget(self.main_button, row, 0)
        row += 1
        
        self._create_button(row, "Geri Dön", self.reset_to_login_view, False)
        
        self.new_password_entry.returnPressed.connect(lambda: self.new_password_confirm_entry.setFocus())
        self.new_password_confirm_entry.returnPressed.connect(self._reset_password)

    # ═══════════════════════════════════════════════════════════
    # VALIDASYON
    # ═══════════════════════════════════════════════════════════

    def _validate_email(self, email: str) -> bool:
        if not email or not isinstance(email, str):
            return False
        email = email.strip().lower()
        if not self._EMAIL_REGEX.match(email):
            return False
        if len(email) > self.EMAIL_MAX_LENGTH:
            return False
        dangerous_chars = {'<', '>', '"', "'", '&', ';', '(', ')', '`'}
        if any(char in email for char in dangerous_chars):
            return False
        return True

    def _validate_password(self, password: str) -> tuple[bool, str]:
        if not password:
            return False, "Şifre giriniz."
        if len(password) < self.PASSWORD_MIN_LENGTH:
            return False, f"Şifre en az {self.PASSWORD_MIN_LENGTH} karakter olmalı."
        if len(password) > self.PASSWORD_MAX_LENGTH:
            return False, "Şifre çok uzun."
        if password.strip() != password:
            return False, "Şifre başında/sonunda boşluk olamaz."
        if password.lower() in self.COMMON_PASSWORDS:
            return False, "Şifre çok basit. Başka seçin."
        return True, "Geçerli"

    # ═══════════════════════════════════════════════════════════
    # İŞLEMLER
    # ═══════════════════════════════════════════════════════════

    def _handle_main_action(self):
        if self.current_mode == MODE_LOGIN:
            self._login()
        elif self.current_mode == MODE_REGISTER:
            self._register()

    def _run_async(self, func, *args, on_success, on_error, button_text: str):
        """Async işlem çalıştırır"""
        if self._active_thread and self._active_thread.isRunning():
            return
            
        self.main_button.setEnabled(False)
        self.main_button.setText("İşleniyor...")
        self._hide_error()
        
        self._active_thread = WorkerThread(func, *args)
        self._active_thread.success.connect(lambda r: self._on_async_success(r, on_success, button_text))
        self._active_thread.error.connect(lambda e: self._on_async_error(e, on_error, button_text))
        self._active_thread.finished.connect(lambda: setattr(self, '_active_thread', None))
        self._active_thread.start()

    def _on_async_success(self, result, callback, button_text: str):
        self.main_button.setEnabled(True)
        self.main_button.setText(button_text)
        callback(result)

    def _on_async_error(self, error_msg: str, callback, button_text: str):
        self.main_button.setEnabled(True)
        self.main_button.setText(button_text)
        callback(error_msg)

    def _login(self):
        email = self.email_entry.text().strip()
        password = self.password_entry.text()
        
        if not email or not password:
            self._show_error("Lütfen tüm alanları doldurun.")
            return
        if not self._validate_email(email):
            self._show_error("Geçerli bir e-posta girin.")
            return
        
        def on_success(user):
            self.login_success.emit(user)
        
        def on_error(msg):
            if msg == "EMAIL_NOT_VERIFIED":
                self.pending_email = email
                try:
                    self.current_user = firebase_auth.get_user_by_email(email)
                    self._create_verification_form()
                    self._resend_code()
                except Exception:
                    self._show_error("Kullanıcı bilgisi alınamadı")
            else:
                self._show_error(msg)
        
        self._run_async(
            firebase_manager.sign_in_user, email, password,
            on_success=on_success,
            on_error=on_error,
            button_text="Giriş Yap"
        )

    def _register(self):
        email = self.email_entry.text().strip()
        password = self.password_entry.text()
        password_confirm = self.password_confirm_entry.text()
        
        if not email or not password or not password_confirm:
            self._show_error("Tüm alanları doldurun")
            return
        if not self._validate_email(email):
            self._show_error("Geçerli bir e-posta girin.")
            return
        is_valid, msg = self._validate_password(password)
        if not is_valid:
            self._show_error(msg)
            return
        if password != password_confirm:
            self._show_error("Şifreler uyuşmuyor.")
            return
        
        def on_success(user):
            self.current_user = user
            self.pending_email = user.email
            try:
                code, _ = firebase_manager.create_verification_code(user.uid, user.email)
                email_sender.send_verification_email(user.email, code)
            except Exception:
                pass
            self._create_verification_form()
        
        def on_error(msg):
            self._show_error(msg)
        
        self._run_async(
            firebase_manager.create_user, email, password,
            on_success=on_success,
            on_error=on_error,
            button_text="Kayıt Ol"
        )

    def _verify_code(self):
        code = self.code_entry.text().strip()
        if not code:
            self._show_error("Lütfen doğrulama kodunu girin")
            return
        
        def on_success(_):
            try:
                user = firebase_auth.get_user_by_email(self.pending_email)
                self.login_success.emit(user)
            except Exception:
                self._show_error("Kullanıcı bilgisi alınamadı")
        
        self._run_async(
            AuthService.verify_code, code, self.pending_email,
            on_success=on_success,
            on_error=self._show_error,
            button_text="Doğrula"
        )

    def _resend_code(self):
        if not self.pending_email or not self.current_user:
            self._show_error("Kullanıcı bilgisi bulunamadı!")
            return
        
        def on_success(_):
            show_styled_message(self, "Başarılı", "Doğrulama kodu yeniden gönderildi!")
        
        self._run_async(
            AuthService.resend_verification_code, self.current_user.uid, self.pending_email,
            on_success=on_success,
            on_error=lambda msg: self._show_error(f"Kod gönderilemedi: {msg}"),
            button_text="Doğrula"
        )

    def _show_forgot_password(self):
        self._create_forgot_password_form()

    def _send_reset_code(self):
        email = self.reset_email_entry.text().strip()
        if not email:
            self._show_error("Lütfen email adresinizi girin")
            return
        if not self._validate_email(email):
            self._show_error("Geçerli bir email adresi girin")
            return
        
        def on_success(_):
            self.pending_email = email
            self._create_reset_code_form()
        
        self._run_async(
            AuthService.send_reset_code, email,
            on_success=on_success,
            on_error=self._show_error,
            button_text="Sıfırlama Kodu Gönder"
        )

    def _verify_reset_code(self):
        code = self.reset_code_entry.text().strip()
        if not code:
            self._show_error("Lütfen kodu girin")
            return
        
        def on_success(_):
            self.reset_code = code
            self._create_new_password_form()
        
        self._run_async(
            AuthService.verify_reset_code, code, self.pending_email,
            on_success=on_success,
            on_error=self._show_error,
            button_text="Kodu Doğrula"
        )

    def _resend_reset_code(self):
        if not self.pending_email:
            self._show_error("Email bilgisi bulunamadı!")
            return
        
        def on_success(_):
            show_styled_message(self, "Başarılı", "Şifre sıfırlama kodu yeniden gönderildi!")
        
        self._run_async(
            AuthService.send_reset_code, self.pending_email,
            on_success=on_success,
            on_error=lambda msg: self._show_error(f"Kod gönderilemedi: {msg}"),
            button_text="Kodu Doğrula"
        )

    def _reset_password(self):
        new_password = self.new_password_entry.text()
        confirm_password = self.new_password_confirm_entry.text()
        
        if not new_password or not confirm_password:
            self._show_error("Tüm alanları doldurun")
            return
        is_valid, msg = self._validate_password(new_password)
        if not is_valid:
            self._show_error(msg)
            return
        if new_password != confirm_password:
            self._show_error("Şifreler eşleşmiyor")
            return
        
        def on_success(_):
            show_styled_message(
                self, "Başarılı",
                "Şifreniz başarıyla sıfırlandı! Yeni şifrenizle giriş yapabilirsiniz."
            )
            self.reset_to_login_view()
        
        self._run_async(
            AuthService.reset_password, self.pending_email, new_password, self.reset_code,
            on_success=on_success,
            on_error=self._show_error,
            button_text="Şifreyi Sıfırla"
        )

    def _toggle_mode(self):
        if self.current_mode == MODE_LOGIN:
            self._create_register_form()
        else:
            self._create_login_form()

    def reset_to_login_view(self):
        self.current_mode = MODE_LOGIN
        self.pending_email = None
        self.reset_code = None
        self.current_user = None
        self._create_login_form()

    # ═══════════════════════════════════════════════════════════
    # UI YARDIMCILARI
    # ═══════════════════════════════════════════════════════════

    def _show_error(self, msg: str):
        self.error_label.setText(msg)
        self.error_label.setStyleSheet(Styles.ERROR_MESSAGE)
        self.error_label.show()
    
    def _hide_error(self):
        self.error_label.clear()
        self.error_label.hide()
    
    def _cleanup_threads(self):
        if self._active_thread and self._active_thread.isRunning():
            self._active_thread.terminate()
            self._active_thread.wait(1000)
    
    def closeEvent(self, event: QCloseEvent):
        self._cleanup_threads()
        self.window_closed.emit()
        event.accept()
