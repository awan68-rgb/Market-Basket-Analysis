<<<<<<< HEAD
# Selaras POS (Streamlit)

Aplikasi toko: **kasir (POS)**, **inventori**, dan **rekomendasi bisnis** berupa paket bundling dari analisis Market Basket (FP-Growth).
Satu halaman login, tiga peran. Setiap peran hanya melihat halamannya sendiri.

| Peran | Halaman |
|---|---|
| Admin | Dashboard, Pendapatan, Rekomendasi bisnis, Hak akses user |
| Kasir | Kasir (POS) |
| Admin Gudang | Inventori |

Akun hanya dibuat admin. Login dengan Google yang belum terdaftar melihat pesan "hubungi admin" dan otomatis masuk ke daftar Permintaan akses admin.

## Cara kerja paket bundling
`data/mba_rules.joblib` berisi 279 aturan asli hasil notebook (support 1,5%, confidence 50%, lift 3). Aturan satu barang ke satu barang diubah jadi 104 pasangan.
Admin memilih pasangan, mengatur diskon, lalu mengaktifkannya. Paket aktif tampil paling atas di kasir dengan harga paket.
Paket tidak bisa dibeli jika salah satu barang stoknya habis. Nama barang di katalog toko harus sama dengan nama di aturan (huruf besar kecil diabaikan).

Untuk memakai hasil analisis terbaru, ganti `data/mba_rules.joblib`. Isinya `dict` dengan kunci `rules` (DataFrame mlxtend: `antecedents`, `consequents`, `confidence`, `lift`, `support`) dan opsional `metadata`.

## Jalankan di komputer sendiri
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Tanpa pengaturan tambahan, data disimpan di `data/local/` (CSV) dan terisi data contoh: 129 barang, 14 hari transaksi contoh, dan 3 akun.

| Username | Kata sandi | Peran |
|---|---|---|
| admin | admin123 | Admin |
| kasir | kasir123 | Kasir |
| gudang | gudang123 | Admin Gudang |

**Ganti kata sandi ini sebelum dipakai sungguhan.** Cara termudah: tambah pengguna baru di Hak akses user, lalu nonaktifkan akun contoh.
Transaksi berawalan `DEMO-` adalah data contoh. Hapus baris itu di worksheet `transactions` sebelum mulai berjualan.

## Penyimpanan di Google Sheets (disarankan untuk deploy)
Community Cloud menghapus file lokal saat aplikasi restart, jadi data perlu disimpan di luar.
1. Buat proyek di Google Cloud Console, aktifkan **Google Sheets API**.
2. Buat **Service Account**, buat kunci JSON.
3. Buat Google Sheet kosong, klik Share, beri akses **Editor** ke alamat `client_email` service account.
4. Salin ID sheet dari URL (bagian antara `/d/` dan `/edit`).
5. Isi `.streamlit/secrets.toml` (contoh ada di `secrets.toml.example`): bagian `[gsheets]` dan `[gcp_service_account]`.

Saat pertama dijalankan, aplikasi membuat worksheet `users`, `pending`, `products`, `bundles`, `transactions` dan mengisinya.

## Login dengan Google (opsional)
1. Google Cloud Console, APIs & Services, Credentials, buat **OAuth client ID** jenis Web application.
2. Authorized redirect URI: `http://localhost:8501/oauth2callback` (lokal) dan `https://NAMA-APP.streamlit.app/oauth2callback` (deploy).
3. Isi bagian `[auth]` dan `[auth.google]` di secrets. Tanpa bagian ini, tombol Google tidak ditampilkan.

## Deploy ke Streamlit Community Cloud
1. Dorong folder ini ke repositori GitHub (jangan sertakan `secrets.toml`).
2. share.streamlit.io, New app, pilih repositori, file utama `app.py`.
3. Advanced settings, Secrets: tempel isi `secrets.toml`.
4. Ubah `redirect_uri` ke alamat aplikasi, tambahkan juga di Google Cloud.

## Uji otomatis
```bash
pip install pytest
python -m pytest tests -q
```

## Batasan yang perlu diketahui
- **QRIS belum terhubung ke penyedia pembayaran.** Kode QR hanya contoh. Kasir menekan konfirmasi setelah memastikan uang masuk. Untuk verifikasi otomatis perlu payment gateway.
- Sesi login hilang saat halaman dimuat ulang (perilaku bawaan Streamlit).
- Google Sheets cocok untuk toko kecil. Banyak kasir yang menjual bersamaan bisa saling menimpa stok. Untuk beban lebih besar pindahkan `store.py` ke database (Supabase atau PostgreSQL), antarmukanya sudah dipisah.
- Efek gerak (tilt kartu, spotlight, magnetic button, liquid pill, tekan tombol, kartu muncul bertahap) dipasang lewat JavaScript di `selaras/motion.py` dan CSS di `selaras/ui.py`. Efek hanya aktif dengan mouse dan mati jika perangkat memakai pengaturan kurangi gerakan. Tilt dan spotlight hanya berlaku untuk kartu yang dibuat dengan `ui.card()`.
- Harga barang hasil konversi contoh dari data (Rp20.000 per 1 GBP). Atur harga sebenarnya di Inventori.
=======
# Selaras: Market Basket Analysis dengan Apriori dan FP-Growth

