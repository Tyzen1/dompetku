"""Pengujian layanan anggaran (FR-07, FR-08)."""
from datetime import date
from decimal import Decimal

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.services.anggaran import LayananAnggaran

HARI = date(2026, 12, 15)


def simpan_pengeluaran(repo: RepositoriMemori, kategori: Kategori, jumlah: str) -> None:
    repo.simpan(
        Transaksi(
            id=f"{kategori.value}-{jumlah}",
            tipe=TipeTransaksi.PENGELUARAN,
            kategori=kategori,
            jumlah=Decimal(jumlah),
            tanggal=HARI,
        )
    )


def buat_layanan(repo: RepositoriMemori, **batas: Decimal) -> LayananAnggaran:
    """Konversi argumen kata kunci ('MAKANAN'=...) menjadi kunci enum Kategori."""
    peta = {Kategori[nama]: nilai for nama, nilai in batas.items()}
    return LayananAnggaran(repo, peta)


def test_tanpa_transaksi_tidak_ada_peringatan():
    layanan = buat_layanan(RepositoriMemori(), MAKANAN=Decimal("1500000"))
    assert layanan.peringatan_bulan_ini(hari_ini=HARI) == []


def test_pemakaian_di_bawah_ambang_tidak_memicu_peringatan():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.MAKANAN, "750000")  # 50%
    assert buat_layanan(repo, MAKANAN=Decimal("1500000")).peringatan_bulan_ini(hari_ini=HARI) == []


def test_pemakaian_80_persen_membatasi_atau_lebih_memicu_status_hampir():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.MAKANAN, "1200000")  # 80%
    peringatan = buat_layanan(repo, MAKANAN=Decimal("1500000")).peringatan_bulan_ini(hari_ini=HARI)
    assert len(peringatan) == 1
    assert peringatan[0].status == "hampir"
    assert peringatan[0].persen == Decimal("80")


def test_pemakaian_lewat_batas_berstatus_terlampaui():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.MAKANAN, "1800000")  # 120%
    peringatan = buat_layanan(repo, MAKANAN=Decimal("1500000")).peringatan_bulan_ini(hari_ini=HARI)
    assert peringatan[0].status == "terlampaui"
    assert peringatan[0].persen == Decimal("120")
    assert peringatan[0].terpakai == Decimal("1800000")


def test_pemasukan_tidak_dihitung_sebagai_pemakaian():
    repo = RepositoriMemori()
    repo.simpan(
        Transaksi(id="gaji", tipe=TipeTransaksi.PEMASUKAN, kategori=Kategori.GAJI,
                  jumlah=Decimal("2000000"), tanggal=HARI)
    )
    simpan_pengeluaran(repo, Kategori.MAKANAN, "900000")  # 90%
    peringatan = buat_layanan(repo, MAKANAN=Decimal("1000000")).peringatan_bulan_ini(hari_ini=HARI)
    assert peringatan[0].terpakai == Decimal("900000")


def test_kategori_tanpa_batas_diabaikan():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.HIBURAN, "999999")
    assert buat_layanan(repo, MAKANAN=Decimal("1500000")).peringatan_bulan_ini(hari_ini=HARI) == []


def test_transaksi_di_luar_bulan_tidak_dihitung():
    repo = RepositoriMemori()
    repo.simpan(
        Transaksi(id="nov", tipe=TipeTransaksi.PENGELUARAN, kategori=Kategori.MAKANAN,
                  jumlah=Decimal("1500000"), tanggal=date(2026, 11, 30))
    )
    assert buat_layanan(repo, MAKANAN=Decimal("1500000")).peringatan_bulan_ini(hari_ini=HARI) == []


def test_banyak_peringatan_diurutkan_dari_yang_paling_kritis():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.MAKANAN, "1500000")  # 100%
    simpan_pengeluaran(repo, Kategori.HIBURAN, "480000")   # 120%
    simpan_pengeluaran(repo, Kategori.TRANSPORTASI, "540000")  # 90%
    peringatan = buat_layanan(
        repo,
        MAKANAN=Decimal("1500000"),
        HIBURAN=Decimal("400000"),
        TRANSPORTASI=Decimal("600000"),
    ).peringatan_bulan_ini(hari_ini=HARI)
    assert [p.kategori for p in peringatan] == [Kategori.HIBURAN, Kategori.MAKANAN, Kategori.TRANSPORTASI]


def test_batas_nol_atau_negatif_dilewati():
    repo = RepositoriMemori()
    simpan_pengeluaran(repo, Kategori.MAKANAN, "50000")
    assert buat_layanan(repo, MAKANAN=Decimal("0")).peringatan_bulan_ini(hari_ini=HARI) == []
