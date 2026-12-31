import unittest

import pandas as pd

from modules.tables import (
    build_depozito_table,
    build_kira_table,
    build_komisyon_table,
    build_tuketim_table,
)

TABLOLAR = {
    "komisyon": build_komisyon_table,
    "depozito": build_depozito_table,
    "kira": build_kira_table,
    "tuketim": build_tuketim_table,
}

# Açıklama -> düşmesi gereken kategoriler
BEKLENEN = {
    # Kira
    "kira": {"kira"},
    "KİRA": {"kira"},
    "KIRA": {"kira"},
    "KİRA".lower(): {"kira"},  # "i" + birleşen nokta
    "Kira bedeli": {"kira"},
    "ARALIK KİRASI": {"kira"},
    "Aralık ayı kirasıdır": {"kira"},
    "KIRA2026": {"kira"},
    "2026_KIRA": {"kira"},
    "Kiracı Ahmet": {"kira"},
    "Kiracımız Ahmet": {"kira"},
    "Kiralama bedeli": {"kira"},
    "EVKİRASI": {"kira"},
    "OCAKKIRA": {"kira"},
    "Kasımkirası": {"kira"},
    "office rent": {"kira"},
    "KİRA/DEPOZİTO": {"kira", "depozito"},
    # Depozito
    "DEPOZİTO": {"depozito"},
    "depozitosu": {"depozito"},
    "Deposit": {"depozito"},
    # Komisyon
    "KOMİSYON": {"komisyon"},
    "Havale komisyonu": {"komisyon"},
    "EFT ÜCRETİ": {"komisyon"},
    "EFT UCRETI": {"komisyon"},
    "transfer fee": {"komisyon"},
    "Service Fees": {"komisyon"},
    # Tüketim
    "su faturası": {"tuketim"},
    "SU FATURASI": {"tuketim"},
    "SU_FATURASI": {"tuketim"},
    "Kasım suyu": {"tuketim"},
    "Atıksu bedeli": {"tuketim"},
    "ELEKTRİK FATURASI": {"tuketim"},
    "doğalgaz": {"tuketim"},
    "DOĞALGAZI": {"tuketim"},
    "DOGAL GAZ": {"tuketim"},
    "gaz faturası": {"tuketim"},
    "BAŞKENTGAZ": {"tuketim"},
    "İZMİRGAZ": {"tuketim"},
    # Eskiden yanlış kategoriye düşenler
    "SUAT YILMAZ": set(),
    "Suna Demir": set(),
    "Sunucu ödemesi": set(),
    "Şu ödeme": set(),
    "Sudan": set(),
    "KİRAZ MARKET": set(),
    "Kiraz Kaya": set(),
    "KIRAATHANESI": set(),
    "KIRAÇ LTD": set(),
    "Mehmet Kıral": set(),
    "Trento": set(),
    "Şakira": set(),
    "Coffee Shop": set(),
    "MAGAZA ALISVERIS": set(),
    "Mağaza": set(),
    "Gazi Üniversitesi": set(),
    "GAZİ": set(),
    "OSMANGAZİ": set(),
    "Gazete": set(),
    "BOGAZ": set(),
    "Boğaziçi": set(),
    "Ilgaz Turizm": set(),
    # Boş ve metin olmayan açıklamalar
    "": set(),
    None: set(),
    float("nan"): set(),
    12345: set(),
}


class KategoriTesti(unittest.TestCase):
    def test_kategoriler(self):
        for aciklama, beklenen in BEKLENEN.items():
            df = pd.DataFrame({"Açıklama": pd.Series([aciklama], dtype=object), "Tutar": [-100]})
            bulunan = {ad for ad, f in TABLOLAR.items() if f(df, "Tutar", "Açıklama")}
            with self.subTest(aciklama=aciklama):
                self.assertEqual(bulunan, beklenen)

    def test_tutar_ve_aciklama_korunur(self):
        df = pd.DataFrame({"Açıklama": ["KİRA", "Suat"], "Tutar": ["-1500.5", "20"]}, index=[7, 7])
        self.assertEqual(
            build_kira_table(df, "Tutar", "Açıklama"),
            [{"Açıklama": "KİRA", "Tutar": "₺1,500.50"}],
        )

    def test_bos_tablo(self):
        df = pd.DataFrame({"Açıklama": [], "Tutar": []})
        for ad, f in TABLOLAR.items():
            with self.subTest(tablo=ad):
                self.assertEqual(f(df, "Tutar", "Açıklama"), [])


if __name__ == "__main__":
    unittest.main()
