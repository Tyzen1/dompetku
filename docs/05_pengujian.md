# Strategi dan Hasil Pengujian

## 1. Pendekatan

Pengujian Dompetku berlapis mengikuti piramida pengujian:

- **Unit test** — menguji setiap kelas secara terpisah menggunakan test double di titik port (mis. `ChannelRekam` menggantikan channel notifikasi di `tests/test_dompet.py`), sehingga kegagalan mudah dilokalisasi.
- **Test substitusi (bukti LSP)** — satu suite perilaku dijalankan terhadap beberapa implementasi antarmuka yang sama (dua repositori, tiga formatter) lewat `@pytest.mark.parametrize`.
- **Test integrasi** — menyatukan domain, layanan, repositori JSON, dan channel berkas nyata pada folder sementara `tmp_path` (`tests/test_integrasi.py`), tanpa mengganti komponen.
- **Pengujian otomatis di CI** — pipeline GitHub Actions menjalankan seluruh suite pada Python 3.10, 3.11, dan 3.12 di setiap push dan pull request (NFR-03).

Alat: `pytest`, `pytest-cov`. Determinisme dijaga dengan tanggal uji tetap (mis. `HARI = date(2026, 12, 15)`) dan parameter `hari_ini` pada `LayananAnggaran`, sehingga hasil tidak tergantung tanggal eksekusi.

## 2. Cara Menjalankan

```bash
# di dalam folder proyek
pip install -e ".[dev]"     # atau: pip install pytest pytest-cov

pytest                                  # seluruh kasus uji
pytest --cov=dompetku --cov-report=term-missing   # dengan cakupan
```

## 3. Pemetaan User Story / FR ke Kasus Uji

| Kebutuhan | Berkas uji | Contoh kasus utama |
| --- | --- | --- |
| US-01 / FR-01 pemasukan | `test_dompet.py` | `test_catat_pemasukan_tersimpan_dan_tak_memicu_anggaran` |
| US-02 / FR-02 pengeluaran kategori | `test_validator.py`, `test_laporan.py` | `test_kombinasi_tipe_dan_kategori_yang_tidak_cocok_ditolak` |
| US-03 / FR-03 validasi | `test_validator.py` | `test_jumlah_nol_dan_negatif_ditolak`, `test_tanggal_masa_depan_ditolak`, `test_jumlah_nan_ditolak` |
| US-04 / FR-04 persistensi | `test_repositori.py`, `test_integrasi.py` | `test_json_persisten_antar_instance`, `test_data_tetap_ada_setelah_dibuka_ulang` |
| US-05 / FR-05 laporan | `test_laporan.py` | `test_ringkasan_hanya_menghitung_periode_tersebut`, `test_rincian_kategori_diurutkan_dari_total_terbesar` |
| US-06 / FR-06 ekspor | `test_ekspor.py` | `test_csv_dapat_diurai_kembali`, `test_markdown_memuat_tabel_total` |
| US-07 / FR-07, FR-08 anggaran & peringatan | `test_anggaran.py`, `test_dompet.py`, `test_integrasi.py` | `test_pemakaian_80_persen_...`, `test_peringatan_tercatat_di_berkas_outbox` |
| US-08 / FR-09 demo | `test_integrasi.py` | `test_demo_cli_berjalan_tanpa_galat_dan_menampilkan_laporan` |
| LSP (substitusi implementasi) | `test_repositori.py`, `test_ekspor.py` | fixture `repositori` params memori/json; parametrize formatter teks/md/csv |

## 4. Rincian Kasus Uji per Modul

| Berkas uji | Jumlah | Fokus |
| --- | ---: | --- |
| `test_uang.py` | 5 | Format rupiah (ribuan titik, desimal koma, negatif). |
| `test_validator.py` | 10 | Aturan FR-03: angka sah/NaN/nol/negatif, tanggal masa depan & format, kategori tak dikenal dan tak cocok tipe. |
| `test_repositori.py` | 13 | Perilaku baca/tulis pada 2 implementasi (LSP), inklusivitas periode, persistensi antar instance, berkas rusak. |
| `test_anggaran.py` | 9 | Ambang 80%/100%, kategori tanpa batas, batas nol, transaksi luar bulan, urutan keterkritisan. |
| `test_notifikasi.py` | 3 | Channel konsol (stdout) dan stub berkas (baris per pesan, pembuatan folder). |
| `test_dompet.py` | 8 | Use case: tersimpan, ditolak tanpa data parsial, pesan peringatan benar (teks, rupiah, persen), multi-channel, tanpa anggaran. |
| `test_laporan.py` | 8 | Agregasi periode inklusif, saldo, urutan rincian, formatter teks, saldo negatif. |
| `test_ekspor.py` | 8 | Markdown dan CSV, CSV dapat diurai ulang, konsistensi angka antar formatter (LSP). |
| `test_integrasi.py` | 5 | Alur ujung-ke-ujung, data utuh setelah dibuka ulang, outbox berkas, input tak sah, demo CLI. |
| **Total** | **69** | Semua lulus. |

## 5. Hasil Pelaksanaan Terakhir

Hasil eksekusi `pytest --cov=dompetku` (Python 3.12, lokal):

- **69 kasus uji lulus** dalam sekitar 0,1 detik.
- **Cakupan total 97%** dari 417 pernyataan. Per modul: seluruh modul domain, port, layanan, dan adapter memori/notifikasi/formatter **100%**; `validator.py` 94%, `json_repo.py` 95%, `cli.py` 87% (sisa baris adalah cabang CLI yang jarang dipakai, mis. argumen tidak valid).
- Pipeline CI (GitHub Actions) menjalankan konfigurasi yang sama pada Python 3.10–3.12; konfigurasinya identik dengan perintah di bagian 2.

## 6. Batasan Pengujian

- Pengiriman notifikasi nyata (SMTP/gateway SMS) berada di luar lingkup, sehingga channel diuji sebagai stub yang menulis berkas — perilaku kirim antarmuka tetap teruji, medium pengirimannya tidak.
- Pengujian performa dan beban tidak relevan untuk aplikasi lokal satu pengguna dan tidak disertakan.
