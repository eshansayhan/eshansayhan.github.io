# `txt/` Klasörü Nasıl Kullanılır?

Bu klasör sitenin **otomatik yazı ve sayfa yönetim merkezidir**.

## 1. Ana Sayfa Yazılarını Değiştirme
- `txt/index.txt` dosyasını açıp `AD:`, `UNVAN:`, `BIO:`, `TAKIPCI:`, `DINLENME:`, `RANK:`, `POBI_BASLIK:`, `POBI_ACIKLAMA:` satırlarını düzenle.
- Değişiklikler otomatik olarak `index.html` dosyasına işlenir.

## 2. Yeni Sayfa Oluşturma (Örn: `123.txt`)
Bu klasöre herhangi bir `.txt` dosyası at (örneğin `123.txt`). Sistem otomatik olarak **`123.html`** sayfasını oluşturur ve site menüsü/araması/sitemap içine ekler!

### Örnek `123.txt` içeriği:
```text
BASLIK: Benim Yeni Sayfam
ACIKLAMA: Arama motorlarında görünecek kısa açıklama
RESIM: images/pobi.png

---

Buraya istediğin yazıyı yazabilirsin.

## Alt Başlık
Çift diyez (##) ile alt başlık oluşturabilirsin.
```

> Üstteki `BASLIK:` / `ACIKLAMA:` / `---` kısmını yazmasan bile sorun olmaz; düz yazı atarsan dosya adı başlık olarak kullanılır.

## 3. Otomatik Görsel Algılama (`images/`)
`images/` klasörüne yeni bir resim (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.avif`) attığında sistem onu otomatik algılar ve:
- `index.html` ve `galeri.html` içindeki **Fotoğraf Galerisi**'ne ekler.
- `sitemap-images.xml` dosyasını günceller.

## 4. Manuel Çalıştırma (Yerelde)
```bash
python scripts/build_from_txt.py
```

GitHub üzerinde ise `txt/` veya `images/` klasörüne dosya yüklediğinde **`.github/workflows/sync-content.yml`** otomatik çalışıp sayfaları ve galeriyi günceller.
