"""Layanan laporan: meringkas transaksi per periode dan merender lewat formatter.

`LayananLaporan` hanya menerima `PembacaTransaksi` (bukan repositori penuh)
sehingga tidak punya kemampuan mengubah data (Interface Segregation). Format
keluaran dipisah ke kelas `FormatterLaporan` — menambah format baru berarti
menambah kelas baru tanpa mengubah kode yang sudah ada (Open/Closed).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dompetku.domain.entities import Kategori, TipeTransaksi
from dompetku.ports.repository import PembacaTransaksi


@dataclass(frozen=True)
class RincianKategori:
    """Total satu kategori pada periode laporan."""

    kategori: Kategori
    total: Decimal


@dataclass(frozen=True)
class Ringkasan:
    """Hasil agregasi transaksi satu periode (inklusif di kedua ujung)."""

    awal: date
    akhir: date
    total_pemasukan: Decimal
    total_pengeluaran: Decimal
    saldo: Decimal
    rincian_pemasukan: tuple[RincianKategori, ...]
    rincian_pengeluaran: tuple[RincianKategori, ...]


class FormatterLaporan(ABC):
    """Kontrak formatter; implementasinya menentukan bentuk keluaran teks."""

    @abstractmethod
    def format(self, ringkasan: Ringkasan) -> str:
        """Ubah ringkasan menjadi teks siap tampil atau siap ekspor."""


class LayananLaporan:
    """Menghitung ringkasan periode dan mendelegasikan rendering ke formatter."""

    def __init__(self, pembaca: PembacaTransaksi) -> None:
        self._pembaca = pembaca

    def ringkasan(self, awal: date, akhir: date) -> Ringkasan:
        """Agregasi transaksi pada rentang [awal, akhir] inklusif (FR-05)."""
        if awal > akhir:
            raise ValueError("Tanggal awal tidak boleh setelah tanggal akhir.")
        pemasukan: dict[Kategori, Decimal] = {}
        pengeluaran: dict[Kategori, Decimal] = {}
        for t in self._pembaca.dalam_periode(awal, akhir):
            wadah = pemasukan if t.tipe is TipeTransaksi.PEMASUKAN else pengeluaran
            wadah[t.kategori] = wadah.get(t.kategori, Decimal("0")) + t.jumlah
        total_masuk = sum(pemasukan.values(), Decimal("0"))
        total_keluar = sum(pengeluaran.values(), Decimal("0"))
        return Ringkasan(
            awal=awal,
            akhir=akhir,
            total_pemasukan=total_masuk,
            total_pengeluaran=total_keluar,
            saldo=total_masuk - total_keluar,
            rincian_pemasukan=self._urutkan(pemasukan),
            rincian_pengeluaran=self._urutkan(pengeluaran),
        )

    def render(self, ringkasan: Ringkasan, formatter: FormatterLaporan) -> str:
        """Render ringkasan memakai formatter yang diberikan."""
        return formatter.format(ringkasan)

    @staticmethod
    def _urutkan(data: dict[Kategori, Decimal]) -> tuple[RincianKategori, ...]:
        """Susun rincian dari kategori dengan total terbesar."""
        return tuple(
            RincianKategori(kategori=kategori, total=total)
            for kategori, total in sorted(data.items(), key=lambda pasangan: pasangan[1], reverse=True)
        )
