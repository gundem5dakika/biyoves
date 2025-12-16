#!/usr/bin/env python3
"""Merkezi CSS stilleri - Tüm UI bileşenlerinde kullanılır"""

from app.config.theme import modern_theme


class Styles:
    """Uygulama genelinde kullanılan CSS stilleri"""
    
    # ═══════════════════════════════════════════════════════════
    # FRAME / KART STİLLERİ
    # ═══════════════════════════════════════════════════════════
    
    @staticmethod
    def card(with_border=True, bg_transparent=False):
        """Kart stili"""
        bg = "transparent" if bg_transparent else modern_theme.CARD_BACKGROUND
        border = f"border: 1px solid {modern_theme.BORDER_LIGHT};" if with_border else "border: none;"
        return f"""
            QFrame {{
                background-color: {bg};
                {border}
                border-radius: {modern_theme.RADIUS_LG}px;
            }}
        """
    
    CARD = f"""
        QFrame {{
            background-color: {modern_theme.CARD_BACKGROUND};
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_LG}px;
        }}
    """
    
    CARD_BORDERLESS = f"""
        QFrame {{
            background-color: transparent;
            border: none;
        }}
    """
    
    PANEL = f"""
        QFrame {{
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_LG}px;
            background-color: transparent;
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # BUTON STİLLERİ
    # ═══════════════════════════════════════════════════════════
    
    @staticmethod
    def button(variant="primary", radius=None):
        """Buton stili oluşturur"""
        variants = {
            "primary": {
                "bg": modern_theme.PRIMARY,
                "hover": modern_theme.PRIMARY_HOVER,
                "text": "#ffffff"
            },
            "success": {
                "bg": modern_theme.SUCCESS,
                "hover": modern_theme.SUCCESS_HOVER,
                "text": "#ffffff"
            },
            "danger": {
                "bg": modern_theme.DANGER,
                "hover": modern_theme.DANGER_HOVER,
                "text": "#ffffff"
            },
            "secondary": {
                "bg": modern_theme.BACKGROUND_SECONDARY,
                "hover": modern_theme.BORDER_LIGHT,
                "text": modern_theme.TEXT_PRIMARY,
                "border": modern_theme.BORDER
            },
            "info": {
                "bg": modern_theme.INFO,
                "hover": modern_theme.PRIMARY_HOVER,
                "text": "#ffffff"
            }
        }
        
        v = variants.get(variant, variants["primary"])
        r = radius or modern_theme.RADIUS_MD
        border = f"border: 1px solid {v.get('border', v['bg'])};" if variant == "secondary" else "border: none;"
        
        return f"""
            QPushButton {{
                background-color: {v['bg']};
                color: {v['text']};
                {border}
                border-radius: {r}px;
                font-size: {modern_theme.FONT_SIZE_BODY}px;
                font-weight: 500;
                padding: 0 {modern_theme.SPACING_LG}px;
            }}
            QPushButton:hover {{
                background-color: {v['hover']};
            }}
            QPushButton:pressed {{
                background-color: {v['hover']};
            }}
            QPushButton:disabled {{
                background-color: #e0e0e0;
                color: #9e9e9e;
            }}
        """
    
    # Ön-tanımlı buton stilleri
    BUTTON_PRIMARY = button.__func__(None, "primary")
    BUTTON_SUCCESS = button.__func__(None, "success")
    BUTTON_DANGER = button.__func__(None, "danger")
    BUTTON_SECONDARY = button.__func__(None, "secondary")
    BUTTON_INFO = button.__func__(None, "info")
    
    # ═══════════════════════════════════════════════════════════
    # INPUT STİLLERİ
    # ═══════════════════════════════════════════════════════════
    
    INPUT = f"""
        QLineEdit {{
            border: none;
            outline: none;
            border-radius: 6px;
            padding: 0 14px;
            font-size: {modern_theme.FONT_SIZE_BODY}px;
            color: {modern_theme.TEXT_PRIMARY};
            background-color: {modern_theme.BACKGROUND_TERTIARY};
        }}
        QLineEdit:focus {{
            border: none;
            outline: none;
            background-color: #f0f0f0;
        }}
    """
    
    INPUT_WITH_BORDER = f"""
        QLineEdit {{
            background-color: {modern_theme.BACKGROUND_SECONDARY};
            color: {modern_theme.TEXT_PRIMARY};
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_MD}px;
            padding: 8px 12px;
            font-size: {modern_theme.FONT_SIZE_BODY}px;
        }}
        QLineEdit:focus {{
            border: 1px solid {modern_theme.PRIMARY};
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # COMBOBOX STİLLERİ
    # ═══════════════════════════════════════════════════════════
    
    COMBOBOX = f"""
        QComboBox {{
            background-color: {modern_theme.BACKGROUND};
            color: {modern_theme.TEXT_PRIMARY};
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_MD}px;
            padding: 4px 32px 4px 10px;
        }}
        QComboBox::drop-down {{
            border: none;
        }}
        QComboBox QAbstractItemView {{
            background-color: {modern_theme.BACKGROUND_SECONDARY};
            color: {modern_theme.TEXT_PRIMARY};
            selection-background-color: {modern_theme.PRIMARY};
            selection-color: #ffffff;
            border: 1px solid {modern_theme.BORDER_LIGHT};
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # ÖNİZLEME ALANI
    # ═══════════════════════════════════════════════════════════
    
    PREVIEW_FRAME = f"""
        QFrame {{
            background-color: {modern_theme.BACKGROUND_SECONDARY};
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_MD}px;
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # SEÇİM BUTONU (ChoiceButton)
    # ═══════════════════════════════════════════════════════════
    
    CHOICE_BUTTON = f"""
        QPushButton {{
            background-color: {modern_theme.BACKGROUND_SECONDARY};
            color: {modern_theme.TEXT_PRIMARY};
            border: 1px solid {modern_theme.BORDER_LIGHT};
            border-radius: {modern_theme.RADIUS_MD}px;
            text-align: left;
            padding: {modern_theme.SPACING_SM}px {modern_theme.SPACING_MD}px;
            font-size: {modern_theme.FONT_SIZE_BODY_SMALL}px;
        }}
        QPushButton:hover {{
            background-color: {modern_theme.CARD_BACKGROUND};
        }}
        QPushButton:checked {{
            border: 2px solid {modern_theme.PRIMARY};
            background-color: {modern_theme.BACKGROUND};
            font-weight: 600;
        }}
        QPushButton:disabled {{
            color: {modern_theme.TEXT_TERTIARY};
            border-color: {modern_theme.BORDER_LIGHT};
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # HATA MESAJI
    # ═══════════════════════════════════════════════════════════
    
    ERROR_MESSAGE = f"""
        color: {modern_theme.DANGER};
        font-size: 13px;
        background-color: #fdecea;
        padding: 10px;
        border-radius: {modern_theme.RADIUS_MD}px;
    """
    
    # ═══════════════════════════════════════════════════════════
    # MESAJ KUTUSU (MessageBox)
    # ═══════════════════════════════════════════════════════════
    
    MESSAGE_BOX = f"""
        QMessageBox {{
            background-color: {modern_theme.BACKGROUND};
            color: {modern_theme.TEXT_PRIMARY};
        }}
        QLabel {{
            color: {modern_theme.TEXT_PRIMARY};
            font-size: {modern_theme.FONT_SIZE_BODY}px;
        }}
        QPushButton {{
            background-color: {modern_theme.PRIMARY};
            color: #ffffff;
            border: none;
            border-radius: {modern_theme.RADIUS_MD}px;
            padding: 6px 16px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: {modern_theme.PRIMARY_HOVER};
        }}
        QPushButton:disabled {{
            background-color: #d0d0d0;
            color: {modern_theme.TEXT_SECONDARY};
        }}
    """
    
    # ═══════════════════════════════════════════════════════════
    # SCROLLAREA
    # ═══════════════════════════════════════════════════════════
    
    SCROLL_AREA = "border: none; background-color: transparent;"
    
    # ═══════════════════════════════════════════════════════════
    # LABEL STİLLERİ  
    # ═══════════════════════════════════════════════════════════
    
    @staticmethod
    def label(color=None, size=None, bold=False):
        """Label stili oluşturur"""
        c = color or modern_theme.TEXT_PRIMARY
        s = size or modern_theme.FONT_SIZE_BODY
        weight = "font-weight: 600;" if bold else ""
        return f"color: {c}; font-size: {s}px; {weight}"
    
    LABEL_PRIMARY = f"color: {modern_theme.TEXT_PRIMARY};"
    LABEL_SECONDARY = f"color: {modern_theme.TEXT_SECONDARY};"
    LABEL_TERTIARY = f"color: {modern_theme.TEXT_TERTIARY};"
    LABEL_TITLE = f"color: {modern_theme.PRIMARY};"
