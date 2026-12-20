# Dompetku — Aplikasi Pengelola Keuangan Pribadi

Tugas akhir rekayasa perangkat lunak: proyek mini yang menerapkan seluruh rangkaian rekayasa perangkat lunak — perumusan kebutuhan dan user story, desain berbasis prinsip SOLID, pengelolaan repositori dengan alur pull request, serta unit test yang dijalankan otomatis oleh pipeline CI.

Dompetku membantu satu pengguna mencatat pemasukan/pengeluaran per kategori, memantau anggaran bulanan dengan peringatan otomatis, dan menghasilkan laporan ringkasan yang dapat diekspor ke teks, Markdown, atau CSV. Data disimpan lokal dalam berkas JSON.

<!-- Ganti USERNAME di bawah dengan nama pengguna GitHub Anda setelah repositori diunggah. -->
![CI](https://github.com/USERNAME/dompetku/actions/workflows/ci.yml/badge.svg)

## Fitur

- Catat pemasukan/pengeluaran dengan kategori, tanggal, jumlah (Decimal, presisi), dan catatan.
- Validasi otomatis yang informatif: jumlah bukan angka/NaN/nol/negatif, tanggal masa depan, kategori tak dikenal atau tak cocok tipe — semua ditolak tanpa menyimpan data parsial.
- Persistensi JSON dengan penulisan atomik; implementasi repositori memori juga tersedia dan dapat saling menggantikan.
- Laporan ringkasan periode (total, saldo, rincian per kategori terurut) dengan tiga formatter ekspor.
- Anggaran bulanan per kategori dengan peringatan "hampir" (≥80%) dan "terlampaui" (≥100%) yang disiarkan ke semua channel notifikasi terpasang.
- Demo CLI satu perintah yang memperlihatkan seluruh alur.

## Cara Menjalankan

```bash
# 1. Dari root proyek (Python >= 3.10, tanpa dependensi runtime)
pip install -e ".[dev]"        # memasang paket + alat pengujian

# 2. Jalankan demo alur lengkap
python -m dompetku

# 3. Jalankan unit test (69 kasus) dengan cakupan
pytest --cov=dompetku
```

Alternatif tanpa memasang paket: `PYTHONPATH=src python -m dompetku` dan `PYTHONPATH=src pytest`.

Contoh keluaran demo (peringatan muncul otomatis saat anggaran terpicu):

```
[Peringatan Anggaran] Anggaran Makanan hampir habis: terpakai Rp1.400.000 dari batas Rp1.500.000 (93%).
[Peringatan Anggaran] Anggaran Hiburan terlampaui: terpakai Rp420.000 dari batas Rp400.000 (105%).

======================================
           LAPORAN DOMPETKU
======================================
Periode          : 2026-12-01 s.d. 2026-12-20
Total Pemasukan  : Rp5.200.000
Total Pengeluaran: Rp2.000.000
Saldo            : Rp3.200.000
```

## Struktur Direktori

```
dompetku/
├── .github/
│   ├── pull_request_template.md      # templat peninjauan PR
│   └── workflows/ci.yml              # pipeline CI (pytest + coverage, Python 3.10–3.12)
├── docs/
│   ├── 01_kebutuhan.md               # kebutuhan fungsional & non-fungsional (FR/NFR)
│   ├── 02_user_stories.md            # user story + kriteria penerimaan
│   ├── 03_desain_solid.md            # arsitektur dan penerapan SOLID
│   ├── 04_alur_git_dan_pull_request.md  # strategi cabang, konvensi commit, bukti PR
│   └── 05_pengujian.md               # strategi, pemetaan kasus uji, hasil & coverage
├── src/dompetku/
│   ├── domain/                       # entitas inti (Transaksi, Kategori) — tanpa I/O
│   ├── ports/                        # antarmuka: repositori baca/tulis, notifikasi
│   ├── adapters/                     # JSON/memori, channel konsol/berkas
│   ├── services/                     # validator, anggaran, dompet, laporan, formatter
│   ├── cli.py                        # composition root + demo
│   └── uang.py                       # format rupiah
├── tests/                            # 69 kasus uji pytest (coverage 97%)
├── pyproject.toml                    # konfigurasi paket, pytest, coverage
└── README.md
```

## Peta Pemenuhan Kriteria Tugas

| Kriteria penilaian | Diwujudkan di |
| --- | --- |
| Kejelasan kebutuhan | `docs/01_kebutuhan.md` (FR-01…FR-09, NFR-01…NFR-06, lingkup, asumsi) dan `docs/02_user_stories.md` (US-01…US-08 dengan kriteria penerimaan) |
| Kualitas desain dan kode | `docs/03_desain_solid.md` + struktur `domain/ ports/ adapters/ services/` — tiap prinsip SOLID punya kelas dan berkas buktinya |
| Kerapian riwayat Git | 19 commit konvensional, 2 pull request dengan merge `--no-ff`, cabang fitur dihapus setelah merge — rincian dan bukti di `docs/04_alur_git_dan_pull_request.md` |
| Kelengkapan pengujian | 69 kasus uji lulus, coverage 97%, dijalankan otomatis oleh CI pada Python 3.10–3.12 — `docs/05_pengujian.md` dan `.github/workflows/ci.yml` |

## Dokumentasi

Baca berurutan: [kebutuhan](docs/01_kebutuhan.md) → [user story](docs/02_user_stories.md) → [desain SOLID](docs/03_desain_solid.md) → [alur Git & PR](docs/04_alur_git_dan_pull_request.md) → [pengujian](docs/05_pengujian.md).

## Batasan dan Asumsi Singkat

Aplikasi satu pengguna, satu perangkat, mata uang tunggal (rupiah), tanpa koneksi ke layanan eksternal; notifikasi email/SMS hanya disediakan sebagai stub berkas. Rincian lengkap ada di `docs/01_kebutuhan.md` bagian 2 dan 5.
