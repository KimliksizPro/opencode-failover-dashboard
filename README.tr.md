# OpenCode Failover Dashboard

[![Türkçe](https://img.shields.io/badge/T%C3%BCrk%C3%A7e%20%F0%9F%87%B9%F0%9F%87%B7-README-green)](README.tr.md) [![English](https://img.shields.io/badge/English%20%F0%9F%87%AC%F0%9F%87%A7-README-green)](README.md) [![Telegram](https://img.shields.io/badge/Telegram-%F0%9F%92%AC%20yeb__dbm-26A5E4?logo=telegram&logoColor=white)](https://t.me/yeb_dbm)

[![💻 Windows EXE indir](https://img.shields.io/badge/Windows-EXE%20indir-0078D4?logo=windows&logoColor=white)](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Dashboard.exe) [![📱 Android APK indir](https://img.shields.io/badge/Android-APK%20indir-3DDC84?logo=android&logoColor=white)](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Panel.apk)

[OpenCode](https://opencode.ai) için yerel panel: sohbetlerinizdeki model kota, rate limit, API anahtarı veya başka bir sağlayıcı hatasına takıldığında otomatik olarak sıradaki çalışan modele geçer.

Her şey kendi makinenizde çalışır. Panel yalnızca yerel OpenCode sunucusuyla konuşur; verilerinizi üçüncü taraf bir servise asla göndermez.

![Panel görünümü](docs/dashboard.jpeg)

> **Durum:** deneysel. Kullandığı OpenCode HTTP API'si yukarıda hâlâ deneysel olarak işaretlendiği için OpenCode sürümleri arasında uç noktalar değişebilir.

## ✨ Özellikler

- 🔁 **Otomatik failover** – tüm son sohbetleri izler. Bir model hata verince, sizin belirlediğiniz sıradaki model boş bir oturumda test edilir ve hataya düşen sohbete uygulanır (modeli elle seçmiş olsanız bile). Gönderim öncesi veya hata yokken modeliniz değiştirilmez.
- 📨 **Gerçek yeniden deneme, kopya değil** – kota/limit hatasında yanıtlanmamış son kullanıcı mesajı geri alınır (revert) ve yeni modelle yeniden gönderilir. Tamamlanmış mesajlar asla tekrar gönderilmez. Failover sürerken siz daha yeni bir mesaj gönderdiyseniz eski mesaj tekrar gönderilmez.
- 🖼️ **Medyaya duyarlı failover** – hata alan mesajda fotoğraf, ses veya video eki varsa sıradaki model yalnızca medya destekleyenlerden seçilir. Gönder tuşuna basmadan önce modeliniz değiştirilmez; önce manuel seçtiğiniz model denenir.
- 🏷️ **Kalite puanları** – her modelde 0–100 arası tahmini kodlama kalite puanı gösterilir. Failover sırasını sürükle-bırak ile değiştirebilirsiniz.
- 🧠 **Kota hafızası** – kotaya takılan model o gün boyunca tekrar denenmez. Liste tamamen biterse kota işaretleri bir kez sıfırlanıp baştan denenir.
- ⚡ **Hazır yedek havuzu** – son 30 dk içinde çalışan modeller probe yapılmadan anında kullanılır; ikinci yedek arka planda hazırlanır. Hata taraması ~3 sn'de bir çalışır; cooldown diğer sohbetlerdeki yeni hataları bekletmez.
- 🌐 **TR / EN arayüz** – panelin en üstündeki 🇹🇷/🇬🇧 butonları tüm görünür metinleri değiştirir; tercihiniz tarayıcıda saklanır. Hata etiketleri (kota, rate limit, API anahtarı, erişim, model yok, sunucu hatası, zaman aşımı) sade ve seçili dilde gösterilir.
- 🔎 **Arama ve akıllı filtre** – model veya sohbet arayın; sadece ücretsiz/medya destekleyen modelleri gösterin. 📊 Üstteki KPI şeridi ve geçiş zaman çizelgesi durumu bir bakışta verir.
- 📱 **Mobil düzen** – telefonda sekmeli gezinme, ▲/▼ veya ☰ ile sıralama, büyük dokunma alanları. 🌙/☀️ tema seçici ve kısa bildirimler (toast) de var; tercihler tarayıcıda saklanır.
- 📱 **Telefon/LAN erişimi (isteğe bağlı)** – `--lan` ile başlatınca panelden ağınızdaki başka cihazlar da açabilir.
- 📦 **Ek bağımlılık yok** – yalnızca Python standart kütüphanesi.

## Gereksinimler

- Windows 10/11
- Python 3.10 veya daha yeni
- OpenCode masaüstü uygulaması (panel yerel OpenCode sunucusunu okur)

Yollar ve süreç yönetimi Windows'a özeldir. Çekirdek API mantığı taşınabilir olabilir ama kutudan çıktığı gibi desteklenmez.

## Hızlı başlangıç

1. OpenCode'u kurun ve başlatın. Yerel sunucu ve `~/.config/opencode/service.json` oluşması için en az bir sohbet açın.
2. Bu depoyu indirin veya klonlayın.
3. Çalıştırın:

   ```bat
   python opencode_dashboard.py
   ```

4. <http://localhost:8089> adresini açın.

### 🖱️ Tek tıkla Windows (EXE)

[Son sürüm v1.1 EXE](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Dashboard.exe) dosyasını indirip **çift tıklayın**. Python kurulumu, komut satırı veya bağımlılık gerekmez; panel tarayıcıyı kendisi açar, OpenCode kapalıysa onu da başlatır ve telefon erişimi (LAN) hazır gelir. Durum dosyası EXE'nin yanında tutulur.

Kaynak koddan yeniden derlemek isterseniz: `python -m PyInstaller --onefile --noconsole --name "OpenCode Dashboard" --icon docs/app_icon.ico dashboard_app.py`.

### 📲 Telefon (APK)

[Son sürüm v1.1 APK](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Panel.apk) dosyasını telefona indirip açın; "Bilinmeyen kaynaklardan yükleme" izni verip kurun. İlk açılışta PC'nin adresi sorulur (paneldeki 📲 düğmesinden QR ile de öğrenebilirsiniz); örn. `http://192.168.1.130:8089`. Adres menüden değiştirilebilir. PC'de dashboard'un açık ve aynı Wi-Fi'de olduğundan emin olun.

APK hata ayıklama anahtarıyla imzalıdır (Play Store için sürüm imzası gerekir). Kurulum istemiyorsanız panelde **📲 Telefondan aç** ile QR okutup tarayıcıdan **Ana ekrana ekle** de kullanabilirsiniz.

Panel OpenCode CLI'yı otomatik bulur:

1. `OPENCODE_CLI` ortam değişkeni
2. `%LOCALAPPDATA%\Programs\ai.opencode.desktop\resources\opencode-cli.exe`
3. `PATH` üzerindeki `opencode-cli`

Konsol penceresi olmadan başlatmak için `pythonw.exe`:

```bat
start "" pythonw opencode_dashboard.py
```

## 📖 Nasıl çalışır

1. İzleyici, yerel OpenCode sunucusunu (`http://127.0.0.1:<port>`) yoklar; oturum ve mesajları okur. `~/.config/opencode/service.json` içindeki Basic-auth şifresini kullanır; şifre yalnızca yerelde okunur, hiçbir yerde görüntülenmez veya iletilmez.
2. Hata algılandığında hataya düşen model işaretlenir ve sıradaki modeller boş bir geçici oturumda tek tek test edilir (düşük token maliyeti).
3. İlk çalışan model hataya düşen sohbete uygulanır. Son kullanıcı mesajı yanıtlanmamışsa geri alınır ve yeni modelle yeniden gönderilir.
4. Geçici test oturumları sonradan silinir. Yarım kalmış boş `dashboard-test` oturumları da açılışta ve her 5 dakikada bir temizlenir; yan menüde test sohbeti birikmez.

Panel yalnızca kendi oluşturduğu geçici oturumları siler; sohbetlerinizi silmez.

## Medya ve model seçimi

Panel mesaj gönderilirken modelinizi **değiştirmez**. Model yalnızca gerçek bir hata (kota, rate limit, 400 vb.) alındığında değişir; yani manuel seçtiğiniz modeli önce siz denersiniz.

Hata alan mesajda görsel/ses/video eki varsa failover yalnızca medya destekleyen modeller arasından seçim yapar. Seçilen model ekli mesajı yine kabul etmezse panel aynı çalışmada sıradaki medya destekleyen modele geçer; sizden işlem beklemez.

Failover sürerken elle başka bir model seçerseniz panel bu seçimi korur ve otomatik değişiklik yapmaz. Geçmiş bir tura ait eski hata, yeni gönderdiğiniz mesajın modelini asla değiştirmez.

## 🔒 Ağ erişimi ve güvenlik

- Panel varsayılan olarak yalnızca **127.0.0.1** dinler.
- Telefon/LAN erişimi için `--lan` (veya `DASHBOARD_HOST=0.0.0.0`) ile başlatın. Panelin **kimlik doğrulaması yoktur**; porta ulaşabilen herkes kontrol edebilir. Yalnızca güvendiğiniz özel ağda kullanın; gerekirse port açmak için depodaki firewall betiğini kullanın.
- Telemetri, analitik veya dış istek yoktur. Tek ağ trafiği yerel OpenCode sunucusunadır.
- Kimlik bilgileri yerel OpenCode ayarlarından okunur; hiçbir şey koda gömülü değildir.
- Yerel durum dosyası sohbet ID'leri ve oturum bilgisi içerir. `.gitignore` içinde listelidir ve kesinlikle commit edilmemelidir.

## Yapılandırma

| Ayar | Varsayılan | Açıklama |
| --- | --- | --- |
| `--lan` | kapalı | Tüm arayüzleri dinle (telefon/LAN erişimi) |
| `DASHBOARD_HOST` | `127.0.0.1` | Dinleme adresini ez |
| `OPENCODE_CLI` | otomatik | OpenCode CLI çalıştırılabilir dosyasının yolu |

Port: `8089`.

## Dosyalar

| Dosya | Amaç |
| --- | --- |
| `opencode_dashboard.py` | Panel, izleyici, failover mantığı, web arayüzü |
| `OpenCode-Dashboard-Opener.bat` | Paneli ve OpenCode'u konsolsuz başlatır |
| `dashboard_firewall.bat` / `.ps1` | LAN erişimi için isteğe bağlı Windows Firewall kuralı |
| `LICENSE` | MIT lisansı |

## Sınırlamalar

- Model kalite puanları tahmindir, resmi benchmark değildir.
- Otomatik failover model testleri sırasında az miktarda token harcayabilir.
- OpenCode HTTP API'si deneyseldir ve değişebilir.
- Panel OpenCode'u kontrol eder; çalıştırmadan önce kodu inceleyin.

## 📄 Lisans

MIT. Bkz. [LICENSE](LICENSE).

---

[![💬 Telegram'dan yazın](https://img.shields.io/badge/Telegram%27den%20yaz%C4%B1n-%F0%9F%92%AC%20%40yeb__dbm-26A5E4?logo=telegram&logoColor=white)](https://t.me/yeb_dbm)

> 🧠 Bu proje vibecoding ile geliştirildi.
