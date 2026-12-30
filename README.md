# Promo Jujur

Situs independen yang membandingkan promo minimarket dengan harga di toko lain.

Situs live: https://agungcellcom.github.io/promo-jujur/

Sitemap: https://agungcellcom.github.io/promo-jujur/sitemap.xml

## Artikel baru mingguan

Dari root repositori, jalankan `scripts/new_post.py`. Skrip ini:

1. membuat `/<slug>/index.html` dengan desain yang sama seperti artikel yang sudah ada
2. menambahkan kartu di daftar beranda, artikel terbaru di atas
3. memperbarui `sitemap.xml`

Semua argumen di bawah wajib, kecuali yang ditandai opsional.

```bash
python3 scripts/new_post.py \
  --slug cek-promo-alfamart-awal-januari-2027 \
  --title "Cek Promo Alfamart 1–7 Januari 2027: Mana yang Beneran Murah?" \
  --description "Rekap promo Alfamart awal Januari 2027 dibanding harga toko lain." \
  --date 2027-01-07 \
  --verdict "Cek Promo Mingguan" \
  --featured-image media/cek-promo-alfamart-awal-januari-2027.svg \
  --body-file /tmp/isi-artikel.html
```

Isi artikel juga bisa diberikan langsung:

```bash
python3 scripts/new_post.py \
  --slug cara-bandingkan-harga-satuan \
  --title "Cara Membandingkan Harga per Gram" \
  --description "Hitung harga per 100 g sebelum memutuskan promo mana yang lebih hemat." \
  --date 2027-01-08 \
  --verdict "Tips Belanja" \
  --featured-image media/cara-bandingkan-harga-satuan.svg \
  --body "<p>Bandingkan ukuran yang sama, lalu hitung harga per 100 g.</p>"
```

### Argumen

| Argumen | Wajib | Keterangan |
| --- | --- | --- |
| `--slug` | ya | huruf kecil, angka, dan tanda hubung. Halaman ditulis ke `/<slug>/index.html` |
| `--title` | ya | judul artikel |
| `--description` | ya | meta description dan teks kartu beranda |
| `--date` | ya | `YYYY-MM-DD` |
| `--verdict` | ya | label kartu dan artikel, misalnya `Cek Promo Mingguan` atau `Tips Belanja` |
| `--featured-image` | ya | path gambar, misalnya `media/nama-artikel.svg`. Path file di luar repo akan disalin ke `media/` |
| `--body` | salah satu | HTML isi artikel |
| `--body-file` | salah satu | file HTML isi artikel |
| `--excerpt` | tidak | teks kartu beranda. Default: `--description` |
| `--week-range` | tidak | jika diisi bersama hitungan di bawah, artikel menampilkan kotak ringkasan mingguan |
| `--good-count` | tidak | jumlah produk Beneran Murah |
| `--fair-count` | tidak | jumlah produk Wajar |
| `--fake-count` | tidak | jumlah produk Promo Semu |
| `--force` | tidak | timpa artikel, kartu, dan entri sitemap yang sudah ada untuk slug itu |

Contoh artikel mingguan dengan ringkasan:

```bash
python3 scripts/new_post.py \
  --slug cek-promo-alfamart-awal-januari-2027 \
  --title "Cek Promo Alfamart 1–7 Januari 2027: Mana yang Beneran Murah?" \
  --description "Rekap promo Alfamart awal Januari 2027 dibanding harga toko lain." \
  --date 2027-01-07 \
  --verdict "Cek Promo Mingguan" \
  --featured-image media/cek-promo-alfamart-awal-januari-2027.svg \
  --week-range "1–7 Januari 2027" \
  --good-count 4 \
  --fair-count 12 \
  --fake-count 1 \
  --body-file /tmp/isi-artikel.html
```

Letakkan gambar unggulan di `media/` sebelum menjalankan skrip. Jika ada file `.webp` dengan nama yang sama, gambar itu dipakai untuk `og:image`. Setelah skrip selesai, commit lalu push ke `main` agar GitHub Pages memperbarui situsnya.

Template HTML ada di `templates/post.html`.
