#!/usr/bin/env python3
"""Auth Service - Kimlik doğrulama işlemleri ve WorkerThread"""

from typing import List, Tuple

from PySide6.QtCore import QThread, Signal

from app.config.firebase import firebase_manager
from app.services.email_service import email_sender


class WorkerThread(QThread):
    """Arka plan işlemleri için genel amaçlı thread
    
    Firebase ve diğer hataları kullanıcı dostu Türkçe mesajlara çevirir.
    """
    
    success = Signal(object)
    error = Signal(str)
    
    # Firebase ve genel hata mesajları için Türkçe eşleştirmeler
    ERROR_MAPPINGS: List[Tuple[List[str], str]] = [
        # Email ile ilgili hatalar
        (["email_exists", "email-already-in-use", "emailalreadyexists", "already exists", "zaten kayıtlı"], 
         "Bu e-posta adresi zaten kayıtlı. Giriş yapmayı deneyin."),
        (["invalid-email", "invalid email", "geçersiz email", "malformed email"], 
         "Geçersiz e-posta formatı."),
        (["email_not_verified", "email not verified"], 
         "EMAIL_NOT_VERIFIED"),
        
        # Kullanıcı ile ilgili hatalar
        (["user not found", "user_not_found", "kullanıcı bulunamadı", "email_not_found"], 
         "Bu e-posta adresiyle kayıtlı kullanıcı bulunamadı."),
        (["user-disabled", "user disabled"], 
         "Bu hesap devre dışı bırakılmış."),
        
        # Şifre ile ilgili hatalar
        (["wrong-password", "wrong password", "invalid-password", "invalid password", 
          "invalid credentials", "invalid_login_credentials", "kimlik bilgileri"], 
         "E-posta veya şifre hatalı."),
        (["weak-password", "weak password"], 
         "Şifre çok zayıf. En az 6 karakter kullanın."),
        
        # Ağ ve bağlantı hataları
        (["timeout", "timed out", "zaman aşımı"], 
         "Sunucu yanıt vermedi. İnternet bağlantınızı kontrol edin."),
        (["network", "connection", "bağlantı", "connectionerror", "unreachable"], 
         "İnternet bağlantısı hatası. Bağlantınızı kontrol edin."),
        (["ssl", "certificate"], 
         "Güvenli bağlantı kurulamadı."),
        
        # Limit ve kota hataları
        (["too-many-requests", "too many requests", "rate limit"], 
         "Çok fazla deneme yaptınız. Birkaç dakika bekleyin."),
        (["quota", "limit exceeded"], 
         "İşlem limiti aşıldı. Daha sonra tekrar deneyin."),
        
        # Token ve oturum hataları
        (["token expired", "id token expired", "session expired"], 
         "Oturumunuz sona erdi. Lütfen tekrar giriş yapın."),
        (["invalid-id-token", "invalid token"], 
         "Geçersiz oturum. Lütfen tekrar giriş yapın."),
        
        # Kod doğrulama hataları
        (["invalid code", "geçersiz kod", "code expired", "kod süresi"], 
         "Doğrulama kodu geçersiz veya süresi dolmuş."),
        
        # İzin hataları
        (["permission denied", "unauthorized", "forbidden"], 
         "Bu işlem için yetkiniz yok."),
        
        # Genel Firebase hataları
        (["firebase", "internal error"], 
         "Sunucu hatası. Lütfen daha sonra tekrar deneyin."),
    ]
    
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
    
    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.success.emit(result)
        except Exception as e:
            error_msg = str(e).lower()
            
            # Hata eşleştirmelerini kontrol et
            user_friendly_msg = None
            for keywords, message in self.ERROR_MAPPINGS:
                if any(keyword in error_msg for keyword in keywords):
                    user_friendly_msg = message
                    break
            
            if user_friendly_msg:
                self.error.emit(user_friendly_msg)
            else:
                print(f"[DEBUG] Yakalanmamış hata: {str(e)}")
                self.error.emit("Beklenmeyen bir hata oluştu. Lütfen tekrar deneyin.")


class AuthService:
    """Kimlik doğrulama işlemleri için yardımcı sınıf"""
    
    @staticmethod
    def verify_code(code: str, email: str):
        """Email doğrulama kodunu doğrular"""
        success, message = firebase_manager.verify_code(code, email)
        if not success:
            raise Exception(message)
        return True

    @staticmethod
    def send_reset_code(email: str):
        """Şifre sıfırlama kodu gönderir"""
        reset_code, code_id = firebase_manager.create_password_reset_code(email)
        if not reset_code:
            raise Exception("Sıfırlama kodu oluşturulamadı")
        
        email_sent = email_sender.send_password_reset_email(email, reset_code)
        if not email_sent:
            raise Exception("Email gönderilemedi. Lütfen tekrar deneyin.")
        return True

    @staticmethod
    def verify_reset_code(code: str, email: str):
        """Şifre sıfırlama kodunu doğrular"""
        success, message = firebase_manager.verify_password_reset_code(code, email)
        if not success:
            raise Exception(message)
        return True

    @staticmethod
    def reset_password(email: str, new_password: str, reset_code: str):
        """Şifreyi sıfırlar"""
        success, message = firebase_manager.reset_user_password(email, new_password, reset_code)
        if not success:
            raise Exception(message)
        return True

    @staticmethod
    def resend_verification_code(user_id: str, email: str):
        """Doğrulama kodunu yeniden gönderir"""
        code, code_id = firebase_manager.create_verification_code(user_id, email)
        email_sent = email_sender.send_verification_email(email, code)
        if not email_sent:
            raise Exception("Email gönderilemedi")
        return True


# Singleton instance
auth_service = AuthService()
