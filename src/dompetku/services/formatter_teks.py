"""Formatter teks polos untuk tampilan terminal (FR-06)."""
from __future__ import annotations

from dompetku.services.laporan import FormatterLaporan, RincianKategori, Ringkasan
from dompetku.uang import format_rupiah

_LEBAR_LABEL = 17  # lebar kolom label agar titik dua sejajar


class FormatterTeks(FormatterLaporan):
    """Susun ringkasan sebagai teks rata yang nyaman dibaca di terminal."""

    def format(self, ringkasan: Ringkasan) -> str:
        bagian = [
            "======================================",
            "           LAPORAN DOMPETKU",
            "======================================",
            f"{'Periode':<{_LEBAR_LABEL}}: {ringkasan.awal.isoformat()} s.d. {ringkasan.akhir.isoformat()}",
            f"{'Total Pemasukan':<{_LEBAR_LABEL}}: {format_rupiah(ringkasan.total_pemasukan)}",
            f"{'Total Pengeluaran':<{_LEBAR_LABEL}}: {format_rupiah(ringkasan.total_pengeluaran)}",
            f"{'Saldo':<{_LEBAR_LABEL}}: {format_rupiah(ringkasan.saldo)}",
            "",
            "Pemasukan per kategori:",
            self._susun_rincian(ringkasan.rincian_pemasukan),
            "",
            "Pengeluaran per kategori:",
            self._susun_rincian(ringkasan.rincian_pengeluaran),
        ]
        return "\n".join(bagian)

    @staticmethod
    def _susun_rincian(rincian: tuple[RincianKategori, ...]) -> str:
        """Tampilkan baris kategori, atau penanda bila tidak ada data."""
        if not rincian:
            return "  (tidak ada transaksi)"
        return "\n".join(
            f"  {item.kategori.label:<{_LEBAR_LABEL - 2}}: {format_rupiah(item.total)}" for item in rincian
        )
