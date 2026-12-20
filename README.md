# Eshan Sayhan — Dijital Kimlik & Web Sitesi (`eshansayhan.github.io`)

`eshansayhan.github.io`, saf HTML, CSS ve JavaScript ile geliştirilmiş, **GitHub Pages** üzerinde barındırılan kişisel portföy, müzik, video ve **Semantic Web / Entity (Knowledge Graph)** odaklı web sitesidir.

---

## 📁 Proje Yapısı

```text
eshansayhan.github.io/
├── .agents/skills/eshansayhan-site/SKILL.md   # AI bakım & SEO standartları skill'i
├── .github/workflows/
│   ├── sitemap.yml                            # Otomatik sitemap.xml üretimi
│   └── lighthouse.yml                         # Lighthouse CI kontrolü
├── .well-known/assetlinks.json                # Android App Links doğrulaması
├── ArrowEscape/                               # HTML5/JS mini oyun (Arrow Escape)
├── index.html                                 # Ana sayfa (profil, FAQ, kartlar, JSON-LD)
├── about.html / bio.html                      # Biyografi ve hakkımda
├── music.html                                 # Müzik ve streaming platformları
├── videolar.html / tiktok*.html / instagram.html / imdb.html
├── blog.html / galeri.html / links.html / iletisim.html / destek.html
├── gizlilik-politikasi.html / cerez-politikasi.html / kullanim-sartlari.html / kvkk.html
├── style.css                                  # Ortak stil dosyası (dark/light tema)
├── main.js                                    # SW kaydı, tema, lightbox, arama, reveal
├── sw.js                                      # Service Worker (PWA, cache-v2)
├── manifest.json                              # PWA manifest
├── sitemap.xml / sitemap-*.xml / rss.xml / feed.xml
├── robots.txt / ads.txt / app-ads.txt / humans.txt / llms.txt
├── generate_sitemap.py                        # sitemap.xml üreteci
├── fix_schema.py                              # JSON-LD temizlik yardımcısı
└── ROADMAP.md                                 # Teknik & içerik yol haritası
```

---

## ✨ Özellikler

- **Saf Statik Mimari:** Derleme adımı gerektirmeden GitHub Pages (`.nojekyll`) üzerinde doğrudan çalışır.
- **SEO & Semantic Web:** `Person` / `Artist` / `FAQPage` JSON-LD şemaları (`@id: https://eshansayhan.github.io/#eshan-sayhan`), canonical URL'ler, Open Graph etiketleri, RSS/Atom ve çoklu XML site haritaları (`sitemap.xml`, `sitemap-images.xml`, `sitemap-videos.xml`, `sitemap-news.xml`).
- **PWA Desteği:** `manifest.json` ve sürüm temizleme (`activate`) destekli `sw.js`.
- **Kullanıcı Deneyimi:** Dark/Light tema değiştirici (`localStorage`), scroll-reveal animasyonları, galeri lightbox, çerez onay bandı ve site içi hızlı arama yönlendirmesi.
- **Analytics:** Tekil Google Analytics 4 (`G-1L4CTETSHD`) entegrasyonu.

---

## 🚀 Yerel Önizleme & Bakım

### Yerel olarak çalıştırma
```bash
python -m http.server 8000
# Tarayıcı: http://localhost:8000
```

### Sitemap güncelleme
```bash
python generate_sitemap.py
```

### Otomatik İş Akışları (GitHub Actions)
- `.github/workflows/sitemap.yml`: `main` dalına her push sonrasında `sitemap.xml` dosyasını otomatik günceller.
- `.github/workflows/lighthouse.yml`: Lighthouse CI ile performans/SEO denetimi çalıştırır.

---

## 🛠️ Yapılan Son Düzeltmeler

- `index.html` `<head>` içine sızmış `ads.txt` satırı kaldırıldı.
- Tüm HTML sayfalarındaki çift/placeholder GA4 etiketleri (`G-XXXXXXXXXX`) temizlenip tekil `G-1L4CTETSHD` yapısına geçirildi.
- 15 sayfadaki yinelenen footer `id="site-search"` alanları temizlendi.
- Mevcut olmayan `/en/` ve `en/...` kırık dil bağlantıları ile `hreflang` etiketleri kaldırıldı.
- `index.html`, `about.html`, `music.html` ve `blog.html` sayfalarındaki ölü `href="#"` bağlantıları gerçek platform/sayfa URL'leriyle değiştirildi.
- Google Rich Results politikalarına aykırı self-serving `aggregateRating` alanları 15 sayfanın `LocalBusiness` JSON-LD şemasından temizlendi.
- Eksik `canonical` ve `meta description` etiketleri tamamlandı.
- `main.js` (null check, `keydown`, genişletilmiş arama, hızlı sayfa geçişi), `sw.js` (`v2` + `activate` cache temizliği), `fix_schema.py` (taşınabilir göreli yol) ve `generate_sitemap.py` (doğrulama/şablon hariç tutma) güncellendi.
- `sitemap.yml` ve `lighthouse.yml` `.github/workflows/` dizinine uygun biçimde oluşturuldu.

---

## 🧭 Yol Haritası

Planlanan sonraki adımlar için [ROADMAP.md](ROADMAP.md) dosyasına göz atabilirsiniz.

---

## 📄 Lisans & Haklar

© 2026 Eshan Sayhan. Tüm hakları saklıdır.
