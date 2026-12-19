"""Use case inti: mencatat transaksi dengan validasi, penyimpanan, dan peringatan.

`LayananDompet` hanya mengorkestrasikan kolaborator; aturan validasi ada di
validator, penyimpanan ada di repositori, perhitungan anggaran ada di
`LayananAnggaran` (Single Responsibility). Semua kolaborator diterima sebagai
abstraksi dan disuntikkan dari luar (Dependency Inversion), sehingga layanan
ini tetap berlaku untuk repositori, validator, dan channel notifikasi mana pun.
"""
from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from uuid import uuid4

from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.ports.notifikasi import ChannelNotifikasi
from dompetku.ports.repository import RepositoriTransaksi
from dompetku.services.anggaran import LayananAnggaran, PeringatanAnggaran
from dompetku.services.validator import ValidatorTransaksi
from dompetku.uang import format_rupiah


class LayananDompet:
    """Orkestrasi pencatatan transaksi beserta pemicuan peringatan anggaran."""

    def __init__(
        self,
        repositori: RepositoriTransaksi,
        validator: ValidatorTransaksi,
        anggaran: LayananAnggaran | None = None,
        channel: Sequence[ChannelNotifikasi] = (),
    ) -> None:
        self._repositori = repositori
        self._validator = validator
        self._anggaran = anggaran
        self._channel = list(channel)

    def catat(
        self,
        tipe: TipeTransaksi | str,
        jumlah: Decimal | int | str,
        kategori: Kategori | str,
        tanggal: date | str,
        catatan: str = "",
    ) -> tuple[Transaksi, list[PeringatanAnggaran]]:
        """Validasi dan simpan transaksi baru, lalu kirim peringatan bila terpicu.

        Mengembalikan pasangan (transaksi tersimpan, daftar peringatan yang
        terpicu oleh transaksi tersebut). Transaksi tidak valid ditolak
        sebelum menyentuh repositori (tidak ada data parsial).
        """
        hasil = self._validator.validasi(tipe, jumlah, kategori, tanggal)
        transaksi = Transaksi(
            id=uuid4().hex,
            tipe=hasil.tipe,
            kategori=hasil.kategori,
            jumlah=hasil.jumlah,
            tanggal=hasil.tanggal,
            catatan=catatan.strip(),
        )
        self._repositori.simpan(transaksi)

        peringatan: list[PeringatanAnggaran] = []
        if self._anggaran is not None and transaksi.tipe is TipeTransaksi.PENGELUARAN:
            # Hanya kategori yang baru dicatat yang dievaluasi agar tidak ada
            # peringatan lama yang dikirim ulang pada transaksi berikutnya.
            peringatan = [
                satu
                for satu in self._anggaran.peringatan_bulan_ini(hari_ini=transaksi.tanggal)
                if satu.kategori is transaksi.kategori
            ]
            for satu in peringatan:
                self._siarkan(satu)
        return transaksi, peringatan

    def _siarkan(self, peringatan: PeringatanAnggaran) -> None:
        """Kirim satu peringatan ke seluruh channel yang terpasang."""
        pesan = self._pesan_peringatan(peringatan)
        for channel in self._channel:
            channel.kirim("Peringatan Anggaran", pesan)

    @staticmethod
    def _pesan_peringatan(peringatan: PeringatanAnggaran) -> str:
        """Susun teks peringatan yang ramah pengguna dalam rupiah."""
        rincian = (
            f"Anggaran {peringatan.kategori.label} "
            f"{'terlampaui' if peringatan.status == 'terlampaui' else 'hampir habis'}: "
            f"terpakai {format_rupiah(peringatan.terpakai)} "
            f"dari batas {format_rupiah(peringatan.batas)} ({peringatan.persen:.0f}%)."
        )
        return rincian
