import os
import base64
from datetime import datetime
from dotenv import load_dotenv
import json

load_dotenv()

SUPABASE_URL = os.getenv("VITE_SUPABASE_URL")
SUPABASE_KEY = os.getenv("VITE_SUPABASE_SUPABASE_ANON_KEY")
UPLOAD_FOLDER = "/tmp/bank_uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    from supabase import create_client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def save_base64_file(base64_contents, filename):
    """Base64 dosyasını disk'e kaydet"""
    try:
        content_string = base64_contents.split(',')[1]
        decoded = base64.b64decode(content_string)

        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, 'wb') as f:
            f.write(decoded)

        return filepath
    except Exception as e:
        print(f"Dosya kaydedilemedi: {str(e)}")
        return None


def add_file_record(stored_name, original_name):
    """Dosya kaydını Supabase'e ekle"""
    try:
        if not supabase:
            print("Supabase bağlantısı yok")
            return None

        data = {
            "stored_name": stored_name,
            "original_name": original_name,
            "uploaded_at": datetime.utcnow().isoformat(),
        }

        result = supabase.table("uploaded_files").insert(data).execute()
        return result.data
    except Exception as e:
        print(f"Dosya kaydı eklenemedi: {str(e)}")
        return None


def get_last_uploaded_file():
    """Son yüklenen dosyayı getir"""
    try:
        if not supabase:
            return None

        result = supabase.table("uploaded_files").select("*").order("uploaded_at", desc=True).limit(1).execute()

        if result.data and len(result.data) > 0:
            return result.data[0]
        return None
    except Exception as e:
        print(f"Dosya getirilemedi: {str(e)}")
        return None


def load_file_as_base64(filename):
    """Dosyayı diskten oku ve Base64 olarak döndür"""
    try:
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.exists(filepath):
            print(f"Dosya bulunamadı: {filepath}")
            return None

        with open(filepath, 'rb') as f:
            file_content = f.read()

        base64_content = base64.b64encode(file_content).decode('utf-8')
        return f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{base64_content}"
    except Exception as e:
        print(f"Dosya okunamadı: {str(e)}")
        return None


def get_all_uploaded_files():
    """Tüm yüklenmiş dosyaları listele"""
    try:
        if not supabase:
            return []

        result = supabase.table("uploaded_files").select("*").order("uploaded_at", desc=True).execute()
        return result.data if result.data else []
    except Exception as e:
        print(f"Dosyalar getirilemedi: {str(e)}")
        return []


def get_file_bytes(filename):
    """Dosyayı byte olarak döndür (indirme için)"""
    try:
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.exists(filepath):
            print(f"Dosya bulunamadı: {filepath}")
            return None

        with open(filepath, 'rb') as f:
            return f.read()
    except Exception as e:
        print(f"Dosya okunamadı: {str(e)}")
        return None
