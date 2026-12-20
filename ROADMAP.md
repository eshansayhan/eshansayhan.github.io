# ROADMAP — `eshansayhan.github.io`

Bu yol haritası, sitenin teknik kalitesini, SEO/Knowledge Graph gücünü ve içerik olgunluğunu adım adım artırmak için hazırlanmıştır.

---

## ✅ Faz 1 — Kritik Hata ve SEO Temizliği (Tamamlandı)
- [x] `index.html` `<head>` içindeki `ads.txt` satır sızıntısının kaldırılması
- [x] GA4 etiketlerinin tekilleştirilmesi (`G-1L4CTETSHD`) ve `G-XXXXXXXXXX` placeholder'larının temizlenmesi
- [x] Yinelenen `id="site-search"` HTML ID hatalarının giderilmesi (15 sayfa)
- [x] Kırık `/en/` bağlantılarının ve `hreflang` etiketlerinin temizlenmesi (22 sayfa)
- [x] Ölü `href="#"` linklerinin gerçek profil/sayfa URL'leriyle değiştirilmesi
- [x] Google politikalarına aykırı `LocalBusiness` `aggregateRating` bloklarının kaldırılması (15 sayfa)
- [x] Eksik `canonical` ve `meta description` etiketlerinin tamamlanması
- [x] `main.js` hata düzeltmeleri, `keydown` geçişi ve arama anahtar kelimelerinin genişletilmesi
- [x] `sw.js` cache sürümleme (`v2`) ve `activate` ile eski cache temizliği
- [x] `fix_schema.py` taşınabilir yol düzeltmesi ve `generate_sitemap.py` hariç tutma listesi
- [x] GitHub Actions iş akışlarının `.github/workflows/` altına taşınması (`sitemap.yml`, `lighthouse.yml`)
- [x] Proje bakım skill'inin oluşturulması (`.agents/skills/eshansayhan-site/SKILL.md`)

---

## 🔧 Faz 2 — Depo Temizliği & Kod Tutarlılığı (Kısa Vade)
- [ ] Kök dizindeki gereksiz/artık dosyaları gözden geçirip silmek (onay sonrası):
  - `hfstream`, `images`, `test` (1 byte boş dosyalar)
  - `index.php` (GitHub Pages PHP çalıştırmaz)
  - Kök dizindeki eski `sitemap.yml` ve `lighthouse.yml` (kopyaları `.github/workflows/` içinde)
  - Kök dizindeki `assetlinks.json` (resmi konum `.well-known/assetlinks.json`)
  - Yinelenen görsel `eshan-sayhan.jpeg` vs `EshanSayhan.jpeg` (tek dosya adı standartlaştır)
- [ ] `bio.html`, `tiktok-video-1.html`, `tiktok-video-2.html`, `tiktok-video-3.html` sayfalarına ortak `style.css` ve `main.js` düzenini bağlamak
- [ ] `app.js` içindeki `BURAYA_URL_GELECEK` Google Apps Script URL'sini yapılandırmak veya kullanılmıyorsa kaldırmak
- [ ] `profile_template.html` içindeki şablon yer tutucularını (`{{WEBSITE}}`) ayrı bir `templates/` klasörüne taşımak
- [ ] `lighthouse.yml` için kökte `.lighthouserc.json` yapılandırması eklemek (aksiyonun sıfır hatayla çalışması için)

---

## 🎨 Faz 3 — Performans, PWA ve UI/UX İyileştirmeleri (Orta Vade)
- [ ] `manifest.json` için gerçek `192x192` ve `512x512` PNG ikonları (ve `maskable` ikon) üretmek
- [ ] Profil ve galeri görsellerini WebP/AVIF formatına dönüştürüp `loading="lazy"` ve `width`/`height` eklemek
- [ ] `main.js` içindeki basit `if/else` arama yerine tüm sayfaları indeksleyen hafif bir JSON arama (`search-index.json`) eklemek
- [ ] `blog.html` için gerçek blog yazısı sayfaları (`blog/*.html`) ve `rss.xml` / `feed.xml` senkronizasyonu
- [ ] `sw.js` içine offline fallback sayfası (`offline.html`) eklemek

---

## 🌐 Faz 4 — Knowledge Graph & Çoklu Dil (Uzun Vade)
- [ ] Gerçek `/en/` İngilizce sayfalarını oluşturup yalnızca mevcut olan sayfalara `hreflang="en"` ve `x-default` eklemek
- [ ] Wikidata Q-ID, MusicBrainz Artist ID ve ISNI gibi doğrulanmış otorite kimliklerini edindikçe JSON-LD `sameAs` ve `identifier` alanlarına eklemek
- [ ] Google Search Console, Bing Webmaster Tools ve Yandex Webmaster'da tüm güncel sitemap'leri doğrulamak
- [ ] `ArrowEscape/` mini oyununu ana navigasyondan görünür hale getirmek ve ayrı `og:image` / `meta description` ile zenginleştirmek
- [ ] CI'a otomatik HTML/JSON-LD/kırık link doğrulama adımı (`.github/workflows/validate.yml`) eklemek
