# Araştırma notu (12.12.2026): ücretsiz ses ve karakter

Henüz hiçbiri yayın hattında kullanılmıyor. Ses ya da karakter değişikliği kullanıcının onayına bağlı.

## Ücretsiz Türkçe ses (ElevenLabs kredisi biterse)
Kaynak: `https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models` (indirme: `.../releases/download/tts-models/<dosya>`).
Bu ortamdan Hugging Face'e erişilemiyor; GitHub sürüm dosyaları iniyor.

| Örnek | Model | Ayar | Lisans | Yazıya dökme eşleşmesi* |
|---|---|---|---|---|
| A | `sherpa-onnx-supertonic-3-tts-int8-2026-05-11` | sid 8, num_steps 10, speed 1.1, lang tr | model OpenRAIL-M | %97 |
| B | aynı | sid 7 | aynı | %97 |
| C (kalın) | aynı | sid 9 | aynı | %97 |
| - | `vits-piper-tr_TR-fettah-medium` | piper-tts | veri CC0 (model kartı) | %88 |
| - | `vits-piper-tr_TR-fahrettin-medium` | piper-tts | veri CC0 (model kartı) | %85 |

*Whisper-small ile aynı kısa metin; anlaşılırlık için kaba ölçü, ses güzelliğini ölçmez.

- Supertonic OpenRAIL-M ticari kullanıma izin veriyor, kullanım kısıtları var; sesin yapay zekâ olduğu belirtilmeli
  (açıklamaya "Seslendirme: yapay zekâ (Supertonic)").
- `piper tr_TR-dfki` ticari kullanıma kapalı (CC BY-NC-SA), kullanma. XTTS-v2 ve MMS de ticari değil.
- Kelime zamanları gelmiyor: kullanılacaksa altyazı zamanlaması cümle cümle üretimle ayrıca çıkarılmalı.

## Ücretsiz karakter paketi
`https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0` (CC0).
`addons/kaykit_character_pack_adventures/Characters/gltf/{Barbarian,Knight,Mage,Rogue,Rogue_Hooded}.glb`,
76 hazır hareket (Idle, Walking_A, Running_A, Cheer, Sit_*, Lie_*, ...). `bpy.ops.import_scene.gltf` ile açılıyor,
Cycles CPU'da 1280x800 bir kare yaklaşık 30 sn. Silah nesneleri `hide_render` ile gizlenir.

Sınırı: kıyafetler ortaçağ/fantastik (Roma ve Mısır'a uymuyor), yüz ifadesi değişmiyor.
Olası kullanım: ortaçağ konuları, ya da iskelet ve hareketlerini kendi kostümlerimizle kullanmak (henüz denenmedi).

## Kurulmayanlar
- `msitarzewski/agency-agents` (MIT): rol yazılı yönergeler; kanala yeni bir yetenek eklemiyor.
