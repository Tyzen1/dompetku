"""Formatter CSV untuk pengolahan lanjutan di spreadsheet (FR-06).

Angka ditulis tanpa pemisah ribuan agar mudah diurai ulang oleh program lain.
"""
from __future__ import annotations

import csv
from io import StringIO

from dompetku.services.laporan import FormatterLaporan, RincianKategori, Ringkasan


class FormatterCSV(FormatterLaporan):
    """Susun ringkasan sebagai berkas CSV dengan baris total di bagian akhir."""

    def format(self, ringkasan: Ringkasan) -> str:
        penampung = StringIO()
        penulis = csv.writer(penampung, lineterminator="\n")
        penulis.writerow(["jenis", "kategori", "jumlah"])
        self._tulis_rincian(penulis, "pemasukan", ringkasan.rincian_pemasukan)
        self._tulis_rincian(penulis, "pengeluaran", ringkasan.rincian_pengeluaran)
        penulis.writerow(["total_pemasukan", "", str(ringkasan.total_pemasukan)])
        penulis.writerow(["total_pengeluaran", "", str(ringkasan.total_pengeluaran)])
        penulis.writerow(["saldo", "", str(ringkasan.saldo)])
        return penampung.getvalue()

    @staticmethod
    def _tulis_rincian(penulis, jenis: str, rincian: tuple[RincianKategori, ...]) -> None:
        for item in rincian:
            penulis.writerow([jenis, item.kategori.label, str(item.total)])
