# Banka Dashboard

Excel dosyaları analiz eden Dash tabanlı Python web uygulaması.

## Özellikler

- Excel dosyası yükleme ve analiz
- Kişi bazlı finansal işlemleri görüntüleme
- Otomatik işlem kategorilendirmesi (giden, komisyon, depozito, kira, tüketim)
- KPI (Toplam Tutar, Ortalama, Maksimum, İşlem Sayısı vb.)
- Excel ve PDF ihracatı
- Supabase veritabanı entegrasyonu

## Proje Yapısı

```
project/
├── app.py                    # Ana Dash uygulaması
├── requirements.txt          # Bağımlılıklar
├── .env                     # Supabase konfigürasyonu
└── modules/
    ├── parser.py            # Excel dosya okuma ve sütun tespiti
    ├── file_manager.py      # Dosya yönetimi ve Supabase entegrasyonu
    ├── kpi.py              # KPI hesaplaması ve görüntüleme
    ├── tables.py           # Tablo oluşturma ve filtreleme
    ├── exports.py          # Excel ve PDF ihracatı
    └── ui.py               # Arayüz bileşenleri
```

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python app.py
```

Uygulama `http://localhost:8050` adresinde çalışır.

## Veritabanı

Supabase tablosu otomatik olarak oluşturulur:
- `uploaded_files` - Yüklenen dosya kayıtları

## Modüller

### parser.py
- Base64 kodlanmış Excel dosyalarını pandas DataFrame'e dönüştürür
- Otomatik olarak tarih, tutar ve açıklama sütunlarını tespit eder

### file_manager.py
- Dosyaları `/tmp/bank_uploads` klasöründe saklar
- Dosya kayıtlarını Supabase'e ekler
- Son yüklenen dosyayı getir

### kpi.py
- Toplam tutar, ortalama, maksimum vb. hesaplar
- KPI kutularını HTML olarak oluşturur

### tables.py
- Farklı işlem türleri için tablolar oluşturur
- İşlemleri açıklama sütununa göre filtreleyerek kategorize eder

### exports.py
- DataFrame'i Excel veya PDF'ye dönüştürür
- Dosya adlarını güvenli hale getirir

### ui.py
- Dash arayüzünü Bootstrap ile oluşturur
- Responsive tasarım (mobil uyumlu)

## Hata Yönetimi

Tüm fonksiyonlarda try-except blokları mevcuttur ve hata mesajları konsola yazdırılır.

## Sorunlar ve Çözümler

- **Supabase bağlantısı olmadan çalışır**: Dosya kaydını istediği zaman yok sayar
- **Excel okuma hatası**: Otomatik olarak sütun tespiti yapar
- **DataTable sorunu**: `dash.dash_table.DataTable` kullanılıyor
