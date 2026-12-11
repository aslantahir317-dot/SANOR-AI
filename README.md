# SANOR AI — sıfırdan dil modeli ve uygulama stüdyosu

SANOR, hazır bir temel modeli indirmeden eğitilmek üzere oluşturulan deneysel bir Türkçe dil modeli projesidir. Model mimarisi rastgele başlangıç ağırlıklarıyla kurulan küçük decoder-only Transformer'dır. İlk tokenizer UTF-8 baytlarını kullanır (256 token).

## Modüller
- **BRAIN / LEARN:** kendi Transformer mimarisi ve eğitim döngüsü.
- **CHAT / API:** FastAPI sohbet servisi.
- **MEMORY:** SQLite tabanlı, kullanıcı tarafından yönetilebilen hafıza.
- **API KEYS / ADMIN:** hash'lenmiş API anahtarları ve yönetici paneli uç noktası.
- **APP BUILDER:** Android proje oluşturma; karşılama ekranı, sayaç, kalıcı notlar ve kontrol listesi özelliklerini birleştirme; debug APK derleme.
- **CONTROL:** Android izinlerine dayalı entegrasyon kataloğu.
- **STUDIO:** proje listeleme ve şablon doğrulama.
- **WEB STUDIO:** `web/index.html` arayüzü.

Mimari ve sınırlar: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · Güvenlik: [docs/SECURITY.md](docs/SECURITY.md)

## Kurulum

Python 3.10+ ve PyTorch gerekir.

```sh
git clone https://github.com/aslantahir317-dot/SANOR-AI.git
cd SANOR-AI
pip install -r requirements.txt
```

## SANOR tokenizer\n\n`sanor/tokenizer.py` içindeki `SanorTokenizer`, SANOR için yazılmış UTF-8 bayt tokenizer'ıdır. 256 tokenlık sabit sözlük kullanır; Türkçe karakterleri kayıpsız kodlar ve önceden eğitilmiş tokenizer dosyası gerektirmez. Bu ilk sürüm alt-kelime tokenizer değildir; uzun metinlerde token verimliliği sınırlıdır.\n\n## Modeli eğit

```sh
python train.py --data data/train.txt --steps 1000 --batch-size 8 --eval-every 100
# Var olan checkpoint üzerinden devam etmek için:
python train.py --data data/train.txt --steps 500 --resume
```

Bu eğitim rastgele ağırlıklarla başlar ve `checkpoints/sanor.pt` üretir. Eğitim ve doğrulama kaybını ölçer; checkpoint'i güvenli biçimde kaydeder ve `--resume` ile devam edebilir. Depodaki küçük örnek veri yalnızca teknik deneme içindir; anlamlı Türkçe yeteneği sağlamaz. Daha iyi sonuç için lisansı uygun, temizlenmiş, çok daha büyük Türkçe veri ve GPU gerekir.

## API ve arayüz

```sh
uvicorn main:app --host 127.0.0.1 --port 8000
```

Arayüzü `web/index.html` dosyasını tarayıcıda açarak kullanabilirsin. API:
- `GET /health`, `GET /v1/models`
- `POST /v1/chat/completions`
- `GET/POST/DELETE /v1/memory`
- `POST /v1/keys`, `GET /v1/keys`, `DELETE /v1/keys/{id}`
- `GET /v1/admin/status`
- `GET /v1/studio/projects`
- `GET /v1/coder/capabilities`, `POST /v1/coder/generate`
- `GET /v1/control/integrations`
- `POST /v1/app-builder/generate` (açıklamadan desteklenen özellikleri seçerek proje üretir)
- `POST /v1/app-builder/projects`
- `POST /v1/app-builder/from-spec` (CODER bileşen şemasını gerçek Android proje kaynaklarına dönüştürür)
- `POST /v1/app-builder/projects/{id}/build`
- `GET /v1/app-builder/projects/{id}/apk`

## Yönetici ve API anahtarı

Yönetici tokenı ortam değişkeni olarak ayarla; anahtar üretme ve admin uç noktaları bu token olmadan çalışmaz:

```sh
export SANOR_ADMIN_TOKEN='uzun-ve-gizli-bir-token'
```

API anahtarını zorunlu yapmak için:

```sh
export SANOR_REQUIRE_API_KEY=1
```

Anahtar üretimi `Authorization: Bearer <admin-token>` ister. Anahtar yalnızca oluşturulurken bir kez gösterilir; depoda SHA-256 özeti tutulur. API anahtarı koruması sohbet, hafıza, studio, control ve app-builder uç noktalarına uygulanır.

## APK üretimi

Tariften üretim için `POST /v1/app-builder/generate` adresine `name`, `package_name` ve `prompt` gönder. Sistem açıklamadaki not, sayaç ve görev listesi ifadelerinden desteklenen şablon özelliklerini seçer. Doğrudan proje üretimi için `POST /v1/app-builder/projects` ile `name`, `package_name`, isteğe bağlı `description` ve `features` gönder. CODER bileşenlerinden doğrudan Android projesi üretmek için `POST /v1/app-builder/from-spec` adresine `name`, `package_name` ve `components` listesi gönder; bu uç nokta doğrulanmış CODER şemasını projenin `MainActivity.java` dosyasına bağlar. Desteklenen özellikler: `welcome`, `counter`, `notes`, `checklist`. Ardından `POST /v1/app-builder/projects/{project_id}/build` çağır. Derleme için Gradle, Android SDK platform 35 ve Android Gradle Plugin bağımlılıklarının önceden indirilmiş olması gerekir. Oluşan APK `GET /v1/app-builder/projects/{project_id}/apk` ile alınabilir.

Tariften üretim şu an kural tabanlıdır; gerçek SANOR modelinin serbest biçimli kod üretimi değildir. CODER modülü yalnızca izin verilen bileşenlerden Java kaynak kodu üretir; rastgele shell komutu veya serbest kullanıcı kodu çalıştırmaz. Bu sürüm sabit Android bileşenlerini birleştirir; henüz her tür uygulamayı tasarlayamaz. Derleme ortamı doğrulanmadan APK'nın hazır olduğu iddia edilmez.

## Android uygulama erişimi

Android güvenlik modeli gereği hiçbir uygulama gizlice veya sınırsız kontrol edilemez. Kamera, dosya seçici, paylaşım ve diğer uygulamalara geçiş ancak Android istemcisinde kullanıcı onayı ve sistem izinleriyle yapılabilir.

## Testler

```sh
pytest -q
```
GitHub Actions her push ve pull request'te sözdizimi ve testleri kontrol eder.


## SANOR BRAIN diagnostics

- `GET /v1/brain/status` reports the from-scratch model architecture, training corpus size, dialogue example count, checkpoint presence and whether the current corpus is large enough for an experiment.
- The status endpoint deliberately reports the model's limitations; a small byte-level prototype is not presented as a production-grade assistant.
