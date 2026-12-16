"""Repositori JSON: persistensi lokal pada satu berkas (FR-04).

Penulisan memakai pola tulis-ke-berkas-sementara-lalu-ganti agar berkas data
tidak rusak bila program berhenti di tengah penulisan.
"""
from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from dompetku.domain.entities import Kategori, TipeTransaksi, Transaksi
from dompetku.domain.exceptions import KesalahanPenyimpanan
from dompetku.ports.repository import RepositoriTransaksi


class RepositoriJSON(RepositoriTransaksi):
    """Menyimpan transaksi sebagai daftar objek JSON di `jalur` yang diberikan."""

    def __init__(self, jalur: str | Path) -> None:
        self._jalur = Path(jalur)
        self._jalur.parent.mkdir(parents=True, exist_ok=True)
        self._data: list[Transaksi] = self._muat()

    def simpan(self, transaksi: Transaksi) -> None:
        self._data.append(transaksi)
        self._tulis()

    def semua(self) -> list[Transaksi]:
        return list(self._data)

    def dalam_periode(self, awal: date, akhir: date) -> list[Transaksi]:
        return [t for t in self._data if awal <= t.tanggal <= akhir]

    def _muat(self) -> list[Transaksi]:
        """Baca berkas; berkas yang belum ada berarti data kosong."""
        if not self._jalur.exists():
            return []
        try:
            payload = json.loads(self._jalur.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as galat:
            raise KesalahanPenyimpanan(f"Gagal membaca berkas {self._jalur}: {galat}") from galat
        return [self._dari_kamus(item) for item in payload]

    def _tulis(self) -> None:
        """Tulis ulang seluruh data secara atomik (tmp lalu replace)."""
        sementara = self._jalur.with_suffix(".tmp")
        try:
            sementara.write_text(
                json.dumps([self._ke_kamus(t) for t in self._data], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            sementara.replace(self._jalur)
        except OSError as galat:
            raise KesalahanPenyimpanan(f"Gagal menulis berkas {self._jalur}: {galat}") from galat

    @staticmethod
    def _ke_kamus(t: Transaksi) -> dict:
        return {
            "id": t.id,
            "tipe": t.tipe.value,
            "kategori": t.kategori.value,
            "jumlah": str(t.jumlah),
            "tanggal": t.tanggal.isoformat(),
            "catatan": t.catatan,
        }

    @staticmethod
    def _dari_kamus(item: dict) -> Transaksi:
        return Transaksi(
            id=item["id"],
            tipe=TipeTransaksi(item["tipe"]),
            kategori=Kategori(item["kategori"]),
            jumlah=Decimal(item["jumlah"]),
            tanggal=date.fromisoformat(item["tanggal"]),
            catatan=item.get("catatan", ""),
        )
