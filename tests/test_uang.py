"""Pengujian util format rupiah."""
from decimal import Decimal

from dompetku.uang import format_rupiah


def test_bilangan_bulat_memakai_titik_ribuan():
    assert format_rupiah(Decimal("5200000")) == "Rp5.200.000"


def test_nol():
    assert format_rupiah(Decimal("0")) == "Rp0"


def test_pecahan_dua_desimal_dengan_koma():
    assert format_rupiah(Decimal("1050.5")) == "Rp1.050,50"


def test_nilai_negatif_memakai_minus_di_depan():
    assert format_rupiah(Decimal("-50000")) == "-Rp50.000"


def test_menerima_int_dan_string():
    assert format_rupiah(1000) == "Rp1.000"
    assert format_rupiah("2500") == "Rp2.500"
