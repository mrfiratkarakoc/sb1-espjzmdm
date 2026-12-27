import os
import base64

from modules.firebase_backend import add_upload, current_user, list_uploads

UPLOAD_FOLDER = "/tmp/bank_uploads"


def _user_path(filename):
    """Oturum açmış kullanıcının klasöründeki dosya yolu; oturum yoksa None"""
    user = current_user()
    name = os.path.basename(filename or "")
    if user is None or name in ("", ".", ".."):
        return None
    folder = os.path.join(UPLOAD_FOLDER, user["uid"])
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def save_base64_file(base64_contents, filename):
    """Base64 dosyasını disk'e kaydet"""
    try:
        content_string = base64_contents.split(',')[1]
        decoded = base64.b64decode(content_string)

        filepath = _user_path(filename)
        if filepath is None:
            return None
        with open(filepath, 'wb') as f:
            f.write(decoded)

        return filepath
    except Exception as e:
        print(f"Dosya kaydedilemedi: {str(e)}")
        return None


def add_file_record(stored_name, original_name):
    """Dosya kaydını Firestore'a ekle"""
    try:
        user = current_user()
        if user is None:
            return None
        add_upload(user, os.path.basename(stored_name), original_name)
        return True
    except Exception as e:
        print(f"Dosya kaydı eklenemedi: {str(e)}")
        return None


def get_last_uploaded_file():
    """Son yüklenen dosyayı getir"""
    files = get_all_uploaded_files()
    return files[0] if files else None


def load_file_as_base64(filename):
    """Dosyayı diskten oku ve Base64 olarak döndür"""
    try:
        filepath = _user_path(filename)

        if filepath is None or not os.path.exists(filepath):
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
    """Kullanıcının yüklediği dosyaları listele"""
    try:
        user = current_user()
        return list_uploads(user) if user else []
    except Exception as e:
        print(f"Dosyalar getirilemedi: {str(e)}")
        return []


def get_file_bytes(filename):
    """Dosyayı byte olarak döndür (indirme için)"""
    try:
        filepath = _user_path(filename)

        if filepath is None or not os.path.exists(filepath):
            print(f"Dosya bulunamadı: {filepath}")
            return None

        with open(filepath, 'rb') as f:
            return f.read()
    except Exception as e:
        print(f"Dosya okunamadı: {str(e)}")
        return None
