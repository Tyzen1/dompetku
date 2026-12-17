"""Pengujian layanan dompet (use case pencatatan, FR-01 s.d. FR-08)."""
from datetime import date
from decimal import Decimal

import pytest

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.domain.entities import Kategori, TipeTransaksi
from dompetku.domain.exceptions import KesalahanValidasi
from dompetku.ports.notifikasi import ChannelNotifikasi
from dompetku.services.anggaran import LayananAnggaran
from dompetku.services.dompet import LayananDompet
from dompetku.services.validator import ValidasiStandar

HARI = date(2026, 12, 15)


class ChannelRekam(ChannelNotifikasi):
    """Test double: merekam pesan tanpa efek samping."""

    def __init__(self) -> None:
        self.pesan: list[tuple[str, str]] = []

    def kirim(self, judul: str, pesan: str) -> None:
        self.pesan.append((judul, pesan))


def buat_dompet(channel=None, batas_makanan=Decimal("1500000")) -> tuple[LayananDompet, RepositoriMemori, ChannelRekam]:
    repo = RepositoriMemori()
    rekam = ChannelRekam()
    anggaran = LayananAnggaran(repo, {Kategori.MAKANAN: batas_makanan})
    dompet = LayananDompet(repo, ValidasiStandar(), anggaran, channel or [rekam])
    return dompet, repo, rekam


def test_catat_pemasukan_tersimpan_dan_tak_memicu_anggaran():
    dompet, repo, rekam = buat_dompet()
    transaksi, peringatan = dompet.catat("pemasukan", 5200000, "gaji", HARI, " Gaji bulan ini ")
    assert repo.semua() == [transaksi]
    assert transaksi.tipe is TipeTransaksi.PEMASUKAN
    assert transaksi.jumlah == Decimal("5200000")
    assert transaksi.catatan == "Gaji bulan ini"
    assert transaksi.id  # id terisi otomatis
    assert peringatan == []
    assert rekam.pesan == []


def test_catat_input_tidak_sah_ditolak_tanpa_menyimpan():
    dompet, repo, rekam = buat_dompet()
    with pytest.raises(KesalahanValidasi):
        dompet.catat("pengeluaran", 0, "makanan", HARI)
    assert repo.semua() == []
    assert rekam.pesan == []


def test_pengeluaran_melewati_batas_memicu_pesan_terlampaui():
    dompet, _, rekam = buat_dompet()
    _, peringatan = dompet.catat("pengeluaran", "1800000", "makanan", HARI)
    assert peringatan[0].status == "terlampaui"
    assert len(rekam.pesan) == 1
    judul, pesan = rekam.pesan[0]
    assert judul == "Peringatan Anggaran"
    assert "terlampaui" in pesan
    assert "Rp1.800.000" in pesan and "(120%)" in pesan


def test_pengeluaran_mendekati_batas_memicu_pesan_hampir():
    dompet, _, rekam = buat_dompet()
    _, peringatan = dompet.catat("pengeluaran", "1400000", "makanan", HARI)  # 93%
    assert peringatan[0].status == "hampir"
    assert "hampir habis" in rekam.pesan[0][1]


def test_pengeluaran_di_bawah_ambang_tak_memicu_pesan():
    dompet, _, rekam = buat_dompet()
    _, peringatan = dompet.catat("pengeluaran", "450000", "makanan", HARI)  # 30%
    assert peringatan == []
    assert rekam.pesan == []


def test_dua_pengeluaran_berurutan_memicu_pesan_kedua_kali():
    dompet, _, rekam = buat_dompet()
    dompet.catat("pengeluaran", "900000", "makanan", HARI)   # 60%: belum
    dompet.catat("pengeluaran", "600000", "makanan", HARI)   # total 100%: terpicu
    assert len(rekam.pesan) == 1
    assert "terlampaui" in rekam.pesan[0][1]


def test_peringatan_dikirim_ke_semua_channel_yang_terpasang():
    channel1, channel2 = ChannelRekam(), ChannelRekam()
    dompet, _, _ = buat_dompet(channel=[channel1, channel2])
    dompet.catat("pengeluaran", "1600000", "makanan", HARI)
    assert len(channel1.pesan) == 1 and len(channel2.pesan) == 1


def test_tanpa_layanan_anggaran_tidak_ada_notifikasi():
    repo = RepositoriMemori()
    rekam = ChannelRekam()
    dompet = LayananDompet(repo, ValidasiStandar(), anggaran=None, channel=[rekam])
    dompet.catat("pengeluaran", "9999999", "makanan", HARI)
    assert len(repo.semua()) == 1
    assert rekam.pesan == []
