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
