# Dompetku — Aplikasi Pengelola Keuangan Pribadi

[![CI](https://github.com/Tyzen1/dompetku/actions/workflows/ci.yml/badge.svg)](https://github.com/Tyzen1/dompetku/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Runtime%20Dependencies-0-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-97%25-success)
![Tests](https://img.shields.io/badge/Tests-69%20passed-success)

Tugas akhir **Rekayasa Perangkat Lunak** berupa proyek mini yang menerapkan seluruh rangkaian siklus rekayasa perangkat lunak: perumusan kebutuhan dan *user story*, perancangan arsitektur berbasis prinsip **SOLID**, pengelolaan repositori dengan alur *pull request*, serta pengujian otomatis melalui pipeline CI GitHub Actions.

**Dompetku** membantu satu pengguna mencatat pemasukan dan pengeluaran per kategori, memantau anggaran bulanan dengan peringatan otomatis, serta menghasilkan laporan ringkasan yang dapat diekspor ke format **teks**, **Markdown**, atau **CSV** dengan persistensi lokal dalam berkas JSON.

---

## Fitur Utama

| Fitur | Deskripsi |
| --- | --- |
| Pencatatan Transaksi | Catat pemasukan/pengeluaran lengkap dengan kategori, tanggal, jumlah presisi (`Decimal`), dan catatan. |
| Validasi Ketat | Menolak input tidak valid (bukan angka/`NaN`, nol/negatif, tanggal masa depan, kategori tidak dikenal atau tidak cocok tipe) tanpa menyimpan data parsial. |
| Persistensi Fleksibel | Repositori JSON dengan penulisan atomik (`tmp` → `replace`) dan repositori memori yang saling dapat menggantikan. |
| Laporan & Ekspor | Ringkasan periode (total pemasukan, pengeluaran, saldo, rincian kategori terurut) dalam 3 format: teks, Markdown, dan CSV. |
| Peringatan Anggaran | Pemantauan batas anggaran bulanan per kategori dengan peringatan **hampir habis** (≥80%) dan **terlampaui** (≥100%) ke seluruh *channel* notifikasi terpasang. |
| Demo CLI | Satu perintah untuk menjalankan simulasi alur pencatatan, peringatan anggaran, hingga laporan akhir. |

---

## Cara Menjalankan

### Prasyarat
- **Python ≥ 3.10** (tanpa dependensi *runtime* eksternal)

### Instalasi & Eksekusi

```bash
# 1. Clone repositori
git clone https://github.com/Tyzen1/dompetku.git
cd dompetku

# 2. Pasang paket beserta dependensi pengujian
pip install -e ".[dev]"

# 3. Jalankan demo alur lengkap
python -m dompetku

# 4. Jalankan unit test dengan laporan cakupan
pytest --cov=dompetku --cov-report=term-missing
```

Alternatif tanpa memasang paket:

```bash
# Linux / macOS
PYTHONPATH=src python -m dompetku
PYTHONPATH=src pytest

# Windows (PowerShell)
$env:PYTHONPATH="src"; python -m dompetku
$env:PYTHONPATH="src"; pytest
```

### Contoh Keluaran Demo

```text
==========================================
           DEMO DOMPETKU
==========================================
Periode demo: bulan Desember 2026
Mencatat transaksi:

  Masuk : Rp5.200.000 [Gaji] Gaji bulan ini
  Keluar: Rp450.000 [Makanan] Belanja mingguan
[Peringatan Anggaran] Anggaran Makanan hampir habis: terpakai Rp1.400.000 dari batas Rp1.500.000 (93%).
  Keluar: Rp950.000 [Makanan] Katering acara keluarga
  Keluar: Rp180.000 [Transportasi] Bensin dan parkir
[Peringatan Anggaran] Anggaran Hiburan terlampaui: terpakai Rp420.000 dari batas Rp400.000 (105%).
  Keluar: Rp420.000 [Hiburan] Tiket konser

======================================
           LAPORAN DOMPETKU
======================================
Periode          : 2026-12-01 s.d. 2026-12-20
Total Pemasukan  : Rp5.200.000
Total Pengeluaran: Rp2.000.000
Saldo            : Rp3.200.000

Pemasukan per kategori:
  Gaji           : Rp5.200.000

Pengeluaran per kategori:
  Makanan        : Rp1.400.000
  Hiburan        : Rp420.000
  Transportasi   : Rp180.000

Demo selesai. Data demo berada di memori dan tidak tersimpan ke berkas.
```

---

## Arsitektur & Prinsip SOLID

Kode disusun berlapis dengan arah ketergantungan satu arah menuju inti domain (`cli.py` → `adapters/` & `services/` → `ports/` → `domain/`):

- **S — Single Responsibility**: Tiap modul memiliki satu alasan untuk berubah (`ValidasiStandar`, `RepositoriJSON`, `LayananAnggaran`, `LayananDompet`, serta masing-masing `Formatter*`).
- **O — Open/Closed**: Penambahan format ekspor (`FormatterLaporan`) dan *channel* notifikasi (`ChannelNotifikasi`) cukup dengan menambah kelas baru tanpa mengubah layanan inti.
- **L — Liskov Substitution**: `RepositoriMemori` ↔ `RepositoriJSON` dan ketiga formatter diuji dengan suite perilaku yang sama lewat `@pytest.mark.parametrize`.
- **I — Interface Segregation**: Port repositori dipecah menjadi `PembacaTransaksi` dan `PenulisTransaksi`; layanan baca (`LayananAnggaran`, `LayananLaporan`) hanya menerima `PembacaTransaksi`.
- **D — Dependency Inversion**: Seluruh layanan bergantung pada abstraksi (ABC); perakitan implementasi konkret dilakukan terpusat di *composition root* `cli.py`.

Detail lengkap dan diagram arsitektur tersedia di [docs/03_desain_solid.md](docs/03_desain_solid.md).

---

## Struktur Direktori

```text
dompetku/
├── .github/
│   ├── pull_request_template.md        # Templat peninjauan PR
│   └── workflows/ci.yml                # Pipeline CI (pytest + coverage, Python 3.10–3.12)
├── docs/
│   ├── 01_kebutuhan.md                 # Kebutuhan fungsional & non-fungsional (FR/NFR)
│   ├── 02_user_stories.md              # User story & kriteria penerimaan
│   ├── 03_desain_solid.md              # Arsitektur berlapis dan penerapan SOLID
│   ├── 04_alur_git_dan_pull_request.md # Strategi cabang, konvensi commit, bukti PR
│   └── 05_pengujian.md                 # Strategi, pemetaan kasus uji, hasil & coverage
├── src/dompetku/
│   ├── domain/                         # Entitas inti (Transaksi, Kategori) — tanpa I/O
│   ├── ports/                          # Antarmuka (ABC): repositori baca/tulis, notifikasi
│   ├── adapters/                       # Implementasi JSON/memori, channel konsol/berkas
│   ├── services/                       # Validator, anggaran, dompet, laporan, formatter
│   ├── cli.py                          # Composition root + demo CLI
│   └── uang.py                         # Pemformatan mata uang rupiah
├── tests/                              # 69 kasus uji pytest (cakupan 97%)
├── pyproject.toml                      # Konfigurasi paket, pytest, dan coverage
└── README.md
```

---

## Peta Pemenuhan Kriteria Tugas

| Kriteria Penilaian | Bukti Implementasi |
| --- | --- |
| Kejelasan kebutuhan | [docs/01_kebutuhan.md](docs/01_kebutuhan.md) (FR-01…FR-09, NFR-01…NFR-06) dan [docs/02_user_stories.md](docs/02_user_stories.md) (US-01…US-08). |
| Kualitas desain & kode | [docs/03_desain_solid.md](docs/03_desain_solid.md) + arsitektur `domain/ ports/ adapters/ services/` dengan penerapan tiap prinsip SOLID. |
| Kerapian riwayat Git | Commit mengikuti *Conventional Commits*, 2 *pull request* dengan merge `--no-ff`, cabang fitur dihapus setelah merge — rincian di [docs/04_alur_git_dan_pull_request.md](docs/04_alur_git_dan_pull_request.md). |
| Kelengkapan pengujian | 69 kasus uji lulus dengan cakupan total 97% (417 pernyataan), dijalankan otomatis di CI pada Python 3.10–3.12 — [docs/05_pengujian.md](docs/05_pengujian.md) & [.github/workflows/ci.yml](.github/workflows/ci.yml). |

---

## Dokumentasi

Baca berurutan untuk gambaran menyeluruh:
1. [Kebutuhan Fungsional & Non-Fungsional](docs/01_kebutuhan.md)
2. [User Stories & Kriteria Penerimaan](docs/02_user_stories.md)
3. [Desain Arsitektur & SOLID](docs/03_desain_solid.md)
4. [Alur Git & Pull Request](docs/04_alur_git_dan_pull_request.md)
5. [Strategi & Hasil Pengujian](docs/05_pengujian.md)

---

## Batasan dan Asumsi Singkat

Aplikasi dirancang untuk satu pengguna, satu perangkat, dan satu mata uang (rupiah), tanpa koneksi ke layanan eksternal. Notifikasi email/SMS hanya disediakan sebagai *stub* berkas (`outbox/`). Rincian lengkap terdapat pada [docs/01_kebutuhan.md](docs/01_kebutuhan.md).
