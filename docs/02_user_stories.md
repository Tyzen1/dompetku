# User Story — Dompetku

Seluruh user story ditulis dari sudut pandang satu peran: **pengguna aplikasi**. Setiap story dilengkapi kriteria penerimaan (Given–When–Then) dan dipetakan ke kebutuhan fungsional di `01_kebutuhan.md`. Pemetaan ke kasus uji ada di `05_pengujian.md`.

---

## US-01 — Mencatat pemasukan (FR-01) — Must

> Sebagai pengguna, saya ingin mencatat pemasukan (misal gaji) dengan jumlah, kategori, tanggal, dan catatan, sehingga saya mengetahui dari mana uang masuk dan totalnya tidak hilang dari ingatan.

**Kriteria penerimaan**

- Given aplikasi terbuka, When saya mencatat pemasukan Rp5.200.000 kategori *gaji* tanggal hari ini, Then transaksi tersimpan dan muncul pada laporan periode tersebut.
- Given saya memasukkan kategori yang tidak cocok untuk pemasukan (misal *makanan*), When saya menyimpan, Then input ditolak dengan pesan penjelas dan tidak ada data tersimpan.

## US-02 — Mencatat pengeluaran berkategori (FR-02) — Must

> Sebagai pengguna, saya ingin mencatat setiap pengeluaran ke kategori yang tepat, sehingga saya bisa melihat ke mana uang saya habis per kategori.

**Kriteria penerimaan**

- Given saya mencatat pengeluaran Rp45.000 kategori *makanan*, When tersimpan, Then laporan per kategori menambahkan Rp45.000 pada kategori makanan.
- Given kategori *gaji* dipilih untuk pengeluaran, When saya menyimpan, Then input ditolak karena kategori tidak sesuai tipe transaksi.

## US-03 — Input salah ditolak dengan pesan jelas (FR-03) — Must

> Sebagai pengguna, saya ingin aplikasi menolak input yang tidak masuk akal (jumlah nol, tanggal masa depan, angka tidak sah) dengan pesan yang menjelaskan, sehingga data keuangan saya tidak ternoda kesalahan ketik.

**Kriteria penerimaan**

- Given saya memasukkan jumlah 0 atau -10.000, When saya menyimpan, Then transaksi ditolak dengan pesan "Jumlah harus lebih besar dari 0."
- Given saya memasukkan tanggal di masa depan, When saya menyimpan, Then transaksi ditolak dengan pesan tanggal tidak boleh di masa depan.
- Given transaksi ditolak, Then repositori tetap kosong (tidak ada data parsial).

## US-04 — Data tidak hilang saat aplikasi ditutup (FR-04) — Must

> Sebagai pengguna, saya ingin seluruh catatan tersimpan di berkas lokal, sehingga saat saya membuka aplikasi lagi besok data masih lengkap.

**Kriteria penerimaan**

- Given saya telah mencatat beberapa transaksi, When aplikasi ditutup lalu dijalankan ulang pada berkas JSON yang sama, Then seluruh transaksi terbaca utuh (jumlah, kategori, tanggal, catatan).
- Given berkas data belum ada, When aplikasi pertama kali dijalankan, Then aplikasi tetap berjalan dengan data kosong dan membuat berkas saat ada transaksi pertama.

## US-05 — Melihat ringkasan periode (FR-05) — Must

> Sebagai pengguna, saya ingin melihat ringkasan pemasukan, pengeluaran, saldo, dan rincian per kategori untuk suatu periode, sehingga saya bisa menilai kondisi keuangan saya dengan cepat.

**Kriteria penerimaan**

- Given ada transaksi di dalam dan di luar periode, When saya minta ringkasan periode itu, Then hanya transaksi di dalam periode (batas inklusif) yang dihitung.
- Given kategori tertentu memiliki pengeluaran terbesar, Then kategori tersebut berada di urutan atas rincian.

## US-06 — Mengekspor laporan (FR-06) — Should

> Sebagai pengguna, saya ingin laporan tersedia dalam format teks, Markdown, dan CSV, sehingga saya bisa membacanya di terminal, memasukkannya ke dokumen, atau mengolahnya di spreadsheet.

**Kriteria penerimaan**

- Given ringkasan yang sama, When dirender dengan tiap formatter, Then hasil teks, Markdown, dan CSV semuanya memuat total yang sama.
- Given berkas CSV, When dibaca kembali oleh program lain (parser CSV standar), Then baris dan angka terbaca dengan benar.

## US-07 — Anggaran kategori dengan peringatan (FR-07, FR-08) — Should

> Sebagai pengguna, saya ingin menetapkan batas anggaran bulanan per kategori dan diberi peringatan saat pemakaian mendekati atau melewati batas, sehingga saya bisa menahan pengeluaran sebelum berlebihan.

**Kriteria penerimaan**

- Given batas makanan Rp1.500.000 dan terpakai Rp1.400.000 (93%), When transaksi tercatat, Then muncul peringatan status "hampir".
- Given terpakai menjadi ≥ 100% batas, When transaksi tercatat, Then muncul peringatan status "terlampaui" dengan persentase.
- Given pemakaian di bawah 80%, Then tidak ada peringatan.
- Given pemasukan dicatat, Then tidak memicu perhitungan anggaran.

## US-08 — Mencoba aplikasi tanpa konfigurasi (FR-09) — Should

> Sebagai pengguna (atau penguji), saya ingin menjalankan satu perintah demo yang menampilkan alur lengkap aplikasi, sehingga saya dapat memahami perilakunya tanpa membaca kode lebih dulu.

**Kriteria penerimaan**

- Given dependensi terpasang, When saya menjalankan `python -m dompetku`, Then demo mencatat beberapa transaksi, memunculkan peringatan anggaran, dan menampilkan laporan akhir tanpa error.
