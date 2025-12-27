#!/usr/bin/env python3
"""Temel UI widget'ları - Yeniden kullanılabilir bileşenler"""

from typing import Optional

from PySide6.QtWidgets import (
    QPushButton, QFrame, QVBoxLayout, QLabel,
    QSizePolicy, QWidget, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPixmap

from app.config.theme import modern_theme
from app.ui.styles import Styles


class ModernButton(QPushButton):
    """Modern buton widget'ı
    
    Args:
        text: Buton metni
        variant: primary, success, danger, secondary, info
        size: sm, md, lg
        parent: Üst widget
    """

    def __init__(self, text="", variant="primary", size="md", parent=None):
        super().__init__(text, parent)
        self.variant = variant
        self.size = size

        # Boyut ayarları
        height_map = {
            "sm": modern_theme.BUTTON_HEIGHT_SM,
            "md": modern_theme.BUTTON_HEIGHT_MD,
            "lg": modern_theme.BUTTON_HEIGHT_LG
        }
        height = height_map.get(size, modern_theme.BUTTON_HEIGHT_MD)
        self.setMinimumHeight(height)
        self.setMinimumWidth(modern_theme.BUTTON_MIN_WIDTH)
        self.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Preferred)

        # Stil uygula
        self.setStyleSheet(Styles.button(variant))


class ModernCard(QFrame):
    """Modern kart widget'ı
    
    Args:
        title: Kart başlığı
        subtitle: Alt başlık
        parent: Üst widget
        show_frame: Kenarlık gösterilsin mi
        background_color: Özel arka plan rengi
    """

    def __init__(self, title="", subtitle="", parent=None, show_frame=True, background_color=None):
        super().__init__(parent)
        self.show_frame = show_frame
        self.setFrameShape(QFrame.StyledPanel if show_frame else QFrame.NoFrame)
        
        # Stil uygula
        if show_frame:
            if background_color:
                self.setStyleSheet(Styles.card(with_border=True, bg_transparent=False).replace(
                    modern_theme.CARD_BACKGROUND, background_color
                ))
            else:
                self.setStyleSheet(Styles.CARD)
        else:
            self.setStyleSheet(Styles.CARD_BORDERLESS)

        # Layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setObjectName("cardMainLayout")
        self.main_layout.setContentsMargins(
            modern_theme.CARD_PADDING, modern_theme.CARD_PADDING,
            modern_theme.CARD_PADDING, modern_theme.CARD_PADDING
        )
        self.main_layout.setSpacing(modern_theme.SPACING_MD)

        # Header
        if title or subtitle:
            header_layout = QVBoxLayout()
            header_layout.setObjectName("cardHeaderLayout")
            header_layout.setSpacing(modern_theme.SPACING_XS)

            if title:
                title_label = QLabel(title)
                title_font = QFont()
                title_font.setPointSize(16)
                title_font.setBold(True)
                title_label.setFont(title_font)
                title_label.setStyleSheet(Styles.LABEL_PRIMARY)
                header_layout.addWidget(title_label)

            if subtitle:
                subtitle_label = QLabel(subtitle)
                subtitle_label.setFont(QFont("", modern_theme.FONT_SIZE_BODY_SMALL))
                subtitle_label.setStyleSheet(Styles.LABEL_SECONDARY)
                header_layout.addWidget(subtitle_label)

            self.main_layout.addLayout(header_layout)
            self.main_layout.addSpacing(modern_theme.SPACING_MD)

        # Content area
        self.content_widget = QWidget()
        self.content_widget.setObjectName("cardContentWidget")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setObjectName("cardContentLayout")
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(modern_theme.SPACING_MD)
        self.main_layout.addWidget(self.content_widget)

    def get_content_layout(self):
        return self.content_layout


class ChoiceButton(QPushButton):
    """Seçim butonu - Radio button benzeri davranış"""

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.setMinimumHeight(modern_theme.BUTTON_HEIGHT_LG)
        self.setStyleSheet(Styles.CHOICE_BUTTON)


