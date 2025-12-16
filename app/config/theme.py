#!/usr/bin/env python3
"""UI Tema tanımları - Renkler, fontlar, boyutlar"""

import os


class ModernTheme:
    """Uygulama genelinde kullanılan tema sabitleri"""
    
    # ═══════════════════════════════════════════════════════════
    # RENKLER
    # ═══════════════════════════════════════════════════════════
    PRIMARY = "#1a73e8"
    PRIMARY_HOVER = "#1765cc"
    SUCCESS = "#34a853"
    SUCCESS_HOVER = "#2d8e47"
    DANGER = "#ea4335"
    DANGER_HOVER = "#c5221f"
    WARNING = "#fbbc04"
    INFO = "#4285f4"
    
    BACKGROUND = "#ffffff"
    BACKGROUND_SECONDARY = "#f8f9fa"
    BACKGROUND_TERTIARY = "#f5f5f5"
    
    TEXT_PRIMARY = "#202124"
    TEXT_SECONDARY = "#5f6368"
    TEXT_TERTIARY = "#80868b"
    
    BORDER = "#dadce0"
    BORDER_LIGHT = "#e8eaed"

    # ═══════════════════════════════════════════════════════════
    # FONT AYARLARI
    # ═══════════════════════════════════════════════════════════
    FONT_FAMILY = "Segoe UI" if os.name == "nt" else "Helvetica Neue"
    FONT_SIZE_DISPLAY = 36
    FONT_SIZE_SUBHEADING = 18
    FONT_SIZE_BODY = 14
    FONT_SIZE_BODY_SMALL = 13

    # ═══════════════════════════════════════════════════════════
    # SPACING (Boşluklar)
    # ═══════════════════════════════════════════════════════════
    SPACING_XS = 4
    SPACING_SM = 8
    SPACING_MD = 16
    SPACING_LG = 24
    SPACING_XL = 32
    SPACING_XXL = 48

    # ═══════════════════════════════════════════════════════════
    # BORDER RADIUS
    # ═══════════════════════════════════════════════════════════
    RADIUS_MD = 8
    RADIUS_LG = 12

    # ═══════════════════════════════════════════════════════════
    # BUTON AYARLARI
    # ═══════════════════════════════════════════════════════════
    BUTTON_HEIGHT_SM = 32
    BUTTON_HEIGHT_MD = 40
    BUTTON_HEIGHT_LG = 48
    BUTTON_MIN_WIDTH = 120

    # ═══════════════════════════════════════════════════════════
    # KART AYARLARI
    # ═══════════════════════════════════════════════════════════
    CARD_PADDING = 24
    CARD_BORDER_WIDTH = 1
    CARD_BORDER_COLOR = BORDER_LIGHT
    CARD_BACKGROUND = BACKGROUND

    # ═══════════════════════════════════════════════════════════
    # PENCERE AYARLARI
    # ═══════════════════════════════════════════════════════════
    WINDOW_MIN_WIDTH = 600
    WINDOW_MIN_HEIGHT = 400
    
    # ═══════════════════════════════════════════════════════════
    # DIŞ BAĞLANTILAR
    # ═══════════════════════════════════════════════════════════
    SHOP_URL = "https://biyoves.com.tr"


# Singleton instance
modern_theme = ModernTheme()
