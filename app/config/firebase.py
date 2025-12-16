#!/usr/bin/env python3
"""Firebase Manager - Tüm Firebase işlemleri"""

import json
import tempfile
import string
import secrets
from datetime import datetime, timezone, timedelta

import firebase_admin
from firebase_admin import credentials, auth, firestore
from google.cloud.firestore import Transaction
import requests

from app.config.settings import BASE_DIR, SERVICE_ACCOUNT_JSON_DICT
from app.models.user import SimpleUser


class FirebaseManager:
    """Firebase işlemleri için Singleton manager sınıfı"""
    
    _instance = None
    _initialized = False
    FIREBASE_WEB_API_KEY = "AIzaSyAK_40Tx-9VtvMOIjgzM4HwRKRCTBY5BZk"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirebaseManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.db = None
            self._initialized = True
            self._temp_cred_file = None

    @staticmethod
    def _now_utc():
        """UTC zamanı döndürür"""
        return datetime.now(timezone.utc)

    def initialize(self):
        """Public initializer - Firebase'i hazır hale getirir"""
        self._ensure_initialized()

    def _ensure_initialized(self):
        if self.db is None:
            self._initialize_firebase()

    def _initialize_firebase(self):
        try:
            if firebase_admin._apps:
                self.db = firestore.client()
                return

            possible_paths = [
                BASE_DIR / "firebase_service_account.json",
                BASE_DIR / "app" / "config" / "firebase_service_account.json",
            ]
            service_account_path = next((p for p in possible_paths if p.exists()), None)

            if service_account_path:
                cred = credentials.Certificate(str(service_account_path))
            else:
                embedded_dict = SERVICE_ACCOUNT_JSON_DICT
                if not embedded_dict:
                    raise FileNotFoundError("Firebase credentials bulunamadı!")
                json_str = json.dumps(embedded_dict)
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    suffix=".json",
                    delete=False,
                    encoding="utf-8",
                ) as tf:
                    tf.write(json_str)
                    self._temp_cred_file = tf.name
                cred = credentials.Certificate(self._temp_cred_file)

            firebase_admin.initialize_app(cred)
            self.db = firestore.client()
        except Exception:
            self.db = None

    # ═══════════════════════════════════════════════════════════
    # KULLANICI İŞLEMLERİ
    # ═══════════════════════════════════════════════════════════
    
    def create_user(self, email, password):
        """Yeni kullanıcı oluşturur"""
        self._ensure_initialized()
        user = auth.create_user(email=email, password=password, email_verified=False)
        
        self.db.collection("users").document(user.uid).set({
            "email": email,
            "credits": 0,
            "emailVerified": False,
            "createdAt": self._now_utc(),
            "username": email.split("@")[0],
        })
        return user

    def sign_in_user(self, email, password):
        """Kullanıcı girişi yapar (Firebase REST API kullanarak)"""
        self._ensure_initialized()
        if self.FIREBASE_WEB_API_KEY == "LUTFEN_BURAYI_GERCEK_API_ANAHTARINIZ_ILE_DEGISIN":
            raise Exception("Firebase Web API Anahtarı ayarlanmamış.")

        rest_api_url_signin = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={self.FIREBASE_WEB_API_KEY}"
        rest_api_url_lookup = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={self.FIREBASE_WEB_API_KEY}"
        
        payload = {
            "email": email,
            "password": password,
            "returnSecureToken": True
        }

        try:
            response_signin = requests.post(rest_api_url_signin, json=payload, timeout=10)
            response_signin.raise_for_status()
            signin_info = response_signin.json()
            id_token = signin_info["idToken"]

            response_lookup = requests.post(rest_api_url_lookup, json={"idToken": id_token}, timeout=10)
            response_lookup.raise_for_status()
            lookup_info = response_lookup.json()
            
            user_data = lookup_info.get("users", [{}])[0]
            email_verified = user_data.get("emailVerified", False)

            if not email_verified:
                raise Exception("EMAIL_NOT_VERIFIED")

            uid = user_data["localId"]
            user_email = user_data.get("email", email)
            return SimpleUser(uid=uid, email=user_email)

        except requests.exceptions.HTTPError as err:
            error_json = err.response.json().get("error", {})
            message = error_json.get("message", "Bilinmeyen bir hata oluştu.")
            
            if message in ("INVALID_LOGIN_CREDENTIALS", "INVALID_PASSWORD", "EMAIL_NOT_FOUND"):
                raise Exception("Geçersiz kimlik bilgileri - e-posta veya şifre hatalı.")
            else:
                raise Exception(f"Giriş hatası: {message}")
        except requests.exceptions.Timeout:
            raise Exception("Sunucu yanıt vermedi. Lütfen tekrar deneyin.")

    # ═══════════════════════════════════════════════════════════
    # DOĞRULAMA KODU İŞLEMLERİ
    # ═══════════════════════════════════════════════════════════
    
    def generate_verification_code(self, length=6):
        """Rastgele doğrulama kodu oluşturur"""
        return "".join(secrets.choice(string.digits) for _ in range(length))

    def create_verification_code(self, user_id, email):
        """Email doğrulama kodu oluşturur ve kaydeder"""
        self._ensure_initialized()
        try:
            code = self.generate_verification_code()
            now = self._now_utc()
            verification_data = {
                "userId": user_id,
                "email": email,
                "code": code,
                "expiresAt": now + timedelta(minutes=10),
                "used": False,
                "createdAt": now,
            }
            doc_ref = self.db.collection("verification_codes").add(verification_data)
            return code, doc_ref[1].id
        except Exception:
            return None

    def verify_code(self, code, email):
        """Email doğrulama kodunu doğrular"""
        self._ensure_initialized()
        try:
            codes_ref = self.db.collection("verification_codes")
            query = (
                codes_ref.where("code", "==", code)
                .where("email", "==", email)
                .where("used", "==", False)
            )
            docs = list(query.stream())

            if not docs:
                return False, "Geçersiz kod"

            doc = docs[0]
            doc_data = doc.to_dict()
            expires_at = doc_data["expiresAt"]
            if hasattr(expires_at, "tzinfo") and expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if self._now_utc() > expires_at:
                return False, "Kod süresi dolmuş"

            now = self._now_utc()
            doc.reference.update({"used": True, "usedAt": now})

            user_obj = auth.get_user_by_email(email)
            auth.update_user(user_obj.uid, email_verified=True)
            self.db.collection("users").document(user_obj.uid).update({
                "emailVerified": True, 
                "verifiedAt": now
            })

            success, message, _ = self.add_credits_to_user(
                user_obj.uid, 3, reason="Email doğrulama bonusu"
            )
            if not success:
                return False, message

            return True, "E-posta başarıyla doğrulandı."
        except Exception as e:
            return False, f"Kod doğrulama hatası: {str(e)}"

    # ═══════════════════════════════════════════════════════════
    # ŞİFRE SIFIRLAMA İŞLEMLERİ
    # ═══════════════════════════════════════════════════════════
    
    def create_password_reset_code(self, email):
        """Şifre sıfırlama kodu oluşturur"""
        self._ensure_initialized()
        try:
            try:
                user = auth.get_user_by_email(email)
            except auth.UserNotFoundError as e:
                raise Exception(f"{e}")

            reset_code = self.generate_verification_code(length=8)
            now = self._now_utc()
            reset_data = {
                "userId": user.uid,
                "email": email,
                "code": reset_code,
                "expiresAt": now + timedelta(minutes=15),
                "used": False,
                "createdAt": now,
                "type": "password_reset",
            }
            doc_ref = self.db.collection("password_reset_codes").add(reset_data)
            return reset_code, doc_ref[1].id
        except Exception:
            return False

    def verify_password_reset_code(self, code, email):
        """Şifre sıfırlama kodunu doğrular"""
        self._ensure_initialized()
        try:
            codes_ref = self.db.collection("password_reset_codes")
            query = (
                codes_ref.where("code", "==", code)
                .where("email", "==", email)
                .where("used", "==", False)
            )
            docs = list(query.stream())

            if not docs:
                return False, "Geçersiz kod"

            doc = docs[0]
            doc_data = doc.to_dict()
            expires_at = doc_data["expiresAt"]
            if hasattr(expires_at, "tzinfo") and expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if self._now_utc() > expires_at:
                return False, "Kod süresi dolmuş"

            now = self._now_utc()
            doc.reference.update({"used": True, "verifiedAt": now})
            return True, "Kod doğrulandı"
        except Exception as e:
            return False, str(e)

    def reset_user_password(self, email, new_password, reset_code):
        """Kullanıcı şifresini sıfırlar"""
        self._ensure_initialized()
        try:
            user = auth.get_user_by_email(email)
            auth.update_user(user.uid, password=new_password)
            
            now = self._now_utc()
            self.db.collection("users").document(user.uid).update({
                "passwordResetAt": now
            })
            return True, "Şifre başarıyla sıfırlandı"
        except Exception:
            return False, "Şifre sıfırlama hatası"

    # ═══════════════════════════════════════════════════════════
    # KREDİ İŞLEMLERİ
    # ═══════════════════════════════════════════════════════════
    
    def get_user_credits(self, user_id):
        """Kullanıcının kredi sayısını döndürür"""
        self._ensure_initialized()
        try:
            user_doc = self.db.collection("users").document(user_id).get()
            if user_doc.exists:
                return user_doc.to_dict().get("credits", 0)
            return 0
        except Exception:
            return 0

    def add_credits_to_user(self, user_id, credits, reason=""):
        """Kullanıcıya kredi ekler"""
        self._ensure_initialized()
        try:
            user_ref = self.db.collection("users").document(user_id)
            user_doc = user_ref.get()
            now = self._now_utc()

            if user_doc.exists:
                current_credits = user_doc.to_dict().get("credits", 0)
                new_total = current_credits + credits
                user_ref.update({
                    "credits": new_total,
                    "lastCreditUpdate": now,
                })
                if reason:
                    self.db.collection("credit_history").add({
                        "userId": user_id,
                        "amount": credits,
                        "type": "add",
                        "reason": reason,
                        "timestamp": now,
                    })
                return True, f"{credits} kredi eklendi", new_total
            else:
                user_ref.set({
                    "credits": credits,
                    "createdAt": now,
                    "lastCreditUpdate": now,
                })
                if reason:
                    self.db.collection("credit_history").add({
                        "userId": user_id,
                        "amount": credits,
                        "type": "add",
                        "reason": reason,
                        "timestamp": now,
                    })
                return True, f"Yeni kullanıcı oluşturuldu, {credits} kredi eklendi", credits
        except Exception:
            return False, "Kredi ekleme hatası", self.get_user_credits(user_id)

    def use_credits(self, user_id, amount=1):
        """Belirtilen miktarda kredi düşer"""
        self._ensure_initialized()
        if amount <= 0:
            return False, self.get_user_credits(user_id), "Geçersiz kredi miktarı"

        try:
            user_ref = self.db.collection("users").document(user_id)

            @firestore.transactional
            def update_in_transaction(transaction: Transaction):
                snapshot = user_ref.get(transaction=transaction)
                if not snapshot.exists:
                    return False, 0, "Kullanıcı bulunamadı"

                current_credits = snapshot.to_dict().get("credits", 0)
                if current_credits < amount:
                    return False, current_credits, "Yetersiz kredi"

                new_credits = current_credits - amount
                transaction.update(
                    user_ref,
                    {
                        "credits": new_credits,
                        "lastCreditUse": self._now_utc(),
                    },
                )
                return True, new_credits, ""

            transaction = self.db.transaction()
            success, new_credits, message = update_in_transaction(transaction)
            if success:
                try:
                    self.db.collection("credit_history").add({
                        "userId": user_id,
                        "amount": -amount,
                        "type": "use",
                        "reason": "Hak kullanımı",
                        "timestamp": self._now_utc(),
                    })
                except Exception:
                    pass
            
            return True, new_credits, ""
        except Exception as e:
            return False, 0, f"Kredi kullanma hatası: {str(e)}"

    def use_credit(self, user_id):
        """Tek kredi kullanır"""
        return self.use_credits(user_id, 1)

    def verify_credit_code(self, code, user_id):
        """Kredi kodunu doğrular ve kullanıcıya hak ekler"""
        self._ensure_initialized()
        try:
            if not code:
                return False, "Kod gerekli", 0

            codes_ref = self.db.collection("credit_codes")
            query = (
                codes_ref.where("code", "==", code.upper())
                .where("used", "==", False)
            )
            docs = list(query.stream())
            if not docs:
                return False, "Geçersiz kod", 0

            doc = docs[0]
            doc_data = doc.to_dict()
            expires_at = doc_data.get("expiresAt")
            if expires_at:
                if hasattr(expires_at, "tzinfo") and expires_at.tzinfo is None:
                    expires_at = expires_at.replace(tzinfo=timezone.utc)
                if self._now_utc() > expires_at:
                    return False, "Kod süresi dolmuş", 0

            now = self._now_utc()
            doc.reference.update({
                "used": True, 
                "usedBy": user_id, 
                "usedAt": now
            })
            credits_to_add = doc_data.get("credits", 0)
            success, message, _ = self.add_credits_to_user(
                user_id, credits_to_add, reason=f"Kod: {code.upper()}"
            )
            if not success:
                return False, "Kredi eklenirken hata oluştu", 0
            return True, "Kod başarıyla kullanıldı", credits_to_add
        except Exception:
            return False, "Kod doğrulama hatası", 0


# Singleton instance
firebase_manager = FirebaseManager()
