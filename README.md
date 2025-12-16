Telegram worker (uygulama)
=====================

Bu `app/` dizini şunları yapan hafif bir worker içerir:

- `telegram_channels` tablosundan kanal listesini okur
- her kanaldan son mesajları getirir (Telethon)
- yeni mesajları `news` tablosuna kaydeder
- medyayı (fotoğraf/video) UUID dosya adlarıyla `media/` dizinine indirir ve yolları `media_links` içine saklar
- reaksiyon bilgisini (varsa) `reactions` JSONB içine kaydeder

Hızlı başlangıç
-----------

1. `.env` dosyasının DB ve Telegram kimlik bilgileriyle yapılandırıldığından emin olun.
2. DB şemasını başlatın:

   python app/db_init.py

3. Bağımlılıkları yükleyin:

   pip install -r requirements.txt

4. Worker'ı bir kez çalıştırın (test için):

   python app/worker.py

Her saat çalıştır
--------------

Cron örneği (her saat başı 0. dakikada çalışır):

    0 * * * * cd /path/to/repo && /usr/bin/env bash -lc 'export $(grep -v "^#" .env | xargs) && /usr/bin/python3 app/worker.py >> app/worker.log 2>&1'

Systemd zamanlayıcı örneği: saatlik çalıştırmak için küçük bir servis + zamanlayıcı birimi oluşturabilirsiniz.

Notlar
-----
- Worker şu anda kanal başına 200'e kadar son mesajı getirir; `app/worker.py` içindeki `limit` değerini gerektiği gibi ayarlayın.
- Çok sayıda kanal için istekleri toplu işlemeyi veya paralelleştirmeyi düşünün.
- Medya dosyaları `MEDIA_DIR` (varsayılan `media/`) dizinine yazılır. Yeterli disk alanı olduğundan emin olun.
