# SANOR API kısa rehberi

API sunucusu: `uvicorn main:app --host 127.0.0.1 --port 8000`

## Sohbet
`POST /v1/chat/completions`

```json
{"model":"sanor","messages":[{"role":"user","content":"Merhaba"}],"max_tokens":120}
```

Model ağırlıkları yoksa 503 döner. `train.py` ile önce eğitim yapılmalıdır.

## Hafıza
- `GET /v1/memory`
- `POST /v1/memory` gövde: `{"content":"Kaydedilecek not"}`
- `DELETE /v1/memory/{id}`
- `DELETE /v1/memory` tüm notları siler.

Hafıza şu sürümde bağımsız bir saklama alanıdır; sohbet istemine otomatik olarak eklenmez.

## API anahtarları ve yönetim
Önce `SANOR_ADMIN_TOKEN` ortam değişkenini ayarla. Sonra `Authorization: Bearer <admin-token>` başlığıyla:
- `POST /v1/keys` gövde: `{"label":"telefon"}`
- `GET /v1/keys`
- `DELETE /v1/keys/{id}`
- `GET /v1/admin/status`

Anahtar oluşturma yanıtındaki anahtar yalnızca bir kez gösterilir. Düz metin saklanmaz.

## Uygulama oluşturma
- `POST /v1/app-builder/projects` gövde: `{"name":"Not Defteri","package_name":"com.example.notes"}`
- `POST /v1/app-builder/projects/{project_id}/build`
- `GET /v1/app-builder/projects/{project_id}/apk`

Derleme ortamı Android SDK, Gradle ve önbelleğe alınmış Android Gradle Plugin gerektirir.
