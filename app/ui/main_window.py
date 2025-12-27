#!/usr/bin/env python3
"""Main Window - Ana uygulama penceresi"""

import webbrowser
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QButtonGroup, QFileDialog, QMessageBox,
    QSizePolicy, QGridLayout, QStackedWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QCloseEvent

from app.config import firebase_manager, modern_theme
from app.ui.styles import Styles
from app.ui.widgets import ModernButton, ModernCard, ChoiceButton, PreviewLabel, ElidedLabel, show_styled_message
from app.ui.components import HeaderWidget, CodeInputDialog, CreditCodeThread
from app.ui.batch_window import BatchProcessingPage
from app.services.photo_processor import PhotoProcessor, PhotoJob
from app.services.processing_workers import SinglePhotoWorker


class MainWindow(QMainWindow):
    """Ana uygulama penceresi"""
    
    close_signal = Signal()
    logout_signal = Signal()
    
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.user_credits = 0
        self.input_path: Optional[str] = None
        self.photo_type = "biyometrik"
        self.layout_type = "2li"
        self.photo_processor = PhotoProcessor()
        self.output_dir: Optional[Path] = None
        self.single_worker: Optional[SinglePhotoWorker] = None
        self._credit_code_thread: Optional[CreditCodeThread] = None
        self._is_logging_out = False
        
        self._load_user_credits()
        self._setup_ui()

    def _load_user_credits(self):
        try:
            self.user_credits = firebase_manager.get_user_credits(self.user.uid)
        except Exception:
            self.user_credits = 0

    def _setup_ui(self):
        self.setWindowTitle("BiyoVes")
        self.setMinimumSize(modern_theme.WINDOW_MIN_WIDTH, modern_theme.WINDOW_MIN_HEIGHT)
        
        # Ekran boyutuna göre başlangıç boyutu
        screen = self.screen().availableGeometry()
        ideal_w = max(modern_theme.WINDOW_MIN_WIDTH, int(screen.width() * 0.8))
        ideal_h = max(modern_theme.WINDOW_MIN_HEIGHT, int(screen.height() * 0.85))
        self.resize(min(ideal_w, screen.width() - 40), min(ideal_h, screen.height() - 60))
        
        self.setStyleSheet(f"background-color: {modern_theme.BACKGROUND};")
        self._center_window()
        
        # Central widget
        central_widget = QWidget()
        central_widget.setStyleSheet(f"background-color: {modern_theme.BACKGROUND};")
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Page stack
        self.page_stack = QStackedWidget()
        root_layout.addWidget(self.page_stack)

        # Main page
        self.main_page = self._build_main_page()
        self.page_stack.addWidget(self.main_page)

        # Batch page
        self.batch_page = BatchProcessingPage(
            self.user,
            self.photo_processor,
            credit_balance_getter=lambda: self.user_credits,
            parent=self,
        )
        self.batch_page.return_to_main.connect(self._return_to_main_page)
        self.batch_page.credits_updated.connect(self._on_batch_credits_updated)
        self.batch_page.set_credit_balance(self.user_credits)
        self.page_stack.addWidget(self.batch_page)

        self.page_stack.setCurrentWidget(self.main_page)

    def _center_window(self):
        screen = self.screen().availableGeometry()
        window = self.frameGeometry()
        window.moveCenter(screen.center())
        self.move(window.topLeft())

    def _build_main_page(self) -> QWidget:
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        # Header
        self._create_header(page_layout)

        # Scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet(Styles.SCROLL_AREA)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(
            modern_theme.SPACING_XL, 0,
            modern_theme.SPACING_XL, modern_theme.SPACING_XL
        )
        content_layout.setSpacing(0)

        self._create_content(content_layout)

        content_widget.setMaximumWidth(1200)
        scroll_area.setWidget(content_widget)
        scroll_area.setAlignment(Qt.AlignHCenter)
        page_layout.addWidget(scroll_area, 1)
        
        return page

    def _create_header(self, parent_layout):
        """Header oluşturur"""
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: transparent;")
        header_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)

        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(
            modern_theme.SPACING_XL, modern_theme.SPACING_XXL,
            modern_theme.SPACING_XL, modern_theme.SPACING_XL
        )
        header_layout.setSpacing(modern_theme.SPACING_MD)

        # Title
        title_label = QLabel("BiyoVes")
        title_font = QFont(modern_theme.FONT_FAMILY)
        title_font.setPointSize(modern_theme.FONT_SIZE_DISPLAY)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(Styles.LABEL_TITLE)
        header_layout.addWidget(title_label)
        
        # Welcome message
        username = self.user.email.split("@")[0].capitalize() if self.user.email else "Kullanıcı"
        welcome_text = f"Hoş geldin, {username}. {self.user_credits} Adet Hakkınız Kaldı."
        self.welcome_label = QLabel(welcome_text)
        welcome_font = QFont(modern_theme.FONT_FAMILY)
        welcome_font.setPointSize(modern_theme.FONT_SIZE_SUBHEADING)
        self.welcome_label.setFont(welcome_font)
        self.welcome_label.setAlignment(Qt.AlignCenter)
        self.welcome_label.setStyleSheet(Styles.LABEL_SECONDARY)
        header_layout.addWidget(self.welcome_label)
        
        # Buttons
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(modern_theme.SPACING_SM)
        button_layout.addStretch()
        
        buttons = [
            ("Hak Satın Al", self._open_shop, "success"),
            ("Kod Gir", self._show_code_dialog, "info"),
            ("Çoklu İşlem", self._open_multi_process, "secondary"),
            ("Çıkış", self._logout, "danger")
        ]
        
        for text, command, variant in buttons:
            btn = ModernButton(text, variant=variant, size="md")
            btn.clicked.connect(command)
            button_layout.addWidget(btn)
        
        button_layout.addStretch()
        header_layout.addWidget(button_container)
        
        parent_layout.addWidget(header_frame)
        self._update_credit_display()

    def _create_content(self, parent_layout):
        """İçerik panellerini oluşturur"""
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(modern_theme.SPACING_LG)

        self._create_left_panel(content_layout)
        self._create_right_panel(content_layout)

        parent_layout.addWidget(content_widget)

    def _create_left_panel(self, parent_layout):
        """Sol panel - Fotoğraf seçimi"""
        container = QFrame()
        container.setStyleSheet(Styles.PANEL)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(
            modern_theme.SPACING_LG, modern_theme.SPACING_LG,
            modern_theme.SPACING_LG, modern_theme.SPACING_LG
        )
        container_layout.setSpacing(modern_theme.SPACING_MD)

        left_card = ModernCard(
            title="Fotoğraf Seçimi",
            subtitle="İşlemek istediğiniz fotoğrafı seçin",
            show_frame=False
        )
        left_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        content_layout = left_card.get_content_layout()

        # Select button
        select_btn = ModernButton("Fotoğraf Seç", variant="primary", size="lg")
        select_btn.clicked.connect(self._select_file)
        content_layout.addWidget(select_btn)

        # File label
        self.file_label = ElidedLabel("Dosya seçilmedi")
        self.file_label.setFont(QFont("", modern_theme.FONT_SIZE_BODY_SMALL))
        self.file_label.setStyleSheet(Styles.LABEL_TERTIARY)
        content_layout.addWidget(self.file_label)
        
        content_layout.addSpacing(modern_theme.SPACING_LG)
        
        # Preview title
        preview_title = QLabel("Önizleme")
        preview_title_font = QFont(modern_theme.FONT_FAMILY)
        preview_title_font.setPointSize(modern_theme.FONT_SIZE_BODY)
        preview_title_font.setBold(True)
        preview_title.setFont(preview_title_font)
        preview_title.setStyleSheet(Styles.LABEL_SECONDARY)
        content_layout.addWidget(preview_title)
        
        # Preview area
        preview_frame = QFrame()
        preview_frame.setStyleSheet(Styles.PREVIEW_FRAME)
        preview_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        preview_frame.setMinimumHeight(220)
        
        preview_layout = QVBoxLayout(preview_frame)
        preview_layout.setContentsMargins(
            modern_theme.SPACING_MD, modern_theme.SPACING_MD,
            modern_theme.SPACING_MD, modern_theme.SPACING_MD
        )

        self.preview_label = PreviewLabel("Önizleme burada görünecek")
        self.preview_label.setMinimumHeight(200)
        preview_layout.addWidget(self.preview_label)
        
        content_layout.addWidget(preview_frame)
        
        container_layout.addWidget(left_card)
        parent_layout.addWidget(container, 1)

    def _create_right_panel(self, parent_layout):
        """Sağ panel - İşlem ayarları"""
        container = QFrame()
        container.setStyleSheet(Styles.PANEL)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(
            modern_theme.SPACING_LG, modern_theme.SPACING_LG,
            modern_theme.SPACING_LG, modern_theme.SPACING_LG
        )
        container_layout.setSpacing(modern_theme.SPACING_MD)

        right_card = ModernCard(
            title="İşlem Ayarları",
            subtitle="Fotoğraf tipi ve düzen seçeneklerini belirleyin",
            show_frame=False
        )
        right_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        content_layout = right_card.get_content_layout()

        # Output directory
        output_section = QWidget()
        output_layout = QHBoxLayout(output_section)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(modern_theme.SPACING_SM)

        self.output_dir_btn = ModernButton("Çıkış Klasörü Seç", variant="secondary", size="md")
        self.output_dir_btn.clicked.connect(self._select_output_dir)
        output_layout.addWidget(self.output_dir_btn)

        self.output_dir_label = ElidedLabel("Çıkış klasörü seçilmedi")
        self.output_dir_label.setStyleSheet(Styles.LABEL_TERTIARY)
        output_layout.addWidget(self.output_dir_label, 1)

        content_layout.addWidget(output_section)
        
        # Photo type selector
        self._create_photo_type_selector(content_layout)
        content_layout.addSpacing(modern_theme.SPACING_XL)
        
        # Layout selector
        self._create_layout_selector(content_layout)
        content_layout.addSpacing(modern_theme.SPACING_XL)
        
        # Process button
        button_text = "İşlemi Başlat" if self.user_credits > 0 else "Hak Yok"
        self.process_btn = ModernButton(button_text, variant="primary", size="lg")
        self.process_btn.clicked.connect(self._start_processing)
        content_layout.addWidget(self.process_btn)

        # Progress label
        self.single_progress_label = QLabel()
        self.single_progress_label.setAlignment(Qt.AlignCenter)
        self.single_progress_label.setStyleSheet(Styles.LABEL_SECONDARY)
        self.single_progress_label.setVisible(False)
        content_layout.addWidget(self.single_progress_label)
        
        # Push extra space to bottom
        content_layout.addStretch()

        container_layout.addWidget(right_card)
        parent_layout.addWidget(container, 1)
        self._update_process_button_state()

    def _create_photo_type_selector(self, parent_layout):
        """Fotoğraf tipi seçici"""
        section = QWidget()
        section_layout = QVBoxLayout(section)
        section_layout.setContentsMargins(0, 0, 0, 0)
        section_layout.setSpacing(modern_theme.SPACING_SM)

        title = QLabel("Fotoğraf Tipi")
        title.setFont(QFont(modern_theme.FONT_FAMILY, modern_theme.FONT_SIZE_BODY, QFont.Bold))
        title.setStyleSheet(Styles.LABEL_PRIMARY)
        section_layout.addWidget(title)

        self.photo_type_group = QButtonGroup(self)
        self.photo_type_group.setExclusive(True)

        photo_types = [
            ("Biyometrik 50x60 mm\n(Pasaport ve T.C. Kimlik Kartı için)", "biyometrik"),
            ("Vesikalık 45x60 mm\n(CV, Öğrenci Belgesi, Okul için)", "vesikalik"),
            ("ABD Vizesi 50x50 mm\n(Green Card ve ABD Vizesi için)", "abd_vizesi"),
            ("Schengen Vizesi 35x45 mm\n(Avrupa Ülkeleri Vizesi için)", "schengen")
        ]

        options_layout = QGridLayout()
        options_layout.setSpacing(modern_theme.SPACING_SM)
        options_layout.setColumnStretch(0, 1)
        options_layout.setColumnStretch(1, 1)

        for idx, (text, value) in enumerate(photo_types):
            option_btn = ChoiceButton(text)
            option_btn.setChecked(value == self.photo_type)
            self.photo_type_group.addButton(option_btn, idx)
            option_btn.toggled.connect(lambda checked, v=value: self._on_photo_type_changed(v) if checked else None)
            options_layout.addWidget(option_btn, idx // 2, idx % 2)

        section_layout.addLayout(options_layout)
        parent_layout.addWidget(section)

    def _create_layout_selector(self, parent_layout):
        """Sayfa düzeni seçici"""
        section = QWidget()
        section_layout = QVBoxLayout(section)
        section_layout.setContentsMargins(0, 0, 0, 0)
        section_layout.setSpacing(modern_theme.SPACING_SM)

        title = QLabel("Sayfa Düzeni")
        title.setFont(QFont(modern_theme.FONT_FAMILY, modern_theme.FONT_SIZE_BODY, QFont.Bold))
        title.setStyleSheet(Styles.LABEL_PRIMARY)
        section_layout.addWidget(title)

        self.layout_type_group = QButtonGroup(self)
        self.layout_type_group.setExclusive(True)

        layouts = [("2'li Düzen", "2li"), ("4'lü Düzen", "4lu")]

        options_layout = QGridLayout()
        options_layout.setSpacing(modern_theme.SPACING_SM)
        options_layout.setColumnStretch(0, 1)
        options_layout.setColumnStretch(1, 1)

        for idx, (text, value) in enumerate(layouts):
            option_btn = ChoiceButton(text)
            option_btn.setChecked(value == self.layout_type)
            self.layout_type_group.addButton(option_btn, idx)
            option_btn.toggled.connect(lambda checked, v=value: self._on_layout_type_changed(v) if checked else None)
            options_layout.addWidget(option_btn, 0, idx)

        section_layout.addLayout(options_layout)
        parent_layout.addWidget(section)

    # ═══════════════════════════════════════════════════════════
    # EVENT HANDLERS
    # ═══════════════════════════════════════════════════════════
    
    def _on_photo_type_changed(self, value):
        self.photo_type = value
    
    def _on_layout_type_changed(self, value):
        self.layout_type = value
    
    def _select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Fotoğraf Seç", "",
            "Resim Dosyaları (*.jpg *.jpeg *.png *.bmp);;Tüm Dosyalar (*)"
        )
        
        if file_path:
            self.input_path = file_path
            self.file_label.setText(f"Seçilen: {Path(file_path).name}")
            if not self.preview_label.set_image_from_path(file_path):
                show_styled_message(self, "Önizleme", "Seçtiğiniz fotoğraf yüklenemedi.", QMessageBox.Warning)
            self._update_process_button_state()

    def _select_output_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "Çıkış klasörü seç")
        if folder:
            self.output_dir = Path(folder)
            self.output_dir_label.setText(f"Çıkış: {self.output_dir.name}")
            self._update_process_button_state()

    def _open_shop(self):
        try:
            webbrowser.open(modern_theme.SHOP_URL)
        except Exception as e:
            show_styled_message(self, "Hata", f"Tarayıcı açılamadı: {e}", QMessageBox.Warning)

    def _show_code_dialog(self):
        if not getattr(self.user, "uid", None):
            show_styled_message(self, "Kod", "Kullanıcı bilgisi bulunamadı.", QMessageBox.Warning)
            return

        dialog = CodeInputDialog(self)

        def _on_success(credits_added: int):
            dialog.set_busy(False)
            dialog.accept()
            if credits_added:
                self.user_credits += credits_added
                self._update_credit_display()
            show_styled_message(
                self, "Hak Eklendi",
                f"Kod başarıyla kullanıldı!\n+{credits_added} hak eklendi.\nToplam hak: {self.user_credits}"
            )

        def _on_error(message: str):
            dialog.set_busy(False)
            dialog.set_status(message or "Kod doğrulanamadı", is_error=True)

        def _start_redeem():
            code = dialog.get_code().upper()
            if not code:
                dialog.set_status("Kod alanı boş bırakılamaz.", is_error=True)
                return
            if self._credit_code_thread and self._credit_code_thread.isRunning():
                return
            dialog.set_status("Kod doğrulanıyor...", is_error=False)
            dialog.set_busy(True)
            self._credit_code_thread = CreditCodeThread(code, self.user.uid)
            self._credit_code_thread.success.connect(_on_success)
            self._credit_code_thread.error.connect(_on_error)
            self._credit_code_thread.finished.connect(lambda: setattr(self, '_credit_code_thread', None))
            self._credit_code_thread.start()

        dialog.ok_btn.clicked.connect(_start_redeem)
        dialog.input_field.returnPressed.connect(_start_redeem)
        dialog.exec()

    def _open_multi_process(self):
        self.page_stack.setCurrentWidget(self.batch_page)

    def _return_to_main_page(self):
        self.page_stack.setCurrentWidget(self.main_page)

    def _logout(self):
        self._is_logging_out = True
        self.logout_signal.emit()

    def _start_processing(self):
        if not self.input_path:
            show_styled_message(self, "Uyarı", "Lütfen önce bir fotoğraf seçin.", QMessageBox.Warning)
            return
        
        if self.user_credits <= 0:
            show_styled_message(self, "Uyarı", "Yeterli hakkınız bulunmamaktadır.", QMessageBox.Warning)
            return

        if not self.output_dir:
            show_styled_message(self, "Çıkış Klasörü", "Lütfen bir çıkış klasörü seçin.", QMessageBox.Warning)
            return

        if self.single_worker and self.single_worker.isRunning():
            show_styled_message(self, "İşlem", "Devam eden bir işlem var.", QMessageBox.Warning)
            return

        job = PhotoJob(
            input_path=Path(self.input_path),
            photo_type=self.photo_type,
            layout_type=self.layout_type,
            output_path=self._build_single_output_path(Path(self.input_path))
        )

        self._set_single_controls_enabled(False)
        self.single_progress_label.setText("İşleniyor...")
        self.single_progress_label.setVisible(True)
        self._start_single_worker(job)

    def _build_single_output_path(self, input_path: Path) -> Path:
        assert self.output_dir is not None
        self.output_dir.mkdir(parents=True, exist_ok=True)
        return self.output_dir / f"{input_path.stem}_{self.photo_type}_{self.layout_type}.jpg"

    def _start_single_worker(self, job: PhotoJob):
        self.single_worker = SinglePhotoWorker(self.photo_processor, job, self.user.uid)
        self.single_worker.progress.connect(self._update_single_progress)
        self.single_worker.finished.connect(self._on_single_finished)
        self.single_worker.error.connect(self._on_single_error)
        self.single_worker.credit_error.connect(self._on_single_credit_error)
        self.single_worker.credit_updated.connect(self._on_credit_balance_updated)
        self.single_worker.finished.connect(self._reset_single_worker)
        self.single_worker.error.connect(lambda _: self._reset_single_worker())
        self.single_worker.start()

    def _update_single_progress(self, processed: int, total: int):
        self.single_progress_label.setText(f"{processed}/{total} işlendi")

    def _on_single_finished(self, result):
        self._set_single_controls_enabled(True)
        self.single_progress_label.setVisible(False)
        show_styled_message(
            self, "Başarılı",
            f"Fotoğraf işlendi!\nKaydedildi: {result.output_path.name}"
        )

    def _on_single_error(self, error_msg: str):
        self._set_single_controls_enabled(True)
        self.single_progress_label.setVisible(False)
        show_styled_message(self, "Hata", f"İşlem başarısız: {error_msg}", QMessageBox.Warning)

    def _on_single_credit_error(self, message: str):
        self._set_single_controls_enabled(True)
        self.single_progress_label.setVisible(False)
        show_styled_message(self, "Kredi Hatası", message or "Yetersiz kredi", QMessageBox.Warning)

    def _reset_single_worker(self):
        if self.single_worker:
            self.single_worker.deleteLater()
            self.single_worker = None

    def _set_single_controls_enabled(self, enabled: bool):
        self.process_btn.setEnabled(enabled)

    def _on_credit_balance_updated(self, new_credits: int):
        self.user_credits = new_credits
        self._update_credit_display()

    def _on_batch_credits_updated(self, new_credits: int):
        self.user_credits = new_credits
        self._update_credit_display()
        self.batch_page.set_credit_balance(new_credits)

    def _update_credit_display(self):
        username = self.user.email.split("@")[0].capitalize() if self.user.email else "Kullanıcı"
        if hasattr(self, 'welcome_label'):
            self.welcome_label.setText(f"Hoş geldin, {username}. {self.user_credits} Adet Hakkınız Kaldı.")
        self._update_process_button_state()
        if hasattr(self, 'batch_page'):
            self.batch_page.set_credit_balance(self.user_credits)

    def _update_process_button_state(self):
        if not hasattr(self, 'process_btn'):
            return
        can_process = bool(self.input_path and self.output_dir and self.user_credits > 0)
        self.process_btn.setEnabled(can_process)
        self.process_btn.setText("İşlemi Başlat" if self.user_credits > 0 else "Hak Yok")

    def closeEvent(self, event: QCloseEvent):
        if not self._is_logging_out:
            self.close_signal.emit()
        event.accept()
