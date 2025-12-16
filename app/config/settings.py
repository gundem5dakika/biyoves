#!/usr/bin/env python3
"""Uygulama ayarları ve sabitler"""

import os
import sys
from pathlib import Path


class EmailConfig:
    """Email gönderimi için SMTP ayarları"""
    EMAIL_USER = os.getenv("BIYOVES_EMAIL_USER", "biyoves.info@gmail.com")
    EMAIL_PASSWORD = os.getenv("BIYOVES_EMAIL_PASSWORD", "gdvcdbjcmvymuzxo")
    EMAIL_SMTP_SERVER = "smtp.gmail.com"
    EMAIL_SMTP_PORT = 587


email_config = EmailConfig()


# BASE_DIR:
# - Frozen (PyInstaller, Windows): LOCALAPPDATA\BiyoVes
# - Dev ortamı: proje kökü
if getattr(sys, "frozen", False):
    _base_dir = Path(os.getenv("LOCALAPPDATA", Path.home())) / "BiyoVes"
    _base_dir.mkdir(parents=True, exist_ok=True)
    BASE_DIR = _base_dir
else:
    BASE_DIR = Path(__file__).resolve().parents[2]


# Firebase Service Account JSON
SERVICE_ACCOUNT_JSON_DICT = {
    "type": "service_account",
    "project_id": "biyoves-4b051",
    "private_key_id": "dfb9f14615531c1bedd5be32eaed97ae6d216a4b",
    "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDxEz9kvpbVHm7P\nNysubIYp6TK/THkX0Nk2AUojFDlOoBH6zi8Pa/cuika/uXvW1JIrA/t5g7QoHmVG\nTQVXDhwfZO1huXasAZXSbgT0E7iIxynw7+I11789JUHYlxsFHO3aADtYuNX7uzm+\niZqFxgRUNooIiMRB+eR+58d2D+sKy/8qLemZxTE2NvyN2YPVRXpR+UknxUu7O9Xa\naI5YWc6gzTpbNHjDAeylk5ssvMwoTSiTm/ZLuEAj1at9DyVWBttHC43f7dwMJEUE\nwv/i5Mbxt1rdPtGHchfAXICvIBkR4yWKbqolePM7Hg3C7Gvqps/MFLCClDRiIalP\nNJr6x6JxAgMBAAECggEABDw7tQIFrZsWJIkSNsO0lDQq/nIiHv1d8Y1Sf30FmDhm\n9HZunHlfu3c1sLzaHH85zaxpXLxH/BvzmMl13m6KpzELXBgJahJxjsO8zcpyZ6HD\nHn7iZSKEEzeOOXdHI977HUU7ha6ioMRsamjpuG+vCAk4wddgRk30+hdJmW0Eark7\nyE2EGKn2nWZONrQWpAu3Zwi7dbgebXDGSxLTN+YK+XuDYbDTAOc3uJA7SIQOJhZZ\nv0SCPchAy5SiIwrgxVxUgyz6p3uifZxnRJc0jcvlf73+m54yP/XHNFikGrulHdoU\noJ9/j7BcZjWIVKEZxGimmUFQJvRlGFEXqb2iXyY+mQKBgQD+M6pMBaSGo9cMo5w1\nWt7GeZKxzP7eMv3nvZOXV5GphX9S9FHapIU9Iv4jKeSQEvZeBplKwTmQWF/tWilP\nglnBR7u0mcy/GX66gt0zN0EoyYMyUgMvNytnKghN1KsHD3gIb9j5WSJi9RxdwB8A\nRgMIX7OamE1QY1GgIvSBK39SGQKBgQDyx8+0/uwahinh9gMWXMAKTwvZUV0Wjh3q\nlsK5MpWI2X5Zax6bZoE3TJCqu9BxouNgYjVHZOuP15fvZtkXjzpKKTm1NQ5NnTUI\n4gLk7uisRdUVpcNZIMWcaOTmM2wgb0RY5YcraA0PRXAnwx3SB6f5XDkyF9jDpyr6\ngezdL51OGQKBgHyJ+2j7aru8EWPT1HgfaP18Gm6ZrFRYTyT2MBT5hhezm8mcgW3J\nJK3rMu8vWxdq8uDmArwpJnadlYHHpm2Zwzd6WXAF2dXWO8xMyOqKq5W8BFbm70B2\nmwEUCrV298OhxID9qyOek8Y/qAIWWhncMygrGucmrtovjpISDhAqq1ohAoGBAOcS\nFjcGimGUYDiYlceq73zgTz6/mgHlscOdSihKZNijaQZiVfdCUKn5TZeyumntxsvt\nrRgOjcWSRSGumeE6iRgctLgrjzl/7wJNWsPaP8n3jR/VbWBfOLXtgC85sigMvth9\nXXGKzyNBy8WMh81nTBCiHi33VHCjotxa3L6ImwfBAoGBALAfp0y5ZNa1oVHgxLBJ\n4YUTJdg9OlxXj1QslQ2dLHQhUgTfDl4oSuqSxo/VU11ONV2GIGTWyD3gKRXsbei1\noCPTso8GnqTopNjbZcw239SweIFKH7i9M10kUd6C2eKZNQvnpGPjmxcXkJYsOiDT\nS3XaRHU/f/DvloFzYyitq888\n-----END PRIVATE KEY-----\n",
    "client_email": "firebase-adminsdk-fbsvc@biyoves-4b051.iam.gserviceaccount.com",
    "client_id": "111424347071761486373",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-fbsvc%40biyoves-4b051.iam.gserviceaccount.com",
    "universe_domain": "googleapis.com",
}
