# SANOR AI

Kendi yapay zekâ sistemimiz: FastAPI tabanlı, OpenAI uyumlu API katmanı ve Qwen/llama.cpp gibi yerel model sunucularına bağlantı.

## Mimari

- **SANOR API:** `/v1/chat/completions` ve `/v1/models`
- **SANOR CORE:** İstek doğrulama, API anahtarı kontrolü ve model yönlendirme
- **AI motoru:** Harici model sunucusu. İlk destek: llama.cpp / Qwen
- Model ağırlıkları bu depoya eklenmez; cihazda veya ayrı model sunucusunda tutulur.

> SANOR şu aşamada kendi başına sıfırdan eğitilmiş bir temel model değildir. Kendi API ve uygulama katmanımızı geliştiriyoruz; Qwen'i değiştirilebilir model motoru olarak kullanıyoruz.

## Kurulum (Termux)

1. Python ve Git kur:
   ```sh
   pkg update -y
   pkg install python git -y
   ```
2. Depoyu indir:
   ```sh
   git clone https://github.com/aslantahir317-dot/SANOR-AI.git
   cd SANOR-AI
   ```
3. Bağımlılıkları kur:
   ```sh
   pip install -r requirements.txt
   ```
4. Ortam değişkenlerini ayarla:
   ```sh
   export SANOR_API_KEY="kendi-uzun-anahtarin"
   export SANOR_MODEL_URL="http://127.0.0.1:8081"
   ```
5. API'yi başlat:
   ```sh
   uvicorn main:app --host 127.0.0.1 --port 8000
   ```

Qwen/llama.cpp model sunucusu ayrıca çalışıyor olmalıdır. Örnek sunucu adresi `http://127.0.0.1:8081`.

## API kullanımı

Sağlık kontrolü (anahtar gerekmez):

```sh
curl http://127.0.0.1:8000/health
```

Sohbet:

```sh
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer kendi-uzun-anahtarin" \
  -H "Content-Type: application/json" \
  -d '{"model":"sanor","messages":[{"role":"user","content":"Merhaba SANOR"}]}'
```

## Ortam değişkenleri

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `SANOR_API_KEY` | zorunlu | API erişim anahtarı |
| `SANOR_MODEL_URL` | `http://127.0.0.1:8081` | OpenAI uyumlu model sunucusu |
| `SANOR_MODEL_NAME` | `sanor` | API'de gösterilen model adı |
| `SANOR_TIMEOUT` | `120` | Model yanıtı zaman aşımı (saniye) |

## Güvenlik

- API anahtarını GitHub'a veya uygulama koduna yazma.
- Dağıtım ortamında `SANOR_API_KEY` değerini gizli ortam değişkeni olarak tanımla.
- Model sunucusunu internete doğrudan açma; yalnızca SANOR API üzerinden eriş.
