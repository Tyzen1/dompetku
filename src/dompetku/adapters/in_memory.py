"""Repositori dalam memori: cocok untuk demo dan pengujian tanpa berkas."""
from __future__ import annotations

from datetime import date

from dompetku.domain.entities import Transaksi
from dompetku.ports.repository import RepositoriTransaksi


class RepositoriMemori(RepositoriTransaksi):
    """Menyimpan transaksi di list proses; data hilang saat program berhenti."""

    def __init__(self) -> None:
        self._data: list[Transaksi] = []

    def simpan(self, transaksi: Transaksi) -> None:
        self._data.append(transaksi)

    def semua(self) -> list[Transaksi]:
        return list(self._data)

    def dalam_periode(self, awal: date, akhir: date) -> list[Transaksi]:
        return [t for t in self._data if awal <= t.tanggal <= akhir]