class ElidedLabel(QLabel):
    """Uzun metinleri ortadan kısaltarak gösteren etiket
    
    Args:
        text: Gösterilecek metin
        elide_mode: Qt.ElideLeft, Qt.ElideMiddle, Qt.ElideRight
        parent: Üst widget
    """
    
    # Debounce süresi (ms)
    _DEBOUNCE_MS = 50
    
    def __init__(self, text="", elide_mode=Qt.ElideMiddle, parent=None):
        super().__init__(parent)
        self._full_text = text
        self._elide_mode = elide_mode
        self._last_width = -1
        self.setTextFormat(Qt.PlainText)
        
        # Debounce timer
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self._update_elided_text)
        
        self._update_elided_text()
    
    def setText(self, text: str):
        self._full_text = text
        self._last_width = -1  # Force update
        self._update_elided_text()
    
    def text(self) -> str:
        return self._full_text
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Debounced update - sadece timer'ı başlat
        self._resize_timer.start(self._DEBOUNCE_MS)
    
    def _update_elided_text(self):
        available_width = self.width() - 4  # Küçük margin
        if available_width <= 0:
            available_width = 200  # Varsayılan
        
        # Width değişmediyse güncelleme yapma
        if available_width == self._last_width:
            return
        self._last_width = available_width
        
        metrics = self.fontMetrics()
        elided = metrics.elidedText(self._full_text, self._elide_mode, available_width)
        super().setText(elided)
        
        # Tooltip olarak tam metni göster
        if elided != self._full_text:
            self.setToolTip(self._full_text)
        else:
            self.setToolTip("")


class PreviewLabel(QLabel):
    """Önizleme görüntüsünü boyuta göre ölçekleyen etiket
    
    Performans için debounced resize kullanır:
    - Resize sırasında hızlı (FastTransformation) ölçekleme
    - Resize durduğunda kaliteli (SmoothTransformation) ölçekleme
    """

    # Debounce süresi (ms)
    _DEBOUNCE_MS = 100

    def __init__(self, placeholder_text="", parent=None):
        super().__init__(parent)
        self.placeholder_text = placeholder_text
        self._pixmap: Optional[QPixmap] = None
        self.setAlignment(Qt.AlignCenter)
        if placeholder_text:
            self.setText(placeholder_text)
        
        # Debounce timer
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self._on_resize_finished)

    def set_image_from_path(self, file_path: str) -> bool:
        from PySide6.QtGui import QImageReader
        
        reader = QImageReader(file_path)
        reader.setAutoTransform(True)
        
        # Format hint
        if file_path.lower().endswith(('.jpg', '.jpeg')):
            reader.setFormat(b'jpeg')
        elif file_path.lower().endswith('.png'):
            reader.setFormat(b'png')
             
        image = reader.read()
        
        if image.isNull():
            self.clear_image("Görsel yüklenemedi")
            return False
            
        self._pixmap = QPixmap.fromImage(image)
        self._update_scaled_pixmap(smooth=True)
        self.setText("")
        return True

    def clear_image(self, placeholder: str | None = None):
        self._pixmap = None
        self._resize_timer.stop()
        self.setPixmap(QPixmap())
        self.setText(placeholder or self.placeholder_text)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._pixmap is not None and not self._pixmap.isNull():
            # Önce hızlı ölçekleme yap (kasma olmadan)
            self._update_scaled_pixmap(smooth=False)
            # Timer'ı yeniden başlat - resize durduğunda kaliteli ölçekleme yapılacak
            self._resize_timer.start(self._DEBOUNCE_MS)

    def _on_resize_finished(self):
        """Resize durduğunda kaliteli ölçekleme yap"""
        if self._pixmap is not None and not self._pixmap.isNull():
            self._update_scaled_pixmap(smooth=True)

    def _update_scaled_pixmap(self, smooth: bool = True):
        if not self._pixmap:
            return
        if self.width() <= 0 or self.height() <= 0:
            return
        
        transform = Qt.SmoothTransformation if smooth else Qt.FastTransformation
        scaled = self._pixmap.scaled(
            self.size(),
            Qt.KeepAspectRatio,
            transform
        )
        self.setPixmap(scaled)


def show_styled_message(
    parent,
    title: str,
    text: str,
    icon: QMessageBox.Icon = QMessageBox.Information,
    buttons: QMessageBox.StandardButtons = QMessageBox.Ok,
):
    """Tema ile uyumlu mesaj kutusu gösterir"""
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(text)
    box.setIcon(icon)
    box.setStandardButtons(buttons)
    box.setStyleSheet(Styles.MESSAGE_BOX)
    return box.exec()