Analisis keranjang belanja (*Market Basket Analysis*) pada data transaksi toko ritel untuk menemukan barang yang sering dibeli bersamaan. Hasilnya dipakai untuk rekomendasi *cross-selling*, paket bundling, penataan rak, dan persiapan stok musiman.

| | |
|---|---|
| Algoritma | Apriori (`low_memory`) dan FP-Growth (`mlxtend`) |
| Bahasa | Python 3 |

## Ringkasan Hasil

| Tahap | Hasil |
|---|---|
| Data mentah | 522.064 baris, 7 kolom |
| Setelah pembersihan | 506.585 baris (97% dipertahankan), 19.384 transaksi |
| Matriks keranjang | 17.847 keranjang (minimal 2 item) x 2.896 item |
| Threshold terpilih | support 1,5%, confidence 50%, lift >= 3 |
| Hasil | 893 frequent itemset dan 279 association rule |
| Rule lintas keluarga produk | 84 dari 279 |
| Apriori vs FP-Growth | Rule identik (irisan 100%); perbedaan hanya pada waktu dan memori |
| Stabilitas rule (dua paruh periode) | 53% rule muncul di kedua paruh |

Contoh rule: pelanggan yang membeli `REGENCY TEA PLATE GREEN` cenderung membeli `REGENCY TEA PLATE ROSES` (confidence 84%, lift 36x).

Catatan: pada data ini tidak ada label target, sehingga tidak ada train/test split, SMOTE, atau scaling. Evaluasi memakai metrik asosiasi (support, confidence, lift, leverage, conviction) dan uji stabilitas rule berdasarkan waktu.

## Struktur Notebook

1. **Business Understanding**: tujuan, pertanyaan analisis, kriteria sukses
2. **Data Understanding**: kamus data, struktur, missing value, kualitas data, outlier
3. **Data Preparation**: cleaning log, format transaksi (one-hot), EDA keranjang (ukuran keranjang, top item, pola musiman, hari dan jam)
4. **Modeling**: threshold awal, baseline, eksperimen support/confidence/lift, konfigurasi optimal, rule yang terbentuk
5. **Evaluation**: kesamaan hasil Apriori vs FP-Growth, benchmark waktu, interpretasi rule, leverage dan conviction, redundansi rule, uji stabilitas
6. **Rekomendasi Bisnis** dan keterbatasan
7. **Kesimpulan**

## Cara Menjalankan

1. Pastikan Python 3.10 atau lebih baru terpasang.
2. Buat environment dan pasang dependensi:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install pandas numpy matplotlib seaborn mlxtend joblib jupyter
   ```

3. Letakkan `dataset_mba.csv` di folder yang sama dengan notebook (atau ubah `DATA_PATH` di sel import).
4. Buka notebook, pilih **Restart**, lalu **Run All**. Seluruh sel berjalan sekitar 2 menit.

Format file data: pemisah titik koma (`;`), desimal koma (`,`), tanggal `dd.mm.yyyy HH:MM`, encoding `utf-8-sig`.

### Masalah yang sering muncul

- `ModuleNotFoundError: mlxtend`: jalankan `pip install mlxtend` di terminal (bukan dari dalam notebook yang sedang berjalan), lalu restart kernel.
- Error `cannot import name 'format_name'` dari pandas: instalasi pandas rusak. Tutup notebook, jalankan `pip install --force-reinstall --no-cache-dir pandas`, lalu restart kernel.
- Apriori kehabisan memori: gunakan `low_memory=True` dan pangkas item yang muncul kurang dari 0,1% keranjang (sudah diterapkan di notebook).

## Catatan Teknis

- Unit analisis adalah keranjang (`BillNo`), bukan pelanggan. Baris dengan `CustomerID` kosong tetap dipakai.
- Item langka (kurang dari 0,1% keranjang) dibuang agar Apriori tidak membutuhkan memori puluhan GB.
- Waktu eksekusi bergantung pada mesin. Pada data ini Apriori `low_memory` sedikit lebih cepat dan jauh lebih hemat memori daripada FP-Growth. Keunggulan FP-Growth pada data yang jauh lebih besar tidak diukur di sini.
- Rule bersifat asosiasi, bukan sebab-akibat. Validasi dengan A/B testing sebelum diterapkan.
>>>>>>> 26dc064794661ff59eb91428e64b60dec150fa29
