"""Pengujian integrasi ujung-ke-ujung (FR-01 s.d. FR-08, US-04, US-07).

Menyatukan lapisan domain, layanan, adapter JSON, dan notifikasi tanpa
mengganti komponen dengan test double (kecuali channel berkas yang memang
stub nyata aplikasi ini).
"""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from dompetku.adapters.json_repo import RepositoriJSON
from dompetku.adapters.notifikasi import ChannelBerkas
from dompetku.cli import bangun_layanan_dompet
from dompetku.domain.entities import Kategori
from dompetku.domain.exceptions import KesalahanValidasi
from dompetku.services.formatter_csv import FormatterCSV
from dompetku.services.laporan import LayananLaporan

HARI = date(2026, 12, 20)


@pytest.fixture
def lingkup(tmp_path):
    """Satu skenario lengkap: repositori JSON, channel berkas, anggaran kecil."""
    jalur_data = tmp_path / "data" / "dompet.json"
    jalur_outbox = tmp_path / "outbox" / "email.log"
    repositori = RepositoriJSON(jalur_data)
    channel = ChannelBerkas(jalur_outbox)
    batas = {Kategori.MAKANAN: Decimal("1000000"), Kategori.HIBURAN: Decimal("400000")}
    dompet = bangun_layanan_dompet(repositori, channel=[channel], batas_bulanan=batas)
    laporan = LayananLaporan(repositori)
    return dompet, laporan, repositori, jalur_data, jalur_outbox


def test_alur_lengkap_tercatat_dan_terlaporkan(lingkup):
    dompet, laporan, repositori, _, _ = lingkup
    dompet.catat("pemasukan", "5200000", "gaji", HARI, "Gaji")
    dompet.catat("pengeluaran", "600000", "makanan", HARI - timedelta(days=1), "Belanja")
    dompet.catat("pengeluaran", "500000", "makanan", HARI, "Katering")  # total 110% batas

    hasil = laporan.ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert hasil.total_pemasukan == Decimal("5200000")
    assert hasil.total_pengeluaran == Decimal("1100000")
    assert hasil.saldo == Decimal("4100000")
    assert len(repositori.semua()) == 3

    csv_rows = FormatterCSV().format(hasil)
    assert "1100000" in csv_rows


def test_data_tetap_ada_setelah_dibuka_ulang(lingkup):
    """US-04: instance baru pada berkas yang sama membaca seluruh transaksi."""
    dompet, laporan, _, jalur_data, _ = lingkup
    dompet.catat("pemasukan", "1000000", "gaji", HARI)
    dompet.catat("pengeluaran", "250000", "makanan", HARI)

    repositori_baru = RepositoriJSON(jalur_data)
    laporan_baru = LayananLaporan(repositori_baru)
    hasil = laporan_baru.ringkasan(date(2026, 12, 1), date(2026, 12, 31))
    assert hasil.total_pemasukan == Decimal("1000000")
    assert hasil.total_pengeluaran == Decimal("250000")


def test_peringatan_tercatat_di_berkas_outbox(lingkup):
    dompet, _, _, _, jalur_outbox = lingkup
    dompet.catat("pengeluaran", "600000", "makanan", HARI)  # 60%: belum
    dompet.catat("pengeluaran", "500000", "makanan", HARI)  # 110%: terlampaui
    isi = jalur_outbox.read_text(encoding="utf-8")
    assert isi.count("Peringatan Anggaran") == 1
    assert "terlampaui" in isi and "Rp1.100.000" in isi


def test_transaksi_tidak_sah_tidak_meninggalkan_data(lingkup):
    dompet, laporan, repositori, _, jalur_outbox = lingkup
    with pytest.raises(KesalahanValidasi):
        dompet.catat("pengeluaran", "-5", "makanan", HARI)
    assert repositori.semua() == []
    assert not jalur_outbox.exists() or jalur_outbox.read_text(encoding="utf-8") == ""


def test_demo_cli_berjalan_tanpa_galat_dan_menampilkan_laporan(capsys):
    """US-08: satu perintah demo menampilkan peringatan dan laporan akhir."""
    from dompetku.cli import jalankan_demo

    jalankan_demo()
    keluaran = capsys.readouterr().out
    assert "DEMO DOMPETKU" in keluaran
    assert "Peringatan Anggaran" in keluaran
    assert "LAPORAN DOMPETKU" in keluaran
    assert "Total Pemasukan" in keluaran
