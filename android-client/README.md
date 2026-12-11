# SANOR Android istemcisi

Bu klasör SANOR API'sine bağlanan yerel Android istemcisidir.

- Sohbet ve API sağlık kontrolü
- Kullanıcının sistem dosya seçicisiyle dosya seçmesi
- Android paylaşım menüsü
- Kamera uygulamasını açık kullanıcı eylemiyle açma

## Derleme

Android SDK platform 35, JDK 17 ve Android Gradle Plugin 8.7.3 gerekir:

```sh
gradle --offline assembleDebug
```

APK: `app/build/outputs/apk/debug/app-debug.apk`

Varsayılan API adresi aynı telefonda çalışan sunucu içindir: `http://127.0.0.1:8000`. Başka cihazdaki sunucu için ekrandaki adres alanına LAN adresini yaz. Bu geliştirme istemcisi HTTP cleartext kullanır; herkese açık sunucuya bağlanırken HTTPS tercih et.

Dosya ve kamera erişimi Android sistem arayüzleriyle kullanıcı tarafından başlatılır. Bu istemci diğer uygulamalara sınırsız veya gizli erişim sağlamaz.
