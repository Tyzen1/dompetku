"""Layanan anggaran: memantau pemakaian anggaran bulanan per kategori.

Kelas ini punya satu tugas — menghitung dan menyusun peringatan — tanpa
menyimpan data maupun mengirim pesan (Single Responsibility).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Mapping

from dompetku.domain.entities import Kategori, TipeTransaksi
from dompetku.ports.repository import PembacaTransaksi


@dataclass(frozen=True)
class PeringatanAnggaran:
    """Satu peringatan: kategori, batas, pemakaian, persentase, dan statusnya.

    `status` bernilai "hampir" (>= 80 persen) atau "terlampaui" (>= 100 persen).
    """

    kategori: Kategori
    batas: Decimal
    terpakai: Decimal
    persen: Decimal
    status: str


class LayananAnggaran:
    """Menghitung pemakaian anggaran bulan berjalan dan menyusun peringatan."""

    AMBANG_PERINGATAN = Decimal("80")   # mulai memperingatkan saat pemakaian >= 80%
    AMBANG_TERLAMPAUI = Decimal("100")  # status terlampaui saat pemakaian >= 100%

    def __init__(self, pembaca: PembacaTransaksi, batas_bulanan: Mapping[Kategori, Decimal]) -> None:
        self._pembaca = pembaca
        self._batas = dict(batas_bulanan)

    def peringatan_bulan_ini(self, hari_ini: date | None = None) -> list[PeringatanAnggaran]:
        """Kembalikan peringatan anggaran bulan berjalan berdasarkan transaksi tersimpan.

        `hari_ini` boleh diberikan agar perhitungan dapat ditentukan (deterministik)
        saat pengujian; secara bawaan memakai tanggal sistem.
        """
        hari = hari_ini or date.today()
        transaksi = self._pembaca.dalam_periode(hari.replace(day=1), hari)

        terpakai: dict[Kategori, Decimal] = {}
        for t in transaksi:
            if t.tipe is not TipeTransaksi.PENGELUARAN:
                continue
            terpakai[t.kategori] = terpakai.get(t.kategori, Decimal("0")) + t.jumlah

        hasil: list[PeringatanAnggaran] = []
        for kategori, batas in self._batas.items():
            if batas <= 0:
                continue
            pakai = terpakai.get(kategori, Decimal("0"))
            if pakai <= 0:
                continue
            persen = pakai / batas * 100
            if persen >= self.AMBANG_TERLAMPAUI:
                status = "terlampaui"
            elif persen >= self.AMBANG_PERINGATAN:
                status = "hampir"
            else:
                continue
            hasil.append(PeringatanAnggaran(kategori, batas, pakai, persen, status))
        return sorted(hasil, key=lambda p: p.persen, reverse=True)
