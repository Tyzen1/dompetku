# Desain Arsitektur dan Penerapan Prinsip SOLID

Dokumen ini menjelaskan struktur kode Dompetku dan bagaimana setiap prinsip SOLID diwujudkan dalam berkas nyata pada repositori ini.

## 1. Arsitektur Lapisan

Kode dibagi menjadi lima lapisan dengan arah ketergantungan satu arah: dari luar (CLI) ke dalam (domain). Lapisan dalam tidak pernah mengimpor lapisan luar.

```
                ┌─────────────────────────────────────────────┐
                │                cli.py  (composition root)   │
                │  merakit objek konkret dan menyuntikkannya  │
                └──────────────────────┬──────────────────────┘
                                       │ memakai
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
┌───────────────┐   implements  ┌──────────────┐   implements  ┌───────────────┐
│   adapters/   │──────────────▶│    ports/    │◀──────────────│   services/   │
│ RepositoriJSON│               │ Pembaca-     │               │ LayananDompet │
│ Repositori-   │               │ Transaksi,   │◀──────────────│ LayananAnggaran│
│   Memori      │               │ Penulis-     │  depends on   │ LayananLaporan│
│ ChannelKonsol │               │ Transaksi,   │               │ ValidatorTrans│
│ ChannelBerkas │               │ ChannelNotif.│               │ (ABC) dst.    │
└──────┬────────┘               └──────────────┘               └──────┬────────┘
       │ menyimpan                                                    │ menghasilkan
       ▼                                                              ▼
  berkas JSON                                                ┌────────────────┐
                                                             │    domain/     │
                                                             │ Transaksi,     │
                                                             │ Kategori,      │
                                                             │ TipeTransaksi  │
                                                             │ (tanpa I/O)    │
                                                             └────────────────┘
```

Peran tiap paket (`src/dompetku/`):

| Paket | Isi | Tanggung jawab |
| --- | --- | --- |
| `domain/` | `entities.py`, `exceptions.py` | Model inti (`Transaksi`, `Kategori`, `TipeTransaksi`) dan hierarki kesalahan; bebas I/O, dapat diuji murni. |
| `ports/` | `repository.py`, `notifikasi.py` | Antarmuka (ABC) yang menjadi kontrak keluar aplikasi. |
| `adapters/` | `in_memory.py`, `json_repo.py`, `notifikasi.py` | Implementasi konkret port: repositori memori/JSON, channel konsol/berkas. |
| `services/` | `validator.py`, `anggaran.py`, `dompet.py`, `laporan.py`, `formatter_*.py` | Use case aplikasi dan strategi formatter. |
| `cli.py`, `__main__.py` | Composition root | Satu-satunya tempat objek konkret dirakit dan disuntikkan. |
| `uang.py` | Util | Pemformatan rupiah gaya Indonesia. |

## 2. Penerapan Prinsip SOLID

### S — Single Responsibility Principle

Setiap kelas punya satu alasan untuk berubah:

- `services/validator.py` → `ValidasiStandar` hanya berisi aturan validasi; jika aturan berubah (mis. jumlah maksimum), hanya kelas ini yang berubah.
- `adapters/json_repo.py` → `RepositoriJSON` hanya mengurus pembacaan/penulisan berkas JSON; ia tidak tahu aturan anggaran maupun format laporan.
- `services/anggaran.py` → `LayananAnggaran` hanya menghitung pemakaian anggaran; pengiriman pesan ada di `LayananDompet._siarkan`.
- `services/dompet.py` → `LayananDompet` hanya mengorkestrasikan urutan use case (validasi → simpan → peringatkan), tanpa logika teknis.
- `services/formatter_teks.py`, `formatter_markdown.py`, `formatter_csv.py` → satu format per kelas.
- Serialisasi sengaja tidak diletakkan di entitas `Transaksi`; pemetaan JSON ada di adapter (`_ke_kamus`/`_dari_kamus`) agar entitas tetap murni.

### O — Open/Closed Principle

Perilaku diperluas dengan menambah kelas, bukan mengubah kode lama:

- **Formatter laporan**: `FormatterLaporan` (ABC) di `services/laporan.py`. `FormatterTeks`, `FormatterMarkdown`, dan `FormatterCSV` ditambahkan sebagai kelas baru; `LayananLaporan.render(ringkasan, formatter)` tidak pernah berubah. Menambah format JSON cukup membuat satu kelas baru.
- **Channel notifikasi**: `ChannelNotifikasi` (ABC) di `ports/notifikasi.py`. `ChannelKonsol` dan `ChannelBerkas` sudah diplug; ganti ke email sungguhan berarti menulis adapter SMTP baru yang mengimplementasikan antarmuka yang sama.
- **Ambang anggaran** dinyatakan sebagai konstanta kelas (`AMBANG_PERINGATAN`, `AMBANG_TERLAMPAUI`), sehingga penyetelan kebijakan tidak menyentuh algoritma.

