# Güvenlik

- Yönetici uç noktaları varsayılan olarak kapalıdır; `SANOR_ADMIN_TOKEN` olmadan anahtar üretilemez.
- API anahtarları düz metin değil SHA-256 özeti olarak saklanır. Oluşturulan anahtar yalnızca bir kez yanıt içinde gösterilir.
- `SANOR_REQUIRE_API_KEY=1` etkinleştirildiğinde sohbet, APK oluşturma/derleme ve hassas API yolları Bearer anahtarı ister.
- Android cihaz entegrasyonları gizli uygulama erişimi sağlamaz. Kamera, dosya seçimi ve uygulama açma gibi eylemler Android istemcisinde sistem izinleri ve kullanıcı onayıyla yürütülmelidir.
- Studio, rastgele komut veya shell çalıştırma uç noktası sunmaz.
- Üretim sunucusunda HTTPS, güçlü yönetici tokenı, yedekleme ve erişim sınırlandırması kullan.
