# i2i Academy - Web Scraping & ETL Pipelines

Bu proje, Python kullanarak uçtan uca bir ETL (Extract, Transform, Load) pipeline'ı oluşturmayı amaçlamaktadır. Pipeline, bir web sitesinden kitap verilerini çeker, Pandas ile temizler ve Docker üzerinde çalışan PostgreSQL veritabanına yükler.

## Proje Hakkında

Bu projede **books.toscrape.com** adlı sandbox web sitesinden kitap verileri (başlık, fiyat, stok durumu, puan) web scraping yöntemiyle çekilmekte, ham veriler Pandas kütüphanesi ile temizlenip dönüştürülmekte ve Docker container içinde çalışan PostgreSQL veritabanına yüklenmektedir. Script birden fazla kez çalıştırıldığında `ON CONFLICT ... DO UPDATE` mekanizması sayesinde mükerrer kayıt oluşturmaz (idempotent).

## Kullanılan Teknolojiler

- **Python 3.11**
- **requests** & **BeautifulSoup4** – Web scraping
- **Pandas** – Veri temizleme ve dönüştürme
- **psycopg2** – PostgreSQL bağlantısı
- **Docker & Docker Compose** – PostgreSQL container yönetimi

## Proje Yapısı

```
├── docker-compose.yml   # PostgreSQL container tanımı
├── requirements.txt     # Python bağımlılıkları
├── config.py            # Veritabanı ve uygulama ayarları
├── extract.py           # Web scraping modülü
├── transform.py         # Veri temizleme ve dönüştürme
├── load.py              # Veritabanına yükleme (upsert)
├── main.py              # Ana ETL çalıştırıcı
└── README.md            # Bu dosya
```

## Kurulum ve Çalıştırma

### 1. Gereksinimler
- Python 3.11+
- Docker & Docker Compose

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 3. PostgreSQL Container'ı Başlat
```bash
docker-compose up -d
```

### 4. Pipeline'ı Çalıştır
```bash
python main.py
```

### 5. Veritabanını Kontrol Et
```bash
docker exec i2i_etl_postgres psql -U postgres -d i2i_etl_db -c "SELECT * FROM books LIMIT 10;"
```

## ETL Adımları

1. **Extract**: `books.toscrape.com` sitesinden 3 sayfa (60 kitap) scraped edilir
2. **Transform**: Fiyatlar float'a çevrilir, puanlar kelimeden (One→1) sayıya dönüştürülür, stok durumu boolean'a çevrilir, timestamp eklenir
3. **Load**: Temizlenmiş veri PostgreSQL'e `UPSERT` ile yüklenir (idempotent)
