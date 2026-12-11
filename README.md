# SANOR AI — sıfırdan dil modeli

SANOR, hazır bir temel modeli indirmeden eğitilmek üzere oluşturulan deneysel bir Türkçe dil modeli projesidir. Model mimarisi, rastgele başlangıç ağırlıklarıyla kurulan küçük bir decoder-only Transformer'dır. Tokenizer ilk sürümde UTF-8 baytlarını kullanır (256 token).

## Neler bizim?

- Transformer mimarisi ve model ağırlıkları
- Eğitim döngüsü ve veri biçimi
- Metin üretimi ve SANOR API katmanı

Bu ilk prototip küçük ölçeklidir. Depodaki örnek eğitim metni yalnızca kodu denemek içindir; anlamlı Türkçe yeteneği kazandırmaz. Daha iyi sonuç için lisansı uygun, temizlenmiş ve çok daha büyük Türkçe eğitim metinleri gerekir. Büyük eğitimler GPU'lu bir ortamda yapılmalıdır.

## Kurulum

Python 3.10+ ve PyTorch gerekir. GPU için PyTorch'un ortama uygun sürümünü kur.

```sh
git clone https://github.com/aslantahir317-dot/SANOR-AI.git
cd SANOR-AI
pip install -r requirements.txt
```

## Eğitim

```sh
python train.py --data data/train.txt --steps 3000
```

Eğitim sonunda `checkpoints/sanor.pt` oluşur. Eğitim metnini `data/train.txt` dosyasına `user: ...` / `assistant: ...` örnekleriyle ekle. Veri kaynağının kullanım lisansına ve kişisel verilerin korunmasına dikkat et.

## API'yi başlatma

```sh
uvicorn main:app --host 127.0.0.1 --port 8000
```

- Sağlık: `GET /health`
- Model listesi: `GET /v1/models`
- Sohbet: `POST /v1/chat/completions`
- Swagger: `/docs`

Sohbet isteği örneği:

```json
{
  "model": "sanor",
  "messages": [{"role": "user", "content": "Merhaba"}],
  "max_tokens": 100
}
```

Henüz eğitilmiş ağırlık dosyası yoksa sohbet uç noktası 503 döndürür. Önce eğitim yapılmalıdır.

## Donanım notu

Bu model bilerek küçük tutuldu. Telefon üzerinde PyTorch kurulumu ve eğitim zor olabilir; ilk eğitim için GPU destekli bir bilgisayar veya bulut çalışma ortamı kullan. Model ağırlıkları Git'e eklenmez.

## SANOR App Builder ve Control Center

- APK üretim özellikleri: `GET /v1/app-builder/capabilities`
- Android proje oluşturma: `POST /v1/app-builder/projects`
- Debug APK derleme: `POST /v1/app-builder/projects/{project_id}/build`
- Uygulama entegrasyon kataloğu: `GET /v1/control/integrations`

Ayrıntılar: [APK Builder](docs/APP_BUILDER.md) · [Control Center](docs/APP_CONTROL.md)

APK Builder şu an sabit ve güvenilir bir Android başlangıç şablonu üretir. Derleme için
Gradle, Android SDK ve gerekli Gradle eklentilerinin önceden önbelleğe alınmış olması gerekir.
Control Center kataloğu sunucu tarafındaki yetenekleri listeler; gerçek cihaz erişimi,
Android istemcisinde kullanıcının açıkça verdiği izinlerle gerçekleştirilir.
