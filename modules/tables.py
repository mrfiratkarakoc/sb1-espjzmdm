import re
import unicodedata

import pandas as pd

# Kelime sınırları: rakam ve alt çizgi de sınır sayılır ("KIRA2026", "SU_FATURASI").
_BAS = r"(?<![^\W\d_])"
_SON = r"(?![^\W\d_])"

# Desenler _normalize() çıktısına uygulanır: küçük harf, "ı" yerine "i".
# Kısa kelimeler yalnızca tam kelime olarak (Türkçe ekleriyle) aranır; aksi halde
# "su" -> "Suat", "kira" -> "Kiraz", "gaz" -> "Mağaza/Gazi" gibi kelimeleri de yakalar.
_KOMISYON = re.compile(rf"komisyon|ücret|ucret|{_BAS}fees?{_SON}")
_DEPOZITO = re.compile(r"depozito|deposit")
# Bankalar bazen boşluğu düşürür: "EVKIRASI", "OCAKKIRA" (_normalize sonrası yazımla).
_KIRA_ON_EK = (
    r"(?:ev|daire|d[üu]kkan|i[şs]yeri|ofis|depo|ocak|[şs]ubat|mart|nisan|mayis|haziran"
    r"|temmuz|a[ğg]ustos|eyl[üu]l|ekim|kasim|aralik)?"
)
_KIRA = re.compile(
    rf"{_BAS}(?:"
    rf"{_KIRA_ON_EK}kira(?:"
    r"si(?:ni|nin|na|nda|ndan)?|yi|ya|da|dan|nin"
    r"|m(?:i|iz|izi)?"
    r"|lar(?:i|in|inin|ini)?"
    r"|lik|lama(?:si)?|lanan|lanma(?:si)?"
    r"|ci(?:si|sinin|sindan|nin|dan|ya|lar|lari|lardan|m|miz)?"
    r")?(?:dir)?"
    r"|rent"
    rf"){_SON}"
)
_TUKETIM = re.compile(
    r"elektrik|utility|consumption"
    rf"|{_BAS}(?:içme|icme|atik)?su(?:yu|yun|yunun|lar|lari)?{_SON}"
    # "doğalgaz" ekleriyle; "başkentgaz", "izmirgaz" gibi dağıtıcılar "gaz" ile biter.
    r"|do[ğg]al\s*gaz"
    rf"|{_BAS}(?!(?:bo|il)gaz)[^\W\d_]*gaz{_SON}"
)


def _normalize(text):
    """Büyük/küçük harf ve Türkçe i/ı farkını gider ("KİRA", "KIRA" -> "kira")"""
    text = unicodedata.normalize("NFC", str(text)).replace("\u0307", "")
    return text.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()


def _category_mask(aciklamalar, desen):
    """Açıklaması desene uyan satırları işaretle"""
    return aciklamalar.map(lambda x: pd.notna(x) and bool(desen.search(_normalize(x)))).astype(bool)


def build_kisi_islem_table(df, tarih_kolon, tutar_kolon, aciklama_kolon):
    """Kişi işlemleri tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        df_copy = df_copy.sort_values(by=tarih_kolon, ascending=False)

        table_data = [
            {
                "Tarih": str(row.get(tarih_kolon, '')),
                "Tutar": f"₺{row.get(tutar_kolon, 0):,.2f}",
                "Açıklama": str(row.get(aciklama_kolon, '')),
            }
            for _, row in df_copy.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Tablo oluşturma hatası: {str(e)}")
        return []


def build_giden_table(df, tutar_kolon, aciklama_kolon):
    """Giden para tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        df_giden = df_copy[df_copy[tutar_kolon] < 0]

        table_data = [
            {
                "Açıklama": str(row.get(aciklama_kolon, '')),
                "Tutar": f"₺{abs(row.get(tutar_kolon, 0)):,.2f}",
            }
            for _, row in df_giden.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Giden tablosu hatası: {str(e)}")
        return []


def build_komisyon_table(df, tutar_kolon, aciklama_kolon):
    """Komisyon tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        mask = _category_mask(df_copy[aciklama_kolon], _KOMISYON)
        df_komisyon = df_copy[mask]

        table_data = [
            {
                "Açıklama": str(row.get(aciklama_kolon, '')),
                "Tutar": f"₺{abs(row.get(tutar_kolon, 0)):,.2f}",
            }
            for _, row in df_komisyon.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Komisyon tablosu hatası: {str(e)}")
        return []


def build_depozito_table(df, tutar_kolon, aciklama_kolon):
    """Depozito tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        mask = _category_mask(df_copy[aciklama_kolon], _DEPOZITO)
        df_depozito = df_copy[mask]

        table_data = [
            {
                "Açıklama": str(row.get(aciklama_kolon, '')),
                "Tutar": f"₺{abs(row.get(tutar_kolon, 0)):,.2f}",
            }
            for _, row in df_depozito.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Depozito tablosu hatası: {str(e)}")
        return []


def build_kira_table(df, tutar_kolon, aciklama_kolon):
    """Kira tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        mask = _category_mask(df_copy[aciklama_kolon], _KIRA)
        df_kira = df_copy[mask]

        table_data = [
            {
                "Açıklama": str(row.get(aciklama_kolon, '')),
                "Tutar": f"₺{abs(row.get(tutar_kolon, 0)):,.2f}",
            }
            for _, row in df_kira.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Kira tablosu hatası: {str(e)}")
        return []


def build_tuketim_table(df, tutar_kolon, aciklama_kolon):
    """Tüketim tablosunu oluştur"""
    try:
        df_copy = df.copy()
        df_copy[tutar_kolon] = pd.to_numeric(df_copy[tutar_kolon], errors='coerce')
        mask = _category_mask(df_copy[aciklama_kolon], _TUKETIM)
        df_tuketim = df_copy[mask]

        table_data = [
            {
                "Açıklama": str(row.get(aciklama_kolon, '')),
                "Tutar": f"₺{abs(row.get(tutar_kolon, 0)):,.2f}",
            }
            for _, row in df_tuketim.iterrows()
        ]
        return table_data
    except Exception as e:
        print(f"Tüketim tablosu hatası: {str(e)}")
        return []
