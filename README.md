# PostgreSQL ve Python Tabanlı E-Ticaret Ürün Öneri Sistemi

Bu proje, Veritabanı Yönetim Sistemleri dersi kapsamında **PostgreSQL 18** ilişkisel veritabanı ile **Python 3.13** tabanlı bir makine öğrenmesi modelinin çift yönlü entegrasyonunu göstermek amacıyla geliştirilmiştir.

## Proje Mimarisi ve Özellikler
* **3NF Veritabanı Tasarımı:** Ham veriler `users`, `products`, `interactions` ve `user_recommendations` olmak üzere 4 ilişkisel tabloda normalize edilmiştir.
* **İndeksleme:** `JOIN` sorgu performansını artırmak için yabancı anahtar (`user_id`, `product_id`) sütunlarında B-Tree indeksler kullanılmıştır.
* **İşbirlikçi Filtreleme (Collaborative Filtering):** Veritabanından `SQL JOIN` ile çekilen veriler üzerinde **Kosinüs Benzerliği (Cosine Similarity)** hesaplanarak her kullanıcı için en uygun ilk 3 ürün önerisi üretilmiş ve sonuçlar veritabanına geri yazılmıştır.
* **Model Performansı:** `%80 Eğitim / %20 Test` ayrımı ile ölçülen **Test RMSE** değeri **0.2502**'dir.

## Kurulum ve Çalıştırma

1. PostgreSQL üzerinde `ecommerce_rec_db` veritabanını oluşturun ve `schema.sql` dosyasını çalıştırın.
2. Gerekli Python kütüphanelerini kurun:
   ```bash
   pip install pandas scikit-learn sqlalchemy "psycopg[binary]" numpy
   ```
3. Veritabanı bağlantısı için varsayılan kullanıcı adı **`postgres`** ve şifre **`12345`** olarak ayarlanmıştır (Docker ile çalıştırırken hiçbir şifre değişikliği yapmadan doğrudan **`docker compose up`** komutuyla sistemi başlatabilirsiniz).

4. Verileri yükleyin ve modeli çalıştırın:
   ```bash
   python load_kaggle.py
   python main.py
   ```