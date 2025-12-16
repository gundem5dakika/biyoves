#!/usr/bin/env python3

import sys
import os
import json
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt
import firebase_admin

from app.ui.login_window import LoginWindow
from app.ui.main_window import MainWindow
from app.config import firebase_manager, SimpleUser


def initialize_firebase():
    """Firebase SDK'yi tek seferlik başlat"""
    if firebase_admin._apps:
        return
    firebase_manager.initialize()


class BiyoVesApp:
    """Ana uygulama sınıfı"""

    # Oturum dosyasının saklanacağı yol:
    # - Geliştirme ortamında: proje dizininde session.json
    # - PyInstaller ile paketlenmiş Windows exe'de: LOCALAPPDATA\BiyoVes\session.json
    if getattr(sys, "frozen", False):
        base_dir = Path(os.getenv("LOCALAPPDATA", Path.home())) / "BiyoVes"
        base_dir.mkdir(parents=True, exist_ok=True)
        SESSION_FILE = base_dir / "session.json"
    else:
        SESSION_FILE = Path(__file__).resolve().parent / "session.json"

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("BiyoVes")
        
        # High DPI Fixing
        # Note: In Qt6, HighDPI is enabled by default.


        # 5) Firebase init için küçük UX iyileştirmesi:
        # Başlatma sırasında bekleme imleci göster, hata olursa kullanıcıya diyalog kutusuyla bildir.
        self.app.setOverrideCursor(Qt.WaitCursor)
        try:
            initialize_firebase()
        except Exception as e:
            self.app.restoreOverrideCursor()
            QMessageBox.critical(
                None,
                "Başlatma Hatası",
                f"Firebase başlatılamadı:\n{e}",
            )
            sys.exit(1)
        else:
            self.app.restoreOverrideCursor()

        self.login_window = None
        self.main_window = None

        self._ensure_login_window()
        session_user = self._load_session()
        if session_user:
            self._launch_main(session_user)
        else:
            self.login_window.show()

    def _ensure_login_window(self):
        """Login penceresinin oluşturulmasını garanti et (ilk açılış için)"""
        if self.login_window is None:
            self.login_window = LoginWindow()
            self.login_window.login_success.connect(self._on_login_success)
            self.login_window.window_closed.connect(self._exit_application)

    def _on_login_success(self, user):
        """Giriş başarılı olduğunda ana ekrana geç"""
        self._save_session(user)
        self._launch_main(user)

    def _launch_main(self, user):
        """Ana pencereyi başlat"""
        if self.login_window:
            self.login_window.hide()

        # 4) Mevcut ana pencere varsa sade şekilde kapat, sinyal disconnect ile uğraşma
        if self.main_window:
            try:
                self.main_window.close()
            except Exception:
                pass
            self.main_window = None

        self.main_window = MainWindow(user)
        self.main_window.close_signal.connect(self._on_main_window_closed)
        self.main_window.logout_signal.connect(self._on_logout_requested)
        self.main_window.show()

    def _on_main_window_closed(self):
        self.main_window = None
        self._exit_application()

    def _on_logout_requested(self):
        """Kullanıcı logout istediğinde oturumu temizle ve giriş ekranını göster"""
        self._clear_session()

        # Mevcut ana pencereyi kapat
        if self.main_window:
            self.main_window.close()
            self.main_window = None

        # Mevcut giriş penceresini sıfırla ve göster
        if self.login_window:
            self.login_window.reset_to_login_view()
            self.login_window.show()
        else:
            # Fallback: Eğer bir sebepten login_window yoksa, yeniden oluştur
            self._ensure_login_window()
            self.login_window.show()

    def _exit_application(self):
        """Tüm pencereleri kapat ve uygulamadan çık"""
        if self.main_window:
            try:
                self.main_window.close()
            except Exception:
                pass
            self.main_window = None

        if self.login_window:
            try:
                self.login_window.close()
            except Exception:
                pass
            self.login_window = None

        self.app.quit()

    def run(self):
        """Uygulamayı başlat"""
        if not self.main_window:
            self._ensure_login_window()
            if self.login_window:
                self.login_window.show()
        sys.exit(self.app.exec())

    def _save_session(self, user):
        """Kullanıcının oturumunu diske yaz (uid ve email saklanır)"""
        uid = getattr(user, "uid", None)
        email = getattr(user, "email", None)
        if not uid:
            return

        data = {
            "uid": uid,
            "email": email
        }

        try:
            with open(self.SESSION_FILE, "w", encoding="utf-8") as session_file:
                json.dump(data, session_file)
        except Exception:
            pass # Silently fail or log to file if logger was configured

    def _load_session(self):
        """Diskten oturumu yükle.
        
        Optimizasyon: firebase_auth.get_user() çağrısı kaldırıldı.
        Session'dan SimpleUser nesnesi oluşturulur, uygulama başlangıcı hızlanır.
        """
        if not self.SESSION_FILE.exists():
            return None
        try:
            with open(self.SESSION_FILE, "r", encoding="utf-8") as session_file:
                data = json.load(session_file)
            uid = data.get("uid")
            email = data.get("email")
            if not uid:
                return None
            # SimpleUser nesnesi oluştur (Firebase çağrısı yok - hızlı)
            user = SimpleUser(uid=uid, email=email)
            return user
        except Exception:
            self._clear_session()
            return None

    def _clear_session(self):
        """Oturum dosyasını temizle"""
        try:
            if self.SESSION_FILE.exists():
                self.SESSION_FILE.unlink()
        except Exception:
            pass # Silently fail or log to file if logger was configured


if __name__ == "__main__":
    try:
        app = BiyoVesApp()
        app.run()
    except Exception:
        sys.exit(1)