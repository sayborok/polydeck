# Polydeck

[English](../README.md) · **Türkçe** · [Español](README.es.md) · [Русский](README.ru.md)

Bilgisayarınızda kurulu yerel **Blender**’ı arka planda (headless) çalıştırarak yapılandırılmış metin promptlarından veya çok açılı referans görsellerden 3D model üreten, inceleyen, revize eden ve dışa aktaran açık kaynaklı web stüdyosu.

![Polydeck Studio](assets/polydeck-cabin-tr.png)

İki farklı modda çalışır:
- **Prompt Aktarımı (API anahtarı gerektirmez):** Blender sürümünüze özel yapılandırılmış bir prompt oluşturur; Gemini, ChatGPT veya Claude’da sorup aldığınız Python çıktısını Polydeck’e yapıştırarak yerelde 3D model üretirsiniz.
- **Doğrudan API:** Kendi API anahtarınızla (Gemini, OpenAI, Anthropic, OpenRouter) veya yerel Ollama ile tek tıkla üretim — canlı model listesi çekme, görsel öz-eleştiri ve otomatik hata onarım döngüsüyle.

---

## Özellikler

- **Headless Blender Motoru** — Windows, macOS ve Linux’ta kurulu Blender’ı (3.6, 4.x, 5.x) otomatik algılar; `.glb` ve `.blend` çıktılarını üretir.
- **Sürüm Bağımsız `meshkit` SDK** — Blender 3.6, 4.x ve 5.x arasındaki `Principled BSDF` ve shading farklarını soyutlar.
- **AST Güvenlik Sandbox’ı** — Çalıştırmadan önce Python kodunu statik analizden geçirir; dosya sistemi, ağ ve kabuk çağrılarını (`os`, `subprocess`, `open`, `eval`, `exec`) engeller.
- **Canlı 3D Viewport** — Three.js tabanlı 60 FPS önizleme; Kaplamalı / Tel Kafes / Normaller modları, stüdyo ışıkları, ızgara, otomatik döndürme ve mesh metrikleri.
- **5 Hazır Örnek Model** — Tek tıkla test edilebilir şablonlar (`Ceramic Vessel`, `Architect Desk Lamp`, `Retro Espresso Machine`, `Low-Poly Pine Cabin`, `Voxel Mini Mech`).
- **Sahne Ağacı & Canlı Materyal Düzenleyici** — Modeldeki parçaları tek tek gizleyip gösterme; ana renk, pürüzlülük ve metalik değerlerini canlı değiştirme.
- **Parametrik Slider’lar (`# @param`)** — Script üstünde `# @param ad varsayılan min maks` tanımlayarak ölçü ve segmentleri arayüzden anında düzenleme.
- **Mesh Sağlık Kontrolü** — Manifold, serbest nokta, sıfır alanlı yüzey ve üçgen analizi; 3D baskı (`.stl`) ve oyun motoru uyumluluk göstergesi.
- **4 Açılı Stüdyo Render & Thumbnail** — Yerel proje geçmişi için otomatik izometrik önizleme ve isteğe bağlı İzometrik, Ön, Yan, Üst PNG render.
- **Çok Açılı Image-to-3D & Görsel Öz-Eleştiri** — Ön, Yan ve Üst referans görsel yükleme; Doğrudan API modunda render üzerinden 1 tur otomatik görsel iyileştirme.
- **Paylaşılabilir `.polydeck.json` & Blender Live Link** — Prompt + kod paketlerini dışa/içe aktarma ve `addon/polydeck_bridge.py` eklentisiyle açık Blender sahnesine canlı senkronizasyon.
- **4 Dil Desteği** — İngilizce, Türkçe, İspanyolca ve Rusça tam arayüz desteği.

---

## Kurulum

```bash
# 1. Backend kurulumu
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt

# 2. Frontend derlemesi
cd frontend && npm install && npm run build && cd ..

# 3. Polydeck'i başlat (http://127.0.0.1:8000 açılır)
python run.py
```

Windows’ta doğrudan `start.bat` dosyasına çift tıklayabilirsiniz.

---

## Testler

```bash
pytest backend/tests -v
```

---

## Lisans

MIT
