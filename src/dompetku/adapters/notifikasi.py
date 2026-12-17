"""Adapter channel notifikasi: konsol dan stub penulis berkas (email/SMS)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from dompetku.ports.notifikasi import ChannelNotifikasi


class ChannelKonsol(ChannelNotifikasi):
    """Cetak pesan ke stdout; berguna untuk demo dan pemakaian langsung."""

    def kirim(self, judul: str, pesan: str) -> None:
        print(f"[{judul}] {pesan}")


class ChannelBerkas(ChannelNotifikasi):
    """Stub email/SMS: setiap pesan ditambahkan sebagai satu baris ke berkas log.

    Pada aplikasi nyata, kelas ini diganti adapter SMTP atau gateway SMS
    tanpa mengubah kode layanan (Open/Closed).
    """

    def __init__(self, jalur: str | Path) -> None:
        self._jalur = Path(jalur)
        self._jalur.parent.mkdir(parents=True, exist_ok=True)

    def kirim(self, judul: str, pesan: str) -> None:
        baris = f"{datetime.now().isoformat(timespec='seconds')} [{judul}] {pesan}\n"
        with self._jalur.open("a", encoding="utf-8") as berkas:
            berkas.write(baris)
