"""Port pengiriman notifikasi: kontrak bagi channel apa pun yang mengirim pesan."""
from __future__ import annotations

from abc import ABC, abstractmethod


class ChannelNotifikasi(ABC):
    """Antarmuka minimal agar layanan tak terikat ke teknologi notifikasi tertentu.

    Menambah kanal baru (email sungguhan, SMS, webhook) berarti menambah
    kelas yang mengimplementasikan antarmuka ini — kode layanan tidak berubah.
    """

    @abstractmethod
    def kirim(self, judul: str, pesan: str) -> None:
        """Kirim satu pesan dengan judul; implementasi bebas memilih medium."""
