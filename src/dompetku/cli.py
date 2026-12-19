"""Composition root dan antarmuka baris perintah Dompetku.

Seluruh objek dirakit di sini: dependensi konkret dipilih dan disuntikkan
ke layanan yang hanya mengenal abstraksi (Dependency Inversion). Tidak ada
modul lain yang mengimpor adapter — penggantian implementasi cukup diubah
di berkas ini.
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from decimal import Decimal

from dompetku.adapters.in_memory import RepositoriMemori
from dompetku.adapters.notifikasi import ChannelKonsol
from dompetku.domain.entities import Kategori
from dompetku.services.anggaran import LayananAnggaran
from dompetku.services.dompet import LayananDompet
from dompetku.services.formatter_teks import FormatterTeks
from dompetku.services.laporan import LayananLaporan
from dompetku.services.validator import ValidasiStandar
from dompetku.uang import format_rupiah

BATAS_BULANAN_BAWAAN: Mapping[Kategori, Decimal] = {
    Kategori.MAKANAN: Decimal("1500000"),
    Kategori.TRANSPORTASI: Decimal("600000"),
    Kategori.TAGIHAN: Decimal("1000000"),
    Kategori.HIBURAN: Decimal("400000"),
}

NAMA_BULAN = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)


def bangun_layanan_dompet(
    repositori,
    channel: Sequence,
    batas_bulanan: Mapping[Kategori, Decimal] | None = None,
) -> LayananDompet:
    """Rakit LayananDompet beserta kolaboratornya dari bagian-bagian konkret."""
    layanan_anggaran = LayananAnggaran(repositori, batas_bulanan or BATAS_BULANAN_BAWAAN)
    return LayananDompet(
        repositori=repositori,
        validator=ValidasiStandar(),
        anggaran=layanan_anggaran,
        channel=channel,
    )


def jalankan_demo() -> None:
    """Demo alur lengkap: catat transaksi, peringatan anggaran, laporan akhir."""
    repositori = RepositoriMemori()
    dompet = bangun_layanan_dompet(repositori, channel=[ChannelKonsol()])
    laporan = LayananLaporan(repositori)
    hari = date.today()

    print("=" * 42)
    print("           DEMO DOMPETKU")
    print("=" * 42)
    print(f"Periode demo: bulan {NAMA_BULAN[hari.month - 1]} {hari.year}")
    print("Mencatat transaksi:\n")

    skenario = [
        ("pemasukan", "5200000", "gaji", hari - timedelta(days=3), "Gaji bulan ini"),
        ("pengeluaran", "450000", "makanan", hari - timedelta(days=2), "Belanja mingguan"),
        ("pengeluaran", "950000", "makanan", hari - timedelta(days=1), "Katering acara keluarga"),
        ("pengeluaran", "180000", "transportasi", hari - timedelta(days=1), "Bensin dan parkir"),
        ("pengeluaran", "420000", "hiburan", hari, "Tiket konser"),
    ]
    for tipe, jumlah, kategori, tanggal, catatan in skenario:
        transaksi, _ = dompet.catat(tipe, jumlah, kategori, tanggal, catatan)
        label = "Masuk " if transaksi.tipe.value == "pemasukan" else "Keluar"
        print(f"  {label}: {format_rupiah(transaksi.jumlah)} [{transaksi.kategori.label}] {transaksi.catatan}")

    print()
    ringkasan = laporan.ringkasan(hari.replace(day=1), hari)
    print(laporan.render(ringkasan, FormatterTeks()))
    print()
    print("Demo selesai. Data demo berada di memori dan tidak tersimpan ke berkas.")


def main(argv: list[str] | None = None) -> None:
    """Titik masuk CLI; tanpa argumen demo dijalankan."""
    parser = argparse.ArgumentParser(prog="dompetku", description="Aplikasi pengelola keuangan pribadi Dompetku.")
    parser.add_argument("perintah", nargs="?", default="demo", choices=["demo"], help="perintah yang dijalankan")
    args = parser.parse_args(argv)
    if args.perintah == "demo":
        jalankan_demo()


if __name__ == "__main__":
    main()
