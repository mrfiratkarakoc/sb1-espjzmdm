import pandas as pd
import io
import base64


def parse_excel_base64(contents):
    """
    Base64 kodlanmış Excel dosyasını pandas DataFrame'e dönüştür.
    Otomatik olarak tarih, tutar ve açıklama sütunlarını tespit eder.
    """
    if contents is None:
        raise ValueError("Dosya içeriği boş")

    try:
        content_string = contents.split(',')[1]
        decoded = base64.b64decode(content_string)
        df = pd.read_excel(io.BytesIO(decoded))
    except Exception as e:
        raise ValueError(f"Excel dosyası okunamadı: {str(e)}")

    if df.empty:
        raise ValueError("Excel dosyası boş")

    tarih_kolon = _find_date_column(df)
    tutar_kolon = _find_amount_column(df)
    aciklama_kolon = _find_description_column(df)

    if not all([tarih_kolon, tutar_kolon, aciklama_kolon]):
        raise ValueError("Gerekli sütunlar (tarih, tutar, açıklama) bulunamadı")

    return df, tarih_kolon, tutar_kolon, aciklama_kolon


def _find_date_column(df):
    """Tarih sütununu bul"""
    date_keywords = ['tarih', 'date', 'zaman', 'time']
    for col in df.columns:
        if any(kw in col.lower() for kw in date_keywords):
            return col
    return df.columns[0] if len(df.columns) > 0 else None


def _find_amount_column(df):
    """Tutar sütununu bul"""
    amount_keywords = ['tutar', 'amount', 'miktar', 'para', 'bakiye']
    for col in df.columns:
        if any(kw in col.lower() for kw in amount_keywords):
            return col
    return df.columns[1] if len(df.columns) > 1 else None


def _find_description_column(df):
    """Açıklama sütununu bul"""
    desc_keywords = ['açıklama', 'description', 'kişi', 'person', 'adı', 'name']
    for col in df.columns:
        if any(kw in col.lower() for kw in desc_keywords):
            return col
    return df.columns[2] if len(df.columns) > 2 else None
