"""Entitas domain: model inti transaksi keuangan Dompetku.

Modul ini sengaja bebas dari dependensi teknis (berkas, JSON, konsol) agar
aturan bisnis dapat diuji murni dan dipakai ulang oleh adapter apa pun.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class TipeTransaksi(Enum):
    """Jenis arus kas: uang masuk atau uang keluar."""

    PEMASUKAN = "pemasukan"
    PENGELUARAN = "pengeluaran"


class Kategori(Enum):
    """Kategori transaksi yang dikenal aplikasi."""

    MAKANAN = "makanan"
    TRANSPORTASI = "transportasi"
    TAGIHAN = "tagihan"
    HIBURAN = "hiburan"
    KESEHATAN = "kesehatan"
    GAJI = "gaji"
    LAINNYA = "lainnya"

    @property
    def label(self) -> str:
        """Nama kategori siap tampil, mis. 'Makanan'."""
        return self.value.capitalize()


KATEGORI_PEMASUKAN = frozenset({Kategori.GAJI, Kategori.LAINNYA})
KATEGORI_PENGELUARAN = frozenset(
    {Kategori.MAKANAN, Kategori.TRANSPORTASI, Kategori.TAGIHAN, Kategori.HIBURAN, Kategori.KESEHATAN, Kategori.LAINNYA}
)


@dataclass(frozen=True)
class Transaksi:
    """Satu catatan arus kas yang tak dapat diubah (immutable).

    `jumlah` selalu Decimal agar perhitungan uang presisi (NFR-01).
    """

    id: str
    tipe: TipeTransaksi
    kategori: Kategori
    jumlah: Decimal
    tanggal: date
    catatan: str = ""
