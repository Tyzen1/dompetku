# Dokumen Kebutuhan — Dompetku

## 1. Latar Belakang dan Tujuan

Dompetku adalah aplikasi pengelola keuangan pribadi sederhana yang dikembangkan sebagai tugas akhir mata kuliah rekayasa perangkat lunak. Aplikasi membantu satu pengguna mencatat pemasukan dan pengeluaran harian, memantau pemakaian anggaran per kategori, serta menghasilkan laporan ringkasan yang dapat diekspor. Seluruh data disimpan secara lokal sehingga aplikasi dapat berjalan tanpa koneksi internet dan tanpa server.

Tujuan pengembangan ini bukan hanya menghasilkan aplikasi yang berfungsi, tetapi juga mendemonstrasikan penerapan proses rekayasa perangkat lunak secara utuh: perumusan kebutuhan, perancangan berbasis prinsip SOLID, pengelolaan repositori dengan alur pull request, serta pengujian otomatis yang dijalankan pipeline CI.

## 2. Lingkup Produk

Di dalam lingkup (in scope):

- Pencatatan transaksi pemasukan dan pengeluaran dengan kategori, tanggal, jumlah, dan catatan.
- Validasi otomatis terhadap input transaksi.
- Penyimpanan data lokal dalam berkas JSON (dapat diganti dengan penyimpanan lain).
- Laporan ringkasan per periode beserta rincian per kategori.
- Ekspor laporan ke format teks, Markdown, dan CSV.
- Anggaran bulanan per kategori pengeluaran dengan peringatan otomatis.
- Demo berbasis antarmuka baris perintah (CLI) yang dapat dijalankan langsung.

Di luar lingkup (out of scope):

- Autentikasi multi-pengguna dan sinkronisasi antarperangkat.
- Antarmuka grafis atau aplikasi mobile.
- Integrasi pembayaran nyata, perbankan, atau ekspor ke layanan pihak ketiga.
- Kanal notifikasi sungguhan (email/SMS) — hanya disediakan kontrak dan stub-nya.

## 3. Kebutuhan Fungsional

| Kode | Kebutuhan | Prioritas (MoSCoW) |
| --- | --- | --- |
| FR-01 | Aplikasi dapat mencatat transaksi **pemasukan** yang terdiri atas jumlah, kategori, tanggal, dan catatan opsional. | Must |
| FR-02 | Aplikasi dapat mencatat transaksi **pengeluaran** dengan kategori wajib salah satu dari: makanan, transportasi, tagihan, hiburan, kesehatan, lainnya. | Must |
| FR-03 | Setiap input transaksi **divalidasi otomatis**: jumlah harus angka positif yang sah (bukan NaN, maksimum Rp999.999.999.999), tanggal tidak boleh di masa depan, kategori harus dikenal dan sesuai tipe transaksi. Input tidak sah ditolak dengan pesan yang jelas dan **tidak disimpan**. | Must |
| FR-04 | Transaksi tersimpan secara **persisten** pada berkas JSON lokal; data tetap ada setelah aplikasi ditutup dan dapat dibaca kembali oleh sesi berikutnya. | Must |
| FR-05 | Aplikasi menyediakan **laporan ringkasan** untuk periode tertentu (inklusif): total pemasukan, total pengeluaran, saldo, serta rincian per kategori yang diurutkan dari total terbesar. | Must |
| FR-06 | Laporan dapat dirender/diekspor ke **format teks, Markdown, dan CSV**; penambahan format baru tidak boleh mengubah kode lama. | Should |
| FR-07 | Pengguna dapat menetapkan **batas anggaran bulanan per kategori** pengeluaran. | Should |
| FR-08 | Saat pemakaian anggaran kategori mencapai **≥ 80%** aplikasi memberi peringatan "hampir", dan saat mencapai **≥ 100%** peringatan "terlampaui"; peringatan dikirim ke seluruh channel notifikasi yang terpasang. | Should |
| FR-09 | Aplikasi menyediakan **demo CLI** (`python -m dompetku`) yang menampilkan alur lengkap: mencatat transaksi, peringatan anggaran, dan laporan ringkasan. | Should |

## 4. Kebutuhan Non-Fungsional

| Kode | Kebutuhan |
| --- | --- |
| NFR-01 | **Akurasi uang**: seluruh perhitungan jumlah memakai `Decimal`, bukan `float`, untuk menghindari pembulatan biner. |
| NFR-02 | **Privasi**: data tersimpan lokal; tidak ada pengiriman data ke luar perangkat. |
| NFR-03 | **Pengujian otomatis**: seluruh unit test lulus dijalankan `pytest` dan otomatis dijalankan pipeline GitHub Actions pada setiap push dan pull request (Python 3.10–3.12). |
| NFR-04 | **Keterpeliharaan**: struktur kode memisahkan lapisan domain, port (antarmuka), adapter, dan layanan; prinsip SOLID dijaga agar penambahan fitur tidak mengubah kode lama. |
| NFR-05 | **Kejelasan pesan**: setiap penolakan input menyertakan alasan dalam bahasa Indonesia yang mudah dipahami pengguna. |
| NFR-06 | **Ketelusuran**: keputusan desain, alur Git/pull request, dan strategi pengujian terdokumentasi di folder `docs/`. |

## 5. Asumsi dan Batasan

- Pengguna tunggal, perangkat tunggal; tidak ada kebutuhan konkurensi.
- Mata uang tunggal: rupiah, tanpa konversi nilai tukar.
- Anggaran didefinisikan per bulan kalender (periode 1 hingga akhir bulan).
- Bahasa pemrograman Python ≥ 3.10 dipilih karena ringkas dan memiliki ekosistem pengujian matang (pytest); prinsip perancangan yang diterapkan berlaku sama untuk bahasa lain.
- Nilai konfigurasi anggaran pada demo adalah contoh (Rp1.500.000 untuk makanan, Rp600.000 transportasi, Rp1.000.000 tagihan, Rp400.000 hiburan) dan dapat diganti pada composition root tanpa mengubah kode layanan.
