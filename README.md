# Selaras POS & Market Basket Analysis

Aplikasi toko berbasis Streamlit (**kasir/POS**, **inventori**, dan **rekomendasi bisnis** berupa paket bundling) yang terhubung langsung dengan hasil analisis keranjang belanja (*Market Basket Analysis*) menggunakan algoritma **Apriori** dan **FP-Growth**.

Satu halaman login, tiga peran. Setiap peran hanya melihat halamannya sendiri.

| Peran | Halaman |
|---|---|
| Admin | Dashboard, Pendapatan, Rekomendasi bisnis, Hak akses user |
| Kasir | Kasir (POS) |
| Admin Gudang | Inventori |

Akun hanya dibuat oleh admin. Login dengan Google yang belum terdaftar menampilkan pesan *hubungi admin* dan otomatis masuk ke daftar **Permintaan akses** milik admin.

## Fitur Utama Aplikasi

- **Mode terang & mode gelap**: toggle **Mode gelap / Mode terang** di sidebar (dan **Gelap / Terang** di halaman login).
- **Dashboard & Pendapatan**: kartu ringkasan, grafik batang pendapatan harian/mingguan, diagram donat cara bayar (Tunai vs QRIS), produk terlaris, transaksi terakhir, dan tabel rincian.
- **Rekomendasi bisnis (Bundling)**: ditampilkan sebagai grid kartu 3 kolom berisi pasangan produk dari `data/mba_rules.joblib`, harga coret & harga paket, badge penghematan, dropdown diskon, visualisasi rasio pembelian (bar 10 titik), toggle aktif ke kasir, dan detail teknis (*confidence* & *lift*).
- **Kasir (POS)**: strip paket bundling di bagian atas, pencarian & filter kategori, pengurangan tampilan stok secara langsung saat barang/paket masuk ke keranjang (stok permanen dipotong saat pembayaran selesai), keranjang *sticky*, serta pembayaran Tunai dan QRIS (contoh).
- **Inventori**: pemantauan stok aman/menipis/habis, saran restok untuk pasangan produk bundling, tambah stok, tambah barang baru, serta ubah harga dan batas minimum.
- **Hak akses user**: kelola peran dan status aktif pengguna, setujui/tolak permintaan akses Google, serta matriks hak akses tiap peran.

## Cara Kerja Paket Bundling

`data/mba_rules.joblib` berisi 279 aturan asli hasil notebook (*support* 1,5%, *confidence* 50%, *lift* ≥ 3). Aturan satu barang ke satu barang diubah menjadi 104 pasangan.
Admin memilih pasangan, mengatur diskon, lalu mengaktifkannya. Paket aktif tampil paling atas di kasir dengan harga paket (dibulatkan ke Rp500).
Paket tidak bisa dibeli jika salah satu barang stoknya habis atau sudah terpakai penuh di keranjang. Nama barang di katalog toko harus sama dengan nama di aturan (huruf besar/kecil diabaikan).

Untuk memakai hasil analisis terbaru, ganti `data/mba_rules.joblib`. Isinya `dict` dengan kunci `rules` (DataFrame `mlxtend`: `antecedents`, `consequents`, `confidence`, `lift`, `support`) dan opsional `metadata`.

## Menjalankan Aplikasi di Komputer Sendiri

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Tanpa pengaturan tambahan, data disimpan di `data/local/` (CSV) dan terisi data contoh: katalog barang, 14 hari transaksi contoh, dan 3 akun.

| Username | Kata sandi | Peran |
|---|---|---|
| `admin` | `admin123` | Admin |
| `kasir` | `kasir123` | Kasir |
| `gudang` | `gudang123` | Admin Gudang |

**Ganti kata sandi ini sebelum dipakai sungguhan.** Cara termudah: tambah pengguna baru di **Hak akses user**, lalu nonaktifkan akun contoh.
Transaksi berawalan `DEMO-` adalah data contoh. Hapus baris tersebut di tabel/worksheet `transactions` sebelum mulai berjualan.

## Penyimpanan di Google Sheets (Disarankan untuk Deploy)

Streamlit Community Cloud menghapus file lokal saat aplikasi restart, jadi data perlu disimpan di luar:

1. Buat proyek di Google Cloud Console, lalu aktifkan **Google Sheets API**.
2. Buat **Service Account** dan unduh kunci JSON-nya.
3. Buat Google Sheet kosong, klik **Share**, dan beri akses **Editor** ke alamat `client_email` service account.
4. Salin ID sheet dari URL (bagian antara `/d/` dan `/edit`).
5. Isi `.streamlit/secrets.toml` (contoh ada di `.streamlit/secrets.toml.example`): bagian `[gsheets]` dan `[gcp_service_account]`.

Saat pertama dijalankan, aplikasi otomatis membuat worksheet `users`, `pending`, `products`, `bundles`, dan `transactions` beserta isinya.

## Login dengan Google (Opsional)

1. Di Google Cloud Console → **APIs & Services** → **Credentials**, buat **OAuth client ID** bertipe *Web application*.
2. Tambahkan Authorized redirect URI: `http://localhost:8501/oauth2callback` (lokal) dan `https://NAMA-APP.streamlit.app/oauth2callback` (deploy).
3. Isi bagian `[auth]` dan `[auth.google]` di `secrets.toml`. Tanpa bagian ini, tombol Google tidak ditampilkan.

