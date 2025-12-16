#!/usr/bin/env python3
"""Ortak Header bileşeni - Tüm sayfalarda kullanılır"""

from typing import List, Tuple, Callable, Optional

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from app.config.theme import modern_theme
from app.ui.widgets import ModernButton


class HeaderWidget(QFrame):
    """Uygulama genelinde kullanılan ortak header bileşeni
    
    Args:
        title: Ana başlık (örn: "BiyoVes")
        subtitle: Alt başlık veya karşılama mesajı
        buttons: [(text, callback, variant), ...] formatında buton listesi
        parent: Üst widget
    """
    
    def __init__(
        self,
        title: str = "BiyoVes",
        subtitle: str = "",
        buttons: Optional[List[Tuple[str, Callable, str]]] = None,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self.buttons = buttons or []
        self._button_widgets: List[ModernButton] = []
        
        self.setObjectName("headerFrame")
        self.setStyleSheet("background-color: transparent;")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        
        self._setup_ui(title, subtitle)
    
    def _setup_ui(self, title: str, subtitle: str):
        """Header UI'ını oluşturur"""
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(
            modern_theme.SPACING_XL,
            modern_theme.SPACING_XXL,
            modern_theme.SPACING_XL,
            modern_theme.SPACING_XL
        )
        self.layout.setSpacing(modern_theme.SPACING_MD)
        self.layout.setObjectName("headerLayout")
        
        # Başlık
        self.title_label = QLabel(title)
        self.title_label.setObjectName("titleLabel")
        title_font = QFont(modern_theme.FONT_FAMILY)
        title_font.setPointSize(modern_theme.FONT_SIZE_DISPLAY)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet(f"color: {modern_theme.PRIMARY};")
        self.layout.addWidget(self.title_label)
        
        # Alt başlık
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("subtitleLabel")
        subtitle_font = QFont(modern_theme.FONT_FAMILY)
        subtitle_font.setPointSize(modern_theme.FONT_SIZE_SUBHEADING)
        self.subtitle_label.setFont(subtitle_font)
        self.subtitle_label.setAlignment(Qt.AlignCenter)
        self.subtitle_label.setStyleSheet(f"color: {modern_theme.TEXT_SECONDARY};")
        self.layout.addWidget(self.subtitle_label)
        
        # Butonlar
        if self.buttons:
            self._create_buttons()
    
    def _create_buttons(self):
        """Buton satırını oluşturur"""
        button_container = QWidget()
        button_container.setObjectName("headerButtonContainer")
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(modern_theme.SPACING_SM)
        button_layout.addStretch()
        
        for text, callback, variant in self.buttons:
            btn = ModernButton(text, variant=variant, size="md")
            btn.setObjectName(f"headerButton_{variant}")
            btn.clicked.connect(callback)
            button_layout.addWidget(btn)
            self._button_widgets.append(btn)
        
        button_layout.addStretch()
        self.layout.addWidget(button_container)
    
    def set_subtitle(self, text: str):
        """Alt başlığı günceller"""
        self.subtitle_label.setText(text)
    
    def update_scale(self, scale: float):
        """Responsive ölçekleme uygular"""
        top_m = int(modern_theme.SPACING_XXL * scale)
        bottom_m = int(modern_theme.SPACING_XL * scale)
        side_m = int(modern_theme.SPACING_XL * scale)
        spacing = int(modern_theme.SPACING_MD * scale)
        
        self.layout.setContentsMargins(side_m, top_m, side_m, bottom_m)
        self.layout.setSpacing(spacing)