### L — Liskov Substitution Principle

Implementasi dapat saling menggantikan tanpa mengubah perilaku pemanggil:

- `RepositoriMemori` dan `RepositoriJSON` keduanya mewarisi `RepositoriTransaksi`. Satu suite kasus uji perilaku (`tests/test_repositori.py`, fixture `params=["memori","json"]`) dijalankan terhadap **kedua** implementasi — bukti bahwa keduanya substitutable.
- Ketiga formatter menghadapi kasus uji yang menegaskan angka yang sama muncul konsisten di semua format (`tests/test_ekspor.py`, parametrize `teks/md/csv`).
- `ValidasiStandar` mengimplementasikan `ValidatorTransaksi`; implementasi aturan lain (mis. validasi ketat perusahaan) dapat menggantikannya tanpa mengubah `LayananDompet`.

### I — Interface Segregation Principle

Klien tidak dipaksa bergantung pada antarmuka yang tidak dipakainya:

- Port repositori dipecah menjadi `PembacaTransaksi` (baca) dan `PenulisTransaksi` (tulis); `RepositoriTransaksi` hanyalah gabungan keduanya.
- `LayananAnggaran` dan `LayananLaporan` hanya menerima `PembacaTransaksi` — secara tipe **mustahil** bagi mereka mengubah data, sehingga keamanan desain terjaga tanpa konvensi.
- `ChannelNotifikasi` beranggota satu metode (`kirim`); tidak ada klien yang terpaksa mengimplementasikan kemampuan yang tak ia miliki.

### D — Dependency Inversion Principle

Lapisan tinggi bergantung pada abstraksi, detail konkret dirakit di satu tempat:

- `LayananDompet(repositori, validator, anggaran, channel)` menerima abstraksi/ABC; tidak ada `import` adapter di seluruh `services/`.
- `LayananAnggaran` dan `LayananLaporan` menerima `PembacaTransaksi`.
- Seluruh penyuntikan dilakukan di composition root `cli.py` (`bangun_layanan_dompet`), termasuk konfigurasi anggaran `BATAS_BULANAN_BAWAAN` yang mudah diganti tanpa menyentuh layanan.

## 3. Alur Data: Mencatat Satu Pengeluaran

1. CLI/composition root memanggil `LayananDompet.catat(...)` dengan input mentah.
2. `ValidasiStandar.validasi` menormalkan dan memeriksa input (FR-03); bila melanggar, `KesalahanValidasi` dilempar **sebelum** data tersentuh repositori.
3. Entitas `Transaksi` (immutable, jumlah `Decimal`) dibuat dengan id `uuid4`.
4. `RepositoriJSON.simpan` menambahkan entitas dan menulis ulang berkas secara atomik (tulis `.tmp` lalu `replace`).
5. `LayananAnggaran.peringatan_bulan_ini` menghitung pemakaian kategori tersebut; bila ≥80%/≥100% dibentuk `PeringatanAnggaran`.
6. Pesan diformat rupiah lalu disiarkan ke semua `ChannelNotifikasi` yang terpasang.
7. Pasangan `(Transaksi, peringatan)` dikembalikan ke pemanggil.

## 4. Keputusan Desain dan Alasannya

| Keputusan | Alasan |
| --- | --- |
| `Decimal` untuk uang, bukan `float` | Menghindari galat pembulatan biner (NFR-01); entitas `frozen` agar aman dibagikan antarlayanan. |
| Repositori JSON + tulis atomik | Persistensi sederhana tanpa server (FR-04); pola tmp+replace mencegah berkas rusak bila program mati di tengah penulisan. |
| `RepositoriMemori` tetap dipertahankan | Dipakai demo dan pengujian; mempercepat pengujian dan memperagakan LSP. |
| Notifikasi berupa stub berkas/konsol | Lingkup menolak pengiriman nyata; kontrak ABC membuat integrasi SMTP/gateway menjadi penambahan adapter (OCP), bukan perombakan. |
| Peringatan hanya untuk kategori yang baru dicatat | Mencegah pengiriman ulang peringatan lama pada tiap transaksi berikutnya (diperbaiki lewat commit `fix: peringatan anggaran hanya dikirim untuk kategori yang baru dicatat`). |
| Bahasa Python ≥3.10 tanpa dependensi runtime | Ringkas untuk tugas akhir; pytest dan GitHub Actions tersedia standar. Prinsip yang sama dapat dipindahkan ke bahasa lain. |
