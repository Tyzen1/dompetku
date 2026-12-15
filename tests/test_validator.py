"""Pengujian validator transaksi (FR-03)."""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from dompetku.domain.entities import Kategori, TipeTransaksi
from dompetku.domain.exceptions import KesalahanValidasi
from dompetku.services.validator import ValidasiStandar


@pytest.fixture
def validator() -> ValidasiStandar:
    return ValidasiStandar()


def test_input_sah_menghasilkan_input_tervalidasi(validator):
    hasil = validator.validasi("pengeluaran", "45000", " makanan ", date(2026, 12, 10))
    assert hasil.tipe is TipeTransaksi.PENGELUARAN
    assert hasil.kategori is Kategori.MAKANAN
    assert hasil.jumlah == Decimal("45000")
    assert hasil.tanggal == date(2026, 12, 10)


def test_kategori_tidak_peka_kapital(validator):
    assert validator.validasi(TipeTransaksi.PEMASUKAN, 1000, "GAJI", date(2026, 12, 1)).kategori is Kategori.GAJI


def test_jumlah_bukan_angka_ditolak(validator):
    with pytest.raises(KesalahanValidasi, match="bukan angka yang sah"):
        validator.validasi("pengeluaran", "abc", "makanan", date(2026, 12, 10))


def test_jumlah_nol_dan_negatif_ditolak(validator):
    for jumlah in ("0", "-10000"):
        with pytest.raises(KesalahanValidasi, match="lebih besar dari 0"):
            validator.validasi("pengeluaran", jumlah, "makanan", date(2026, 12, 10))


def test_jumlah_nan_ditolak(validator):
    with pytest.raises(KesalahanValidasi, match="NaN"):
        validator.validasi("pengeluaran", "NaN", "makanan", date(2026, 12, 10))


def test_tanggal_masa_depan_ditolak(validator):
    besok = date.today() + timedelta(days=1)
    with pytest.raises(KesalahanValidasi, match="masa depan"):
        validator.validasi("pengeluaran", 10000, "makanan", besok)


def test_tanggal_teks_tidak_sah_ditolak(validator):
    with pytest.raises(KesalahanValidasi, match="TTTT-BB-HH"):
        validator.validasi("pengeluaran", 10000, "makanan", "2026-13-40")


def test_kategori_tak_kenal_ditolak_dengan_daftar_pilihan(validator):
    with pytest.raises(KesalahanValidasi, match="Pilihan:"):
        validator.validasi("pengeluaran", 10000, "belanja-luxury", date(2026, 12, 10))


def test_kombinasi_tipe_dan_kategori_yang_tidak_cocok_ditolak(validator):
    with pytest.raises(KesalahanValidasi, match="tidak sesuai"):
        validator.validasi("pemasukan", 10000, "makanan", date(2026, 12, 10))
    with pytest.raises(KesalahanValidasi, match="tidak sesuai"):
        validator.validasi("pengeluaran", 10000, "gaji", date(2026, 12, 10))


def test_tipe_tak_kenal_ditolak(validator):
    with pytest.raises(KesalahanValidasi, match="tidak dikenal"):
        validator.validasi("transfer", 10000, "lainnya", date(2026, 12, 10))
