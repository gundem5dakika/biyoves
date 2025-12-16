#!/usr/bin/env python3
"""Config modülü - Uygulama yapılandırmaları"""

from app.config.settings import EmailConfig, email_config, BASE_DIR, SERVICE_ACCOUNT_JSON_DICT
from app.config.theme import ModernTheme, modern_theme
from app.config.firebase import FirebaseManager, firebase_manager
from app.models.user import SimpleUser

__all__ = [
    'EmailConfig',
    'email_config',
    'BASE_DIR',
    'SERVICE_ACCOUNT_JSON_DICT',
    'ModernTheme',
    'modern_theme',
    'FirebaseManager',
    'firebase_manager',
    'SimpleUser',
]
