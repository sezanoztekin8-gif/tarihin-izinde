# Tarihin İzinde: günlük video görevi

Kullanıcının isteği (12.12.2026, sohbette): **her gün 1 video, saat 18:00 (Europe/Istanbul), sormadan paylaş.**
Kanal: YouTube "TARİHİN İZİNDE" (Windsor.ai youtube hesabı `143151`). Kullanıcıyla Türkçe konuş.

Görev her gün **18:07**'de çalışır (kullanıcı 11:00 civarı bir saat istemiyor). Bugünün videosunun yayınlandığını
kontrol eder, **ertesi günün** videosunu yükleyip saat 18:00'e zamanlar.

## Kesin kurallar
- Yalnızca ücretsiz araçlar. Paket, abonelik, kredi satın alma yok. `muapi_*` (Clodu) araçlarını kullanma.
- Yalnızca bu kanala yükle. Başka hesaplara (Instagram, TikTok) dokunma. Mevcut videoları silme, değiştirme.
- Depo herkese açık: token, şifre, imzalı bağlantı, kişisel bilgi ekleme.
- Fıstık & Tarçın pilot videosu asla yayınlanmaz.
- Windsor planı günde **1 yükleme** veriyor (sıfırlanma: 11:00 İstanbul, yazın 10:00).
- Bir adım engellenirse (indirme, push, yükleme) dolanma yolu arama; dur ve kullanıcıya kısaca bildir.
- Sesi olmayan veya kontrolü geçmeyen videoyu yayınlama.

## Her çalışmada
Yeni video yapacaksan önce `.claude/skills/tarih-shorts/SKILL.md` kontrol listesini oku (bu dosyayla çelişirse bu dosya geçerli).

1. Depoyu klonla (herkese açık). Yazma için `add_repo` (sezanoztekin8-gif/tarihin-izinde, access push).
2. Önce Windsor `get_data` (youtube, 143151; alanlar `video_title`, `privacy_status`) ile yayın saati geçmiş videoların
   `public` olduğunu kontrol et; hâlâ `private` olan varsa kullanıcıya bildir.
   Sonra `yayin_takvimi.md` oku. **Yüklenmeyi bekleyen hazır video varsa yalnızca en erken tarihli olanı yükle** (adım 9-10), yeni video yapma.
3. Yoksa hedef tarih = takvimdeki son tarihten sonraki gün (en erken yarın). Son tarih bugünden 2 günden fazla ilerideyse bir şey yapma.
4. Ses kredisi: `account_get_usage` (1 karakter ≈ 1 kredi). Kullanıcı 12.12.2026'da **30-40 saniyelik** video istedi:
   metin 420-490 karakter. Kalan kredi 420'nin altındaysa dur ve bildir; videoyu kendiliğinden kısaltma ya da
   başka sese geçme (karar kullanıcının).
5. Konu: takvimde olmayan bir tarih / antik çağ konusu. Her bilgiyi en az 2 güvenilir kaynaktan doğrula
   (müze, UNESCO, üniversite, hakemli yayın). Teoriyi "bir teoriye göre" diye söyle. Kaynakları takvime yaz.
6. Metin: **ilk 3 saniye her şey** (kullanıcının en çok önem verdiği şey): izleyiciyi "devamında ne olacak?" dedirten
   şaşırtıcı bir olayla başla (ör. "Fırıncı ekmeği fırına koydu... ve bir daha alamadı!"), ilk karede büyük yazı ve hareket
   olsun. Kısa cümleler, sonda soru. Sayıları yazıyla yaz.
7. Ses: `creative_generate_speech`, voice_id `TjttUIReS7ilMpFyC37H` (Mustafa), model `eleven_v4`,
   metnin başına `[excited]`, generations_count 1, **tek çağrı** (tekrar çağırmak yeniden kredi harcar).
   `creative_get_flow_run_status` ile indirme adresini ve kelime zamanlarını al, `curl` ile `<iş>/ses_ana.mp3` olarak indir.
8. Video (1080x1920, 30 fps):
   - `pip install bpy==5.3.1 cairocffi opencv-python-headless numpy scipy pillow`; yazı tipleri Anton ve Poppins
     (`/usr/share/fonts/truetype/google-fonts`).
   - 3B sahneler: `videolar/sahneler.py` örnek. Yeni video için `videolar/<tarih>/` altında yeni dosya yaz
     (`motor/lib.py`, `motor/model.py` kullan). Önce `ONIZ=1` ön izleme yap, karelere bak, sonra tam render:
     `PLATE=<iş>/plate python3 sahneler.py <ad>`.
   - Kurgu: `motor/seri.py` + `motor/kurgu.py`; en güncel şablon `videolar/2026-12-16` ... `2026-12-20`
     (`sahne.py` 3B sahneler, `video.py` kurgu, `anlatim.json` ses dizilimi). İlk kare dikkat çekici olsun.
   - Ses dosyasından anlatım: `<iş>/ses_ana.mp3` + `anlatim.json` (kelime zamanları) ->
     `python3 motor/anlatim.py <anlatim.json> <iş>`; sonra `python3 videolar/<tarih>/video.py <iş>` -> `<iş>/son.mp4`
     (müzik ve karışım içinde). Deneme karesi: `--t=1.2 --t=3.4`.
   - Tam render'dan önce `--t=saniye` ile deneme kareleri çiz ve bak.
9. Kontrol: ffmpeg hatasız çözüyor, süre doğru, ~-14 LUFS, tepe < -1 dB, kontak sayfası gözle bakıldı.
   Ses dinlenemez; mümkünse yazıya döküp metinle karşılaştır (sherpa-onnx whisper-small, GitHub
   k2-fsa/sherpa-onnx "asr-models" sürümü).
10. Yayınla:
    - Kopyayı küçült: `ffmpeg -i son.mp4 -c:v libx264 -crf 23 -preset veryfast -c:a copy -movflags +faststart yayin.mp4` (< 100 MB, tercihen < 15 MB).
    - `yayin` dalına `<tarih>.mp4` olarak ekle ve push et (çalışma ağacını değiştirmeden):
      ```
      git fetch origin +yayin:refs/remotes/origin/yayin
      h=$(git hash-object -w yayin.mp4)
      t=$( (git ls-tree origin/yayin; printf '100644 blob %s\t<tarih>.mp4\n' $h) | git mktree)
      c=$(git commit-tree $t -p origin/yayin -m "Video <tarih>")
      git push origin $c:refs/heads/yayin
      ```
    - Windsor `execute_action` youtube `upload_video`: video_url
      `https://raw.githubusercontent.com/sezanoztekin8-gif/tarihin-izinde/yayin/<tarih>.mp4`,
      title (en fazla 100 karakter, içinde **"elevenlabs.io"** olmalı).
      **Açıklama ve etiket her videoda zorunlu:** açıklama = 1-2 cümle merak uyandıran özet + izleyiciye soru +
      "Seslendirme: elevenlabs.io" + 4-5 hashtag (#shorts #tarih ...); tags = konuyla ilgili 7-12 Türkçe etiket.
      Video `publish_at` saatinde kendiliğinden **herkese açık** olur (o ana kadar private görünmesi normaldir).
      category_id "27", made_for_kids false, privacy_status "private",
      publish_at "<tarih>T18:00:00+03:00". Hata alırsan aynı videoyu körlemesine tekrar yükleme; önce kanalda var mı bak.
11. `yayin_takvimi.md` güncelle (durum, video kimliği), kodu ve takvimi `main`'e commit + push et.
