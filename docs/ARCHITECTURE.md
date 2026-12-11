# SANOR mimarisi

SANOR-AI, hazır bir temel modeli kullanmadan eğitilmek üzere tasarlanmış bir araştırma prototipidir.

## Bileşenler
- **BRAIN** — `sanor/model.py`: rastgele başlatılan decoder-only Transformer.
- **LEARN** — `train.py`: UTF-8 bayt verisi üzerinde next-token eğitim döngüsü.
- **MEMORY** — `sanor/memory.py`: SQLite tabanlı, kullanıcı tarafından eklenip silinebilen notlar.
- **API** — `main.py`: FastAPI sohbet ve durum uç noktaları.
- **KEYS / ADMIN** — `sanor/auth.py`, `sanor/admin.py`: hash saklanan API anahtarları ve yönetici durumu.
- **APP BUILDER** — `sanor/app_builder.py`: sabit Android şablonu üretir ve uygun ortamda debug APK derler.
- **CONTROL** — `sanor/control.py`: Android istemcisinin izinli entegrasyon kataloğu.
- **STUDIO** — `sanor/studio.py`: güvenli proje listeleme ve dosya doğrulama.

## Önemli sınırlar
Bu mimari tamamlanmış bir büyük dil modeli değildir. Byte tokenizer Türkçe için verimsizdir ve küçük Transformer kendi başına yeterli dil becerisi taşımaz. Gerçek yetenek için büyük, lisansı uygun veri ve ciddi GPU eğitimi gerekir. Hafıza uç noktaları şu sürümde sohbet bağlamına otomatik eklenmez. API anahtarları yönetimi sunulmuştur; anahtar doğrulaması `SANOR_REQUIRE_API_KEY=1` ile açılır. Android uygulama erişimi sadece açık kullanıcı izniyle mümkündür; Android sandbox'ı aşılamaz.

## Güvenlik ayarları
- `SANOR_ADMIN_TOKEN`: yönetici uç noktaları ve API anahtarı üretimi için uzun, gizli token.
- `SANOR_REQUIRE_API_KEY=1`: sohbet ve oluşturma/derleme uç noktalarında API anahtarı zorunlu olur.
- `SANOR_KEYS_FILE`: hash'lenmiş anahtar kayıtlarının dosya yolu.
- `SANOR_MEMORY_DB`: SQLite hafıza dosyasının yolu.
