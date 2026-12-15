"""Validasi input transaksi sebelum masuk ke domain.

Kelas validator hanya punya satu alasan berubah: aturan validasinya
(Single Responsibility). Layanan lain bergantung pada abstrak
`ValidatorTransaksi`, bukan implementasinya (Dependency Inversion).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from dompetku.domain.entities import (
    KATEGORI_PEMASUKAN,
    KATEGORI_PENGELUARAN,
    Kategori,
    TipeTransaksi,
)
from dompetku.domain.exceptions import KesalahanValidasi


@dataclass(frozen=True)
class InputTervalidasi:
    """Hasil validasi: input mentah yang sudah dinormalisasi menjadi tipe domain."""

    tipe: TipeTransaksi
    kategori: Kategori
    jumlah: Decimal
    tanggal: date


class ValidatorTransaksi(ABC):
    """Kontrak validasi input mentah transaksi."""

    @abstractmethod
    def validasi(
        self,
        tipe: TipeTransaksi | str,
        jumlah: Decimal | int | str,
        kategori: Kategori | str,
        tanggal: date | str,
    ) -> InputTervalidasi:
        """Periksa seluruh aturan dan kembalikan input yang sudah dinormalisasi.

        Melempar `KesalahanValidasi` bila ada aturan yang dilanggar.
        """


class ValidasiStandar(ValidatorTransaksi):
    """Implementasi aturan validasi bawaan Dompetku (FR-03)."""

    JUMLAH_MAKSIMUM = Decimal("999999999999")

    def validasi(self, tipe, jumlah, kategori, tanggal) -> InputTervalidasi:
        """Jalankan seluruh aturan: tipe, jumlah, tanggal, lalu kategori."""
        tipe_ = self._normalkan_tipe(tipe)
        tanggal_ = self._normalkan_tanggal(tanggal)
        jumlah_ = self._normalkan_jumlah(jumlah)
        kategori_ = self._normalkan_kategori(kategori, tipe_)
        return InputTervalidasi(tipe=tipe_, kategori=kategori_, jumlah=jumlah_, tanggal=tanggal_)

    def _normalkan_tipe(self, tipe) -> TipeTransaksi:
        """Terima enum atau teks ('pemasukan'/'pengeluaran') dan kembalikan enum."""
        if isinstance(tipe, TipeTransaksi):
            return tipe
        if isinstance(tipe, str):
            try:
                return TipeTransaksi(tipe.strip().lower())
            except ValueError:
                raise KesalahanValidasi(
                    f"Tipe '{tipe}' tidak dikenal; gunakan 'pemasukan' atau 'pengeluaran'."
                ) from None
        raise KesalahanValidasi(f"Tipe transaksi tidak sah: {tipe!r}.")

    def _normalkan_jumlah(self, jumlah) -> Decimal:
        """Pastikan jumlah angka sah, finit, positif, dan di bawah batas maksimum."""
        try:
            nilai = Decimal(str(jumlah).strip())
        except (InvalidOperation, ValueError):
            raise KesalahanValidasi(f"Jumlah '{jumlah}' bukan angka yang sah.") from None
        if not nilai.is_finite():
            raise KesalahanValidasi("Jumlah tidak boleh NaN atau tak hingga.")
        if nilai <= 0:
            raise KesalahanValidasi("Jumlah harus lebih besar dari 0.")
        if nilai > self.JUMLAH_MAKSIMUM:
            raise KesalahanValidasi(f"Jumlah melebihi batas maksimum {self.JUMLAH_MAKSIMUM}.")
        return nilai

    def _normalkan_tanggal(self, tanggal) -> date:
        """Terima `date` atau teks ISO, dan tolak tanggal di masa depan."""
        if isinstance(tanggal, str):
            try:
                tanggal = date.fromisoformat(tanggal.strip())
            except ValueError:
                raise KesalahanValidasi(
                    f"Tanggal '{tanggal}' tidak sah; gunakan format TTTT-BB-HH, misal 2026-12-20."
                ) from None
        if not isinstance(tanggal, date):
            raise KesalahanValidasi(f"Tanggal tidak sah: {tanggal!r}.")
        if tanggal > date.today():
            raise KesalahanValidasi("Tanggal transaksi tidak boleh di masa depan.")
        return tanggal

    def _normalkan_kategori(self, kategori, tipe: TipeTransaksi) -> Kategori:
        """Pastikan kategori dikenal dan sesuai dengan tipe transaksinya."""
        if isinstance(kategori, Kategori):
            dipilih = kategori
        else:
            try:
                dipilih = Kategori(str(kategori).strip().lower())
            except ValueError:
                pilihan = ", ".join(k.value for k in Kategori)
                raise KesalahanValidasi(f"Kategori '{kategori}' tidak dikenal. Pilihan: {pilihan}.") from None
        sah = KATEGORI_PEMASUKAN if tipe is TipeTransaksi.PEMASUKAN else KATEGORI_PENGELUARAN
        if dipilih not in sah:
            raise KesalahanValidasi(f"Kategori '{dipilih.value}' tidak sesuai untuk transaksi {tipe.value}.")
        return dipilih
