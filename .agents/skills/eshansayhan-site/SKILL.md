---
name: eshansayhan-site
description: >-
  Maintenance, SEO, Schema.org JSON-LD, PWA, and GitHub Pages publishing rules
  for the eshansayhan.github.io static portfolio and digital identity site.
  Use whenever adding, editing, or auditing HTML pages, metadata, sitemaps,
  service workers, or structured data in this repository.
---

# Eshan Sayhan Site Maintenance Skill

Bu skill, `eshansayhan.github.io` statik GitHub Pages projesinde yeni sayfa eklerken, mevcut sayfaları düzenlerken veya teknik SEO/altyapı bakımı yaparken uyulması gereken standartları tanımlar.

## 1. Temel Mimari Kurallar
- Proje saf **HTML / CSS / JS** ile GitHub Pages üzerinde (`.nojekyll`) yayınlanır. **PHP veya sunucu taraflı kod ekleme.**
- Tüm yeni/düzenlenen HTML sayfaları kök dizindeki `style.css` ve `main.js` dosyalarını kullanmalıdır (özel mini oyunlar/alt uygulamalar hariç, örn. `ArrowEscape/`).
- Dahili sayfa linklerinde uzantısız GitHub Pages temiz URL'lerini (`about`, `music`, `blog`, `galeri`, `links`, `iletisim`) tutarlı kullan; **var olmayan klasörlere (`/en/` vb.) veya boş `href="#"` hedeflerine link verme.**
- Görsellerde tutarlı dosya adı kullan (`EshanSayhan.jpeg`).

## 2. Zorunlu `<head>` Standardı
Her içerik HTML sayfasında aşağıdakiler **tek bir kez** bulunmalıdır:
1. `<meta charset="UTF-8">` ve `<meta name="viewport" content="width=device-width, initial-scale=1.0">`
2. Benzersiz `<title>` ve `<meta name="description" content="...">`
3. `<link rel="canonical" href="https://eshansayhan.github.io/...">`
4. Open Graph etiketleri (`og:type`, `og:url`, `og:title`, `og:description`, `og:image`)
5. Tekil Google Analytics 4 (GA4) kodu: **`G-1L4CTETSHD`** (asla `G-XXXXXXXXXX` placeholder bırakma ve aynı sayfaya birden fazla `gtag` bloğu ekleme)
6. `manifest.json` ve `rss.xml` bağlantıları
7. `<script src="main.js" defer></script>`

> **Yasak:** `ads.txt` veya `app-ads.txt` içeriğini asla `<head>` içine düz metin olarak yapıştırma; yalnızca ilgili `.txt` dosyalarında tut.

## 3. HTML ve UI Kuralları
- Her sayfada `id="site-search"` **en fazla 1 kez** bulunmalıdır (yalnızca üst menüde). Footer'a aynı `id` ile ikinci bir arama kutusu ekleme.
- Yeni bir sayfa eklendiğinde `main.js` içindeki arama anahtar kelimelerini ve gerekirse `nav-menu` bağlantılarını güncelle.
- Dış sosyal medya/platform bağlantılarında her zaman `target="_blank" rel="noopener"` kullan ve doğrulanmış `sameAs` URL'lerini tercih et:
  - Spotify: `https://open.spotify.com/intl-tr/artist/5vrt0Tlu4QXZ30T45QVbnP`
  - Apple Music: `https://music.apple.com/tr/artist/eshan-sayhan/1661555386`
  - YouTube: `https://www.youtube.com/@eshansayhan`
  - SoundCloud: `https://soundcloud.com/eshansayhan`
  - Instagram: `https://www.instagram.com/eshansayhan`
  - TikTok: `https://www.tiktok.com/@eshansayhan`
  - GitHub: `https://github.com/eshansayhan`
  - IMDb: `https://www.imdb.com/name/nm14363666/`

## 4. Schema.org / JSON-LD Kuralları
- Tüm JSON-LD blokları geçerli JSON olmalıdır (`json.loads` ile doğrula).
- Ana `Person` / `Artist` varlığı için sabit `@id` kullan: `https://eshansayhan.github.io/#eshan-sayhan`.
- **Self-serving `aggregateRating` ekleme** (ör. `LocalBusiness` üzerinde kendi kendine verilen sahte puan/yorum sayısı Google Rich Results politikalarına aykırıdır).
- `sameAs` dizisine yalnızca doğrulanmış, aktif ve canlı profilleri ekle.

## 5. PWA ve Sitemap Otomasyonu
- `sw.js` dosyasındaki önbelleğe alınan dosyalar değiştiğinde `CACHE_NAME` sürümünü (`v2` -> `v3`) artır.
- Yeni HTML sayfası eklendiğinde veya silindiğinde `python generate_sitemap.py` çalıştırarak `sitemap.xml` dosyasını güncelle (GitHub Actions workflow'u `.github/workflows/sitemap.yml` konumundadır).
- Doğrulama dosyaları (`googlef4087a9e005524eb.html`), `404.html` ve şablonlar (`profile_template.html`) `sitemap.xml` dışında tutulur.

## 6. Değişiklik Sonrası Kontrol Listesi
Her toplu düzenlemeden sonra mutlaka kontrol et:
1. Tüm `<script type="application/ld+json">` blokları hatasız parse ediliyor mu?
2. `G-XXXXXXXXXX`, çoklu GA4 bloğu veya `ads.txt` sızıntısı var mı?
3. Yinelenen `id="site-search"`, kırık `/en/` linki veya boş `href="#"` var mı?
4. Tüm `.xml` ve `.json` dosyaları geçerli mi?
5. `sitemap.xml` güncel mi?
