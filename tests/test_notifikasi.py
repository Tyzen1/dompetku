"""Pengujian channel notifikasi (FR-08)."""
from dompetku.adapters.notifikasi import ChannelBerkas, ChannelKonsol
from dompetku.ports.notifikasi import ChannelNotifikasi


def test_channel_konsol_mencetak_ke_stdout(capsys):
    channel = ChannelKonsol()
    channel.kirim("Peringatan Anggaran", "Anggaran Makanan hampir habis.")
    hasil = capsys.readouterr().out
    assert hasil == "[Peringatan Anggaran] Anggaran Makanan hampir habis.\n"


def test_channel_berkas_menulis_baris_per_pesanan(tmp_path):
    jalur = tmp_path / "outbox" / "email.log"
    channel = ChannelBerkas(jalur)
    assert isinstance(channel, ChannelNotifikasi)

    channel.kirim("Peringatan Anggaran", "pesan pertama")
    channel.kirim("Info", "pesan kedua")

    baris = jalur.read_text(encoding="utf-8").splitlines()
    assert len(baris) == 2
    assert "[Peringatan Anggaran] pesan pertama" in baris[0]
    assert "[Info] pesan kedua" in baris[1]


def test_channel_berkas_membuat_folder_otomatis(tmp_path):
    jalur = tmp_path / "a" / "b" / "c.log"
    ChannelBerkas(jalur).kirim("Judul", "isi")
    assert jalur.exists()
