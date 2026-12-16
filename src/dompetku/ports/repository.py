"""Port akses data transaksi.

Antarmuka dipisah menjadi pembaca dan penulis (Interface Segregation) agar
layanan hanya bergantung pada kemampuan yang benar-benar dipakainya:
`LayananLaporan` cukup menerima `PembacaTransaksi` dan tidak punya jalan
untuk mengubah data, sedangkan `LayananDompet` memerlukan keduanya.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from dompetku.domain.entities import Transaksi


class PembacaTransaksi(ABC):
    """Kemampuan membaca transaksi tersimpan."""

    @abstractmethod
    def semua(self) -> list[Transaksi]:
        """Kembalikan seluruh transaksi tersimpan."""

    @abstractmethod
    def dalam_periode(self, awal: date, akhir: date) -> list[Transaksi]:
        """Kembalikan transaksi dengan tanggal pada rentang [awal, akhir] inklusif."""


class PenulisTransaksi(ABC):
    """Kemampuan menambah transaksi baru."""

    @abstractmethod
    def simpan(self, transaksi: Transaksi) -> None:
        """Simpan satu transaksi; implementasi bebas memilih media simpan."""


class RepositoriTransaksi(PembacaTransaksi, PenulisTransaksi, ABC):
    """Repositori penuh: gabungan kemampuan baca dan tulis."""
