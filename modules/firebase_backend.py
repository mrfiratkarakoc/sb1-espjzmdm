"""Firebase Authentication ve Firestore bağlantısı.

Sunucu tarafında servis hesabı anahtarı kullanılmaz: kullanıcının Firebase
kimlik jetonu doğrulanır ve Firestore'a aynı jetonla erişilir. Böylece
firestore.rules her istekte uygulanır.
"""
import json
import os
import re
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from flask import has_request_context, jsonify, request
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "firebase-config.json")
with open(CONFIG_PATH, encoding="utf-8") as f:
    FIREBASE_CONFIG = json.load(f)

PROJECT_ID = FIREBASE_CONFIG["projectId"]
FIRESTORE_URL = f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases/(default)/documents"
COOKIE_NAME = "fb_id_token"

_google_request = google_requests.Request()
_verified = {}  # jeton -> doğrulanmış bilgiler (süresi dolana kadar)


def verify_token(token):
    """Firebase kimlik jetonunu doğrula; geçersizse None döndür"""
    if not token:
        return None

    claims = _verified.get(token)
    if claims and claims["exp"] > time.time():
        return claims

    try:
        claims = id_token.verify_firebase_token(token, _google_request, audience=PROJECT_ID)
    except Exception as e:
        print(f"Kimlik doğrulama hatası: {e}")
        return None

    if not claims or claims.get("iss") != f"https://securetoken.google.com/{PROJECT_ID}":
        return None
    if claims.get("firebase", {}).get("sign_in_provider") != "google.com":
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", claims.get("sub", "")):
        return None

    if len(_verified) >= 500:
        _verified.clear()
    _verified[token] = claims
    return claims


def current_user():
    """İsteği yapan oturum açmış kullanıcı: {uid, email, token} veya None"""
    if not has_request_context():
        return None

    token = request.cookies.get(COOKIE_NAME)
    claims = verify_token(token)
    if claims is None:
        return None
    return {"uid": claims["sub"], "email": claims.get("email"), "token": token}


def register_auth_routes(server):
    """Giriş/çıkış uç noktalarını Flask sunucusuna ekle"""

    @server.get("/auth/config")
    def auth_config():
        return jsonify(FIREBASE_CONFIG)

    @server.get("/auth/session")
    def get_session():
        user = current_user()
        return jsonify(uid=user["uid"] if user else None)

    @server.post("/auth/session")
    def create_session():
        origin = request.headers.get("Origin")
        if origin and urlparse(origin).netloc != request.host:
            return jsonify(error="forbidden"), 403

        body = request.get_json(silent=True) or {}
        claims = verify_token(body.get("idToken"))
        if claims is None:
            return jsonify(error="invalid token"), 401

        response = jsonify(uid=claims["sub"])
        response.set_cookie(
            COOKIE_NAME,
            body["idToken"],
            max_age=max(0, int(claims["exp"] - time.time())),
            httponly=True,
            samesite="Strict",
            secure=request.is_secure or request.headers.get("X-Forwarded-Proto") == "https",
        )
        return response

    @server.delete("/auth/session")
    def delete_session():
        response = jsonify(uid=None)
        response.delete_cookie(COOKIE_NAME)
        return response


def _files_url(uid):
    return f"{FIRESTORE_URL}/users/{uid}/uploaded_files"


def _headers(user):
    return {"Authorization": f"Bearer {user['token']}"}


def add_upload(user, stored_name, original_name):
    """Yükleme kaydını kullanıcının Firestore koleksiyonuna ekle"""
    document = {
        "fields": {
            "stored_name": {"stringValue": stored_name},
            "original_name": {"stringValue": original_name},
            "uploaded_at": {
                "timestampValue": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            },
        }
    }
    response = requests.post(_files_url(user["uid"]), json=document, headers=_headers(user), timeout=10)
    response.raise_for_status()


def list_uploads(user, limit=100):
    """Kullanıcının yükleme kayıtları, en yeni önce"""
    response = requests.get(
        # Boşluk %20 olmalı: Firestore "+" işaretini boşluk saymıyor
        f"{_files_url(user['uid'])}?orderBy=uploaded_at%20desc&pageSize={limit}",
        headers=_headers(user),
        timeout=10,
    )
    response.raise_for_status()

    records = []
    for document in response.json().get("documents", []):
        fields = document.get("fields", {})
        records.append({
            "stored_name": fields.get("stored_name", {}).get("stringValue", ""),
            "original_name": fields.get("original_name", {}).get("stringValue", ""),
            "uploaded_at": fields.get("uploaded_at", {}).get("timestampValue", ""),
        })
    return records
