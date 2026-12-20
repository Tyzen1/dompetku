# Alur Git dan Pull Request

Dokumen ini menjelaskan strategi pengelolaan repositori yang dipakai selama pengembangan Dompetku beserta bukti riwayatnya. Riwayat lengkap dapat diperiksa langsung dengan `git log --oneline --graph`.

## 1. Strategi Cabang

- `main` — cabang stabil. Setiap merge ke `main` wajib berupa pull request yang lulus seluruh unit test di pipeline CI (`.github/workflows/ci.yml`).
- `feature/<nama>` — cabang kerja untuk satu fitur atau satu perbaikan, dibuat dari `main` terkini dan dihapus setelah merge. Selama pengembangan ini dipakai dua cabang: `feature/anggaran-notifikasi` dan `feature/laporan`.
- Tidak ada pekerjaan fitur yang dilakukan langsung di `main`.

## 2. Konvensi Pesan Commit

Pesan commit mengikuti *Conventional Commits* dengan tipe dalam bahasa yang umum dipakai tooling:

| Tipe | Kegunaan | Contoh dari repositori ini |
| --- | --- | --- |
| `feat` | Fitur baru | `feat: layanan anggaran bulanan dengan ambang peringatan` |
| `fix` | Perbaikan perilaku | `fix: peringatan anggaran hanya dikirim untuk kategori yang baru dicatat` |
| `docs` | Dokumentasi | `docs: susun kebutuhan fungsional, non-fungsional, dan user story` |
| `test` | Penambahan/perbaikan pengujian | `test: uji integrasi ujung-ke-ujung alur pencatatan dan laporan` |
| `refactor` | Perbaikan struktur tanpa ubah perilaku | `refactor: jadikan ambang persen konstanta kelas (masukan tinjauan PR #1)` |
| `chore` | Perancah dan konfigurasi | `chore: inisialisasi struktur proyek dan konfigurasi pytest` |
| `ci` | Pipeline CI | `ci: pipeline GitHub Actions menjalankan pytest pada tiga versi Python` |

Aturan tambahan yang dijaga: satu commit berisi satu tujuan yang koheren (kode **dan** unit test-nya ikut dalam commit yang sama), sehingga setiap commit dapat diuji.

## 3. Alur Pull Request

1. Buat cabang fitur: `git checkout -b feature/<nama>`.
2. Kerjakan perubahan dalam commit kecil yang mengikuti konvensi; pastikan `pytest` lulus sebelum setiap commit.
3. Dorong cabang ke GitHub/GitLab dan buka pull request ke `main` (templat tersedia di `.github/pull_request_template.md`).
4. Tinjauan (review): pemeriksa memakai daftar periksa templat — lulus unit test, test baru untuk perilaku baru, desain tidak menurun, dokumen terkini. Masukan ditindaklanjuti dengan commit `refactor`/`fix` di cabang yang sama.
5. Merge dengan `--no-ff` agar batas fitur terlihat di riwayat, lalu hapus cabang fitur.

## 4. Bukti Pull Request yang Dilakukan

### PR #1 — Fitur anggaran dan notifikasi

| Butir | Nilai |
| --- | --- |
| Cabang | `feature/anggaran-notifikasi` (dari `main` @ `71c1929`) |
| Judul | Fitur anggaran bulanan dan channel notifikasi |
| Kebutuhan terkait | US-07, FR-07, FR-08 |
| Commit | `f841a1a` feat layanan anggaran · `7b897d8` refactor ambang persen (hasil tinjauan) · `ccb5c96` feat port/adapter notifikasi · `2549df7` feat layanan dompet |
| Catatan tinjauan | Angka 80/100 yang tercecer di kode diubah menjadi konstanta kelas `AMBANG_PERINGATAN` dan `AMBANG_TERLAMPAUI` (commit `7b897d8`). |
| Merge commit | `d4adb1e` — `Merge pull request #1 from peserta/feature/anggaran-notifikasi` |
| Cabang setelah merge | Dihapus |

### PR #2 — Fitur laporan dan formatter ekspor

| Butir | Nilai |
| --- | --- |
| Cabang | `feature/laporan` (dari `main` @ `d4adb1e`) |
| Judul | Laporan ringkasan dan tiga formatter ekspor |
| Kebutuhan terkait | US-05, US-06, FR-05, FR-06 |
| Commit | `892a073` feat layanan laporan + formatter teks · `0edb952` feat formatter markdown/csv |
| Catatan tinjauan | `LayananLaporan` dituntaskan hanya bergantung pada `PembacaTransaksi` (ISP); formatter ditambah tanpa mengubah kode inti (OCP). |
| Merge commit | `43c3453` — `Merge pull request #2 from peserta/feature/laporan` |
| Cabang setelah merge | Dihapus |

### Riwayat lengkap

```
c1b043b chore: inisialisasi struktur proyek dan konfigurasi pytest
aa2967d docs: susun kebutuhan fungsional, non-fungsional, dan user story
e5f15aa feat: model domain transaksi, kategori, dan util format rupiah
a7b8eb7 feat: validasi input transaksi beserta unit testnya
71c1929 feat: port repositori serta implementasi memori dan JSON
f841a1a feat: layanan anggaran bulanan dengan ambang peringatan        ─┐
7b897d8 refactor: jadikan ambang persen konstanta kelas (tinjauan #1)   │ cabang
ccb5c96 feat: port dan adapter channel notifikasi                       │ feature/
2549df7 feat: layanan dompet orkestrasi validasi, penyimpanan, dst.    ─┘ anggaran-notifikasi
d4adb1e Merge pull request #1 from peserta/feature/anggaran-notifikasi
892a073 feat: layanan laporan ringkasan dengan formatter teks          ─┐ cabang
0edb952 feat: formatter ekspor markdown dan csv                        ─┘ feature/laporan
43c3453 Merge pull request #2 from peserta/feature/laporan
7ccc63e fix: peringatan anggaran hanya dikirim untuk kategori yang baru dicatat
f7185d2 feat: CLI demo sebagai composition root aplikasi
26a6bf9 test: uji integrasi ujung-ke-ujung alur pencatatan dan laporan
307f2f5 ci: pipeline GitHub Actions menjalankan pytest pada tiga versi Python
184b5de test: tambahkan kasus pengujian demo CLI
```

## 5. CI pada Pull Request

`.github/workflows/ci.yml` berjalan pada setiap push dan pull request ke `main` dengan matriks Python 3.10, 3.11, dan 3.12: memasang proyek (`pip install -e ".[dev]"`) lalu menjalankan `pytest --cov=dompetku`. Pull request hanya di-merge bila seluruh pekerjaan matriks hijau.

## 6. Catatan Untuk Penguji

- Repositori ini dikumpulkan sebagai arsip ZIP beserta direktori `.git` sehingga riwayat, cabang yang sudah merge, dan merge commit dapat diperiksa langsung (`git log --oneline --graph`, `git show d4adb1e`).
- Nama akun `peserta` pada pesan merge adalah nama pengguna tempatan; saat repositori diunggah ke GitHub/GitLab milik peserta, alur dan isi pull request berjalan sama persis dengan yang didokumentasikan di sini.
