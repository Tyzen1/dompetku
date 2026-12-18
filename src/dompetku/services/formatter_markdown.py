"""Formatter Markdown untuk dokumentasi atau catatan pengguna (FR-06)."""
from __future__ import annotations

from dompetku.services.laporan import FormatterLaporan, RincianKategori, Ringkasan
from dompetku.uang import format_rupiah


class FormatterMarkdown(FormatterLaporan):
    """Susun ringkasan sebagai dokumen Markdown dengan tabel."""

    def format(self, ringkasan: Ringkasan) -> str:
        baris = [
            "# Laporan Dompetku",
            "",
            f"Periode: {ringkasan.awal.isoformat()} s.d. {ringkasan.akhir.isoformat()}",
            "",
            "| Metrik | Nilai |",
            "| --- | ---: |",
            f"| Total Pemasukan | {format_rupiah(ringkasan.total_pemasukan)} |",
            f"| Total Pengeluaran | {format_rupiah(ringkasan.total_pengeluaran)} |",
            f"| Saldo | {format_rupiah(ringkasan.saldo)} |",
            "",
            "## Pemasukan per Kategori",
            "",
            *self._tabel(ringkasan.rincian_pemasukan),
            "",
            "## Pengeluaran per Kategori",
            "",
            *self._tabel(ringkasan.rincian_pengeluaran),
        ]
        return "\n".join(baris)

    @staticmethod
    def _tabel(rincian: tuple[RincianKategori, ...]) -> list[str]:
        """Bangun baris tabel Markdown, atau kalimat bila tidak ada data."""
        if not rincian:
            return ["_Tidak ada transaksi._"]
        hasil = ["| Kategori | Total |", "| --- | ---: |"]
        hasil.extend(f"| {item.kategori.label} | {format_rupiah(item.total)} |" for item in rincian)
        return hasil
