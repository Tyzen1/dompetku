"""Pengujian layanan laporan dan formatter teks (FR-05, FR-06)."""
from datetime import date
from decimal import Decimal

import pytest

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.services.formatter_teks import FormatterTeks
from dompetku.services.laporan import LayananLaporan


def transaksi(id: str, tipe, kategori, jumlah: str, tanggal: date) -> Transaksi:
    return Transaksi(id=id, tipe=tipe, kategori=kategori, jumlah=Decimal(jumlah), tanggal=tanggal)


@pytest.fixture
def repo_isi() -> RepositoriMemori:
    repo = RepositoriMemori()
    repo.simpan(transaksi("gaji", TipeTransaksi.PEMASUKAN, Kategori.GAJI, "5200000", date(2026, 12, 5)))
    repo.simpan(transaksi("makan-1", TipeTransaksi.PENGELUARAN, Kategori.MAKANAN, "450000", date(2026, 12, 7)))
    repo.simpan(transaksi("makan-2", TipeTransaksi.PENGELUARAN, Kategori.MAKANAN, "950000", date(2026, 12, 12)))
    repo.simpan(transaksi("hiburan", TipeTransaksi.PENGELUARAN, Kategori.HIBURAN, "420000", date(2026, 12, 14)))
    repo.simpan(transaksi("nov", TipeTransaksi.PENGELUARAN, Kategori.TAGIHAN, "700000", date(2026, 11, 30)))
    repo.simpan(transaksi("jan", TipeTransaksi.PEMASUKAN, Kategori.LAINNYA, "100000", date(2027, 1, 2)))
    return repo


def test_ringkasan_hanya_menghitung_periode_tersebut(repo_isi):
    laporan = LayananLaporan(repo_isi)
    hasil = laporan.ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert hasil.total_pemasukan == Decimal("5200000")
    assert hasil.total_pengeluaran == Decimal("1820000")  # makanan + hiburan, tanpa tagihan November
    assert hasil.saldo == Decimal("3380000")


def test_batas_periode_inklusif(repo_isi):
    laporan = LayananLaporan(repo_isi)
    hasil = laporan.ringkasan(date(2026, 11, 30), date(2026, 11, 30))
    assert hasil.total_pengeluaran == Decimal("700000")


def test_rincian_kategori_diurutkan_dari_total_terbesar(repo_isi):
    hasil = LayananLaporan(repo_isi).ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert [(r.kategori, r.total) for r in hasil.rincian_pengeluaran] == [
        (Kategori.MAKANAN, Decimal("1400000")),
        (Kategori.HIBURAN, Decimal("420000")),
    ]


def test_periode_tanpa_transaksi_menghasilkan_nol():
    hasil = LayananLaporan(RepositoriMemori()).ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert hasil.total_pemasukan == Decimal("0")
    assert hasil.total_pengeluaran == Decimal("0")
    assert hasil.rincian_pengeluaran == ()


def test_periode_terbalik_ditolak(repo_isi):
    with pytest.raises(ValueError, match="setelah"):
        LayananLaporan(repo_isi).ringkasan(date(2026, 12, 31), date(2026, 12, 1))


def test_formatter_teks_menampilkan_total_dan_rincian(repo_isi):
    laporan = LayananLaporan(repo_isi)
    hasil = laporan.ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    teks = laporan.render(hasil, FormatterTeks())
    assert "LAPORAN DOMPETKU" in teks
    assert "2026-12-01 s.d. 2026-12-31" in teks
    assert "Total Pemasukan" in teks and "Rp5.200.000" in teks
    assert "Total Pengeluaran" in teks and "Rp1.820.000" in teks
    assert "Saldo" in teks and "Rp3.380.000" in teks
    assert "Makanan" in teks and "Hiburan" in teks
    assert teks.index("Makanan") < teks.index("Hiburan")  # urutan total terbesar


def test_formatter_teks_menandai_bagian_kosong():
    hasil = LayananLaporan(RepositoriMemori()).ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    teks = FormatterTeks().format(hasil)
    assert teks.count("(tidak ada transaksi)") == 2


def test_formatter_teks_menyajikan_saldo_negatif_dengan_minus():
    repo = RepositoriMemori()
    repo.simpan(transaksi("keluar", TipeTransaksi.PENGELUARAN, Kategori.MAKANAN, "50000", date(2026, 12, 2)))
    hasil = LayananLaporan(repo).ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert "Saldo" in FormatterTeks().format(hasil)
    assert "-Rp50.000" in FormatterTeks().format(hasil)
