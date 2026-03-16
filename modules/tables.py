import pandas as pd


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
        komisyon_keywords = ['komisyon', 'fee', 'ücret']
        mask = df_copy[aciklama_kolon].astype(str).str.lower().str.contains('|'.join(komisyon_keywords), na=False)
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
        depozito_keywords = ['depozito', 'deposit']
        mask = df_copy[aciklama_kolon].astype(str).str.lower().str.contains('|'.join(depozito_keywords), na=False)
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
        kira_keywords = ['kira', 'rent']
        mask = df_copy[aciklama_kolon].astype(str).str.lower().str.contains('|'.join(kira_keywords), na=False)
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
        tuketim_keywords = ['elektrik', 'su', 'gaz', 'utility', 'consumption']
        mask = df_copy[aciklama_kolon].astype(str).str.lower().str.contains('|'.join(tuketim_keywords), na=False)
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
