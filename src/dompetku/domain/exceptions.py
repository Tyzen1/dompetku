"""Kesalahan khusus aplikasi Dompetku.

Hierarki exception membuat pemanggil dapat menangkap kesalahan aplikasi
secara selektif tanpa menangkap bug pemrograman (TypeError dan kawan-kawan).
"""
from __future__ import annotations


class KesalahanDompetku(Exception):
    """Induk seluruh kesalahan yang terkendali di aplikasi Dompetku."""


class KesalahanValidasi(KesalahanDompetku):
    """Dilempar saat input transaksi melanggar aturan validasi."""


class KesalahanPenyimpanan(KesalahanDompetku):
    """Dilempar saat repositori gagal membaca atau menulis berkas data."""
