"""Util pemformatan angka ke teks rupiah gaya Indonesia."""
from __future__ import annotations

from decimal import Decimal


def format_rupiah(nilai: Decimal | int | str) -> str:
    """Kembalikan teks seperti 'Rp1.250.000' atau 'Rp10,50'.

    Angka negatif diawali tanda minus: '-Rp50.000'. Pemisah ribuan memakai
    titik dan pemisah desimal memakai koma sesuai kebiasaan Indonesia.
    """
    nilai = Decimal(str(nilai))
    if nilai < 0:
        return "-" + format_rupiah(-nilai)
    if nilai != nilai.to_integral_value():
        nilai = nilai.quantize(Decimal("0.01"))
    teks = f"{nilai:,}"
    if "." in teks:
        teks = teks.replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    else:
        teks = teks.replace(",", ".")
    return f"Rp{teks}"