## Deploy ke Streamlit Community Cloud

1. Dorong folder proyek ini ke repositori GitHub (jangan sertakan `secrets.toml`).
2. Buka `share.streamlit.io` → **New app** → pilih repositori → file utama `app.py`.
3. Di **Advanced settings → Secrets**, tempel isi `secrets.toml`.
4. Ubah `redirect_uri` ke alamat aplikasi yang sudah di-deploy, lalu tambahkan juga di Google Cloud Console.

## Uji Otomatis

```bash
pip install pytest
python -m pytest tests -q
```

---

## Analisis Market Basket (`Market_Basket_Analysis.ipynb`)

Notebook analisis keranjang belanja pada data transaksi toko ritel untuk menemukan barang yang sering dibeli bersamaan. Hasilnya dipakai untuk rekomendasi *cross-selling*, paket bundling, penataan rak, dan persiapan stok musiman.

| | |
|---|---|
| Algoritma | Apriori (`low_memory`) dan FP-Growth (`mlxtend`) |
| Bahasa | Python 3 |

### Ringkasan Hasil

| Tahap | Hasil |
|---|---|
| Data mentah | 522.064 baris, 7 kolom |
| Setelah pembersihan | 506.585 baris (97% dipertahankan), 19.384 transaksi |
| Matriks keranjang | 17.847 keranjang (minimal 2 item) × 2.896 item |
| Threshold terpilih | support 1,5%, confidence 50%, lift ≥ 3 |
| Hasil | 893 frequent itemset dan 279 association rule |
| Rule lintas keluarga produk | 84 dari 279 |
| Apriori vs FP-Growth | Rule identik (irisan 100%); perbedaan hanya pada waktu dan memori |
| Stabilitas rule (dua paruh periode) | 53% rule muncul di kedua paruh |

Contoh rule: pelanggan yang membeli `REGENCY TEA PLATE GREEN` cenderung membeli `REGENCY TEA PLATE ROSES` (*confidence* 84%, *lift* 36×).

Catatan: pada data ini tidak ada label target, sehingga tidak ada train/test split, SMOTE, atau scaling. Evaluasi memakai metrik asosiasi (*support*, *confidence*, *lift*, *leverage*, *conviction*) dan uji stabilitas rule berdasarkan waktu.

### Struktur Notebook

1. **Business Understanding**: tujuan, pertanyaan analisis, kriteria sukses
2. **Data Understanding**: kamus data, struktur, missing value, kualitas data, outlier
3. **Data Preparation**: cleaning log, format transaksi (*one-hot*), EDA keranjang (ukuran keranjang, top item, pola musiman, hari dan jam)
4. **Modeling**: threshold awal, baseline, eksperimen support/confidence/lift, konfigurasi optimal, rule yang terbentuk
5. **Evaluation**: kesamaan hasil Apriori vs FP-Growth, benchmark waktu, interpretasi rule, leverage dan conviction, redundansi rule, uji stabilitas
6. **Rekomendasi Bisnis** dan keterbatasan
7. **Kesimpulan**

### Cara Menjalankan Notebook

1. Pastikan Python 3.10 atau lebih baru terpasang.
2. Buat virtual environment dan pasang dependensi:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install pandas numpy matplotlib seaborn mlxtend joblib jupyter
   ```
3. Pastikan `data/dataset_mba.csv` tersedia (atau sesuaikan `DATA_PATH` di sel import).
   Format file: pemisah titik koma (`;`), desimal koma (`,`), tanggal `dd.mm.yyyy HH:MM`, encoding `utf-8-sig`.
4. Buka notebook, pilih **Restart**, lalu **Run All**.

### Masalah yang Sering Muncul di Notebook

- `ModuleNotFoundError: mlxtend`: jalankan `pip install mlxtend` di terminal (bukan dari dalam sel notebook yang sedang berjalan), lalu restart kernel.
- Error `cannot import name 'format_name'` dari `pandas`: instalasi pandas rusak. Tutup notebook, jalankan `pip install --force-reinstall --no-cache-dir pandas`, lalu restart kernel.
- Apriori kehabisan memori: gunakan `low_memory=True` dan pangkas item yang muncul kurang dari 0,1% keranjang (sudah diterapkan di notebook).

---

## Batasan yang Perlu Diketahui

- **QRIS belum terhubung ke penyedia pembayaran.** Kode QR hanya contoh. Kasir menekan konfirmasi setelah memastikan uang masuk; untuk verifikasi otomatis diperlukan *payment gateway*.
- Sesi login hilang saat halaman dimuat ulang (perilaku bawaan Streamlit).
- Google Sheets cocok untuk toko kecil. Banyak kasir yang menjual bersamaan bisa saling menimpa stok; untuk beban lebih besar pindahkan `selaras/store.py` ke database (Supabase atau PostgreSQL).
- Harga barang pada data awal adalah hasil konversi contoh (Rp20.000 per 1 GBP). Atur harga sebenarnya di halaman **Inventori**.
- Unit analisis MBA adalah keranjang (`BillNo`), bukan pelanggan; baris dengan `CustomerID` kosong tetap dipakai.
- Rule bersifat asosiasi, bukan sebab-akibat. Validasi dengan A/B testing sebelum diterapkan.
