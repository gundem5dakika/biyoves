#!/usr/bin/env python3
"""Kullanıcı modeli"""


class SimpleUser:
    """Firebase UserRecord ile uyumlu hafif kullanıcı nesnesi.
    
    REST API yanıtından oluşturulur, auth.get_user() çağrısına gerek kalmaz.
    Bu sayede login işlemi önemli ölçüde hızlanır.
    """
    
    def __init__(self, uid: str, email: str):
        self.uid = uid
        self.email = email
    
    def __repr__(self):
        return f"SimpleUser(uid={self.uid}, email={self.email})"
    
    @property
    def display_name(self) -> str:
        """Kullanıcı adını email'den çıkarır"""
        if self.email:
            return self.email.split("@")[0].capitalize()
        return "Kullanıcı"
