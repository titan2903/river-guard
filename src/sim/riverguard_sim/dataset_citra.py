"""Daftar sampel citra latih/uji modul CV: ditulis ulang di Task 9 (spesifikasi pivot §5.9; label TSS, Fe(OH)₃, muka
air). Versi lama bergantung pada model warna yang sudah dihapus, jadi modul ini sementara kosong."""


def __getattr__(nama):
    if nama.startswith("__"):
        raise AttributeError(nama)
    raise NotImplementedError("ditulis ulang di Task 9")
