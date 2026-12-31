# Banka Dashboard

Excel dosyaları analiz eden Dash tabanlı Python web uygulaması.

## Özellikler

- Excel dosyası yükleme ve analiz
- Kişi bazlı finansal işlemleri görüntüleme
- Otomatik işlem kategorilendirmesi (giden, komisyon, depozito, kira, tüketim)
- KPI (Toplam Tutar, Ortalama, Maksimum, İşlem Sayısı vb.)
- Excel ve PDF ihracatı
- Google ile giriş (Firebase Authentication)
- Firestore veritabanı (her kullanıcı yalnızca kendi kayıtlarını görür)

## Proje Yapısı

```
project/
├── app.py                    # Ana Dash uygulaması
├── requirements.txt          # Bağımlılıklar
├── firebase-config.json     # Firebase web uygulaması ayarları (gizli değildir)
├── firestore.rules          # Firestore güvenlik kuralları
├── assets/firebase-auth.js  # Google ile giriş
└── modules/
    ├── parser.py            # Excel dosya okuma ve sütun tespiti
    ├── file_manager.py      # Dosya yönetimi
    ├── firebase_backend.py  # Oturum doğrulama ve Firestore erişimi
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

## Firebase

Proje: `milano-city-1541-01`

Veriler `users/{uid}/uploaded_files` koleksiyonunda tutulur. Sunucu, servis hesabı anahtarı
kullanmaz; Firestore'a kullanıcının kimlik jetonuyla erişir.

İlk kurulumda (Google girişini açmak ve kuralları yayımlamak için):

1. Firebase Console > Authentication > Sign-in method bölümünden **Google**'ı etkinleştirin.
2. Uygulamayı başka bir alan adında yayımlayacaksanız Authentication > Settings >
   Authorized domains listesine ekleyin (`localhost` listede olmalı).
3. Veritabanı yoksa Firebase Console > Firestore Database bölümünden oluşturun.
4. **Kuralları birleştirerek** ekleyin. Projede başka bir uygulamanın kuralları da var;
   `firestore.rules` dosyasını olduğu gibi yapıştırmayın ya da yayımlamayın, yoksa onlar silinir.
   Console'daki mevcut kuralları koruyup bu dosyadaki fonksiyonları ve `match` bloğunu
   `match /databases/{database}/documents { ... }` içine ekleyin. Bu yüzden `firebase.json`
   kuralları bilerek yayımlamaz.

Not: Yüklenen Excel dosyalarının kendisi sunucunun `/tmp/bank_uploads` klasöründe durur;
Firestore'da yalnızca kayıtları tutulur. Eski Supabase kayıtları taşınmamıştır.

## Modüller

### parser.py
- Base64 kodlanmış Excel dosyalarını pandas DataFrame'e dönüştürür
- Otomatik olarak tarih, tutar ve açıklama sütunlarını tespit eder

### file_manager.py
- Dosyaları `/tmp/bank_uploads` klasöründe saklar
- Dosya kayıtlarını Firestore'a ekler
- Son yüklenen dosyayı getir

### kpi.py
- Toplam tutar, ortalama, maksimum vb. hesaplar
- KPI kutularını HTML olarak oluşturur

### tables.py
- Farklı işlem türleri için tablolar oluşturur
- İşlemleri açıklama sütununa göre filtreleyerek kategorize eder
- Kısa kelimeleri tam kelime olarak arar ("su", "Suat" ile eşleşmez) ve büyük harfli Türkçe yazımı tanır ("KİRA")
- Testler: `python -m unittest test_tables`

### exports.py
- DataFrame'i Excel veya PDF'ye dönüştürür
- Dosya adlarını güvenli hale getirir

### ui.py
- Dash arayüzünü Bootstrap ile oluşturur
- Responsive tasarım (mobil uyumlu)

## Hata Yönetimi

Tüm fonksiyonlarda try-except blokları mevcuttur ve hata mesajları konsola yazdırılır.

## Sorunlar ve Çözümler

- **Giriş yapılmadan**: Dosya yükleme, listeleme ve indirme çalışmaz
- **Excel okuma hatası**: Otomatik olarak sütun tespiti yapar
- **DataTable sorunu**: `dash.dash_table.DataTable` kullanılıyor
