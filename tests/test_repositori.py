"""Pengujian repositori transaksi: memori dan JSON.

Kasus perilaku dijalankan pada kedua implementasi lewat parametrize —
ini juga bukti konkret Liskov Substitution: kedua repositori dapat
menggantikan abstraksi `RepositoriTransaksi` tanpa mengubah kasus uji.
"""
from datetime import date
from decimal import Decimal

import pytest

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.adapters.json_repo import RepositoriJSON
from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.domain.exceptions import KesalahanPenyimpanan
from dompetku.ports.repository import RepositoriTransaksi


def buat_transaksi(
    id: str = "t-1",
    tipe=TipeTransaksi.PENGELUARAN,
    kategori=Kategori.MAKANAN,
    jumlah="45000",
    tanggal=date(2026, 12, 10),
    catatan="Makan siang",
) -> Transaksi:
    return Transaksi(
        id=id,
        tipe=tipe,
        kategori=kategori,
        jumlah=Decimal(jumlah),
        tanggal=tanggal,
        catatan=catatan,
    )


@pytest.fixture(params=["memori", "json"])
def repositori(request, tmp_path) -> RepositoriTransaksi:
    """Dua implementasi repositori yang saling menggantikan (LSP)."""
    if request.param == "memori":
        return RepositoriMemori()
    return RepositoriJSON(tmp_path / "data" / "dompet.json")


def test_repositori_mengimplementasi_port(repositori):
    assert isinstance(repositori, RepositoriTransaksi)


def test_simpan_lalu_baca_kembali(repositori):
    t = buat_transaksi()
    repositori.simpan(t)
    assert repositori.semua() == [t]


def test_semua_mengembalikan_salinan(repositori):
    repositori.simpan(buat_transaksi())
    repositori.semua().clear()
    assert len(repositori.semua()) == 1


def test_dalam_periode_inklusif_di_kedua_ujung(repositori):
    repositori.simpan(buat_transaksi(id="a", tanggal=date(2026, 12, 1)))
    repositori.simpan(buat_transaksi(id="b", tanggal=date(2026, 12, 15)))
    repositori.simpan(buat_transaksi(id="c", tanggal=date(2026, 12, 31)))
    hasil = repositori.dalam_periode(date(2026, 12, 1), date(2026, 12, 31))
    assert [t.id for t in hasil] == ["a", "b", "c"]
    assert repositori.dalam_periode(date(2027, 1, 1), date(2027, 12, 31)) == []


def test_periode_tahun_berbeda_tidak_tercampur(repositori):
    repositori.simpan(buat_transaksi(id="des", tanggal=date(2026, 12, 20)))
    repositori.simpan(buat_transaksi(id="nov", tanggal=date(2025, 11, 20)))
    hasil = repositori.dalam_periode(date(2026, 12, 1), date(2026, 12, 31))
    assert [t.id for t in hasil] == ["des"]


def test_json_persisten_antar_instance(tmp_path):
    """FR-04: data tetap terbaca oleh instance baru pada berkas yang sama."""
    jalur = tmp_path / "data" / "dompet.json"
    repositori1 = RepositoriJSON(jalur)
    repositori1.simpan(buat_transaksi(id="t-1"))
    repositori1.simpan(
        buat_transaksi(id="t-2", tipe=TipeTransaksi.PEMASUKAN, kategori=Kategori.GAJI, jumlah="5200000", catatan="")
    )

    repositori2 = RepositoriJSON(jalur)
    assert [t.id for t in repositori2.semua()] == ["t-1", "t-2"]
    t2 = repositori2.semua()[1]
    assert t2.jumlah == Decimal("5200000")
    assert t2.tipe is TipeTransaksi.PEMASUKAN
    assert t2.kategori is Kategori.GAJI


def test_json_berkas_belum_ada_dianggap_kosong(tmp_path):
    repositori = RepositoriJSON(tmp_path / "baru.json")
    assert repositori.semua() == []


def test_json_isi_rusak_melempar_kesalahan_penyimpanan(tmp_path):
    jalur = tmp_path / "rusak.json"
    jalur.write_text("ini bukan json", encoding="utf-8")
    with pytest.raises(KesalahanPenyimpanan, match="Gagal membaca"):
        RepositoriJSON(jalur)
