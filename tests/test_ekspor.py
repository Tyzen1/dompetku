"""Pengujian formatter Markdown dan CSV (FR-06).

Semua formatter menerima `Ringkasan` yang sama dan menghasilkan angka yang
konsisten — bukti Liskov Substitution untuk keluarga `FormatterLaporan`.
"""
import csv
from datetime import date
from decimal import Decimal
from io import StringIO

import pytest

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.services.formatter_csv import FormatterCSV
from dompetku.services.formatter_markdown import FormatterMarkdown
from dompetku.services.formatter_teks import FormatterTeks
from dompetku.services.laporan import FormatterLaporan, LayananLaporan


@pytest.fixture
def ringkasan():
    repo = RepositoriMemori()
    repo.simpan(Transaksi("gaji", TipeTransaksi.PEMASUKAN, Kategori.GAJI,
                          Decimal("5200000"), date(2026, 12, 5)))
    repo.simpan(Transaksi("makan", TipeTransaksi.PENGELUARAN, Kategori.MAKANAN,
                          Decimal("1400000"), date(2026, 12, 7)))
    repo.simpan(Transaksi("hiburan", TipeTransaksi.PENGELUARAN, Kategori.HIBURAN,
                          Decimal("420000"), date(2026, 12, 14)))
    return LayananLaporan(repo).ringkasan(date(2026, 12, 1), date(2026, 12, 31))


def test_formatter_mengimplementasikan_kontrak():
    assert isinstance(FormatterMarkdown(), FormatterLaporan)
    assert isinstance(FormatterCSV(), FormatterLaporan)


def test_markdown_memuat_tabel_total(ringkasan):
    teks = FormatterMarkdown().format(ringkasan)
    assert teks.startswith("# Laporan Dompetku")
    assert "| Total Pemasukan | Rp5.200.000 |" in teks
    assert "| Saldo | Rp3.380.000 |" in teks
    assert "| Makanan | Rp1.400.000 |" in teks
    assert teks.count("| --- | ---: |") == 3  # tabel total + dua tabel kategori


def test_markdown_periode_tanpa_transaksi():
    hasil = LayananLaporan(RepositoriMemori()).ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    teks = FormatterMarkdown().format(hasil)
    assert teks.count("_Tidak ada transaksi._") == 2


def test_csv_dapat_diurai_kembali(ringkasan):
    teks = FormatterCSV().format(ringkasan)
    baris = list(csv.reader(StringIO(teks)))
    assert baris[0] == ["jenis", "kategori", "jumlah"]
    assert ["pemasukan", "Gaji", "5200000"] in baris
    assert ["pengeluaran", "Makanan", "1400000"] in baris
    assert ["pengeluaran", "Hiburan", "420000"] in baris
    assert baris[-3] == ["total_pemasukan", "", "5200000"]
    assert baris[-2] == ["total_pengeluaran", "", "1820000"]
    assert baris[-1] == ["saldo", "", "3380000"]


def test_csv_tanpa_pemisah_ribuan(ringkasan):
    teks = FormatterCSV().format(ringkasan)
    assert "5.200.000" not in teks and "5,200,000" not in teks


@pytest.mark.parametrize(
    ("formatter", "saldo_diharapkan"),
    [
        (FormatterTeks, "Rp3.380.000"),
        (FormatterMarkdown, "Rp3.380.000"),
        (FormatterCSV, "3380000"),  # CSV memakai angka mentah tanpa pemisah
    ],
    ids=["teks", "md", "csv"],
)
def test_semua_formatter_menerima_ringkasan_sama_dengan_angka_konsisten(ringkasan, formatter, saldo_diharapkan):
    """LSP: setiap formatter dapat menggantikan abstraksi tanpa kejutan."""
    teks = formatter().format(ringkasan)
    assert saldo_diharapkan in teks  # nilai saldo sama di semua format
