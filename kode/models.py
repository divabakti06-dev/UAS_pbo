"""
models.py
---------
Definisi entitas OOP untuk Sistem Transaksi Nota - Laundry DF 2.
Menerapkan 4 pilar OOP secara utuh:
1. Abstraction   : Abstract Base Class ItemLayanan(ABC) dengan @abstractmethod
2. Encapsulation : Atribut private (__) dengan validasi pada @property getter/setter
3. Inheritance   : LayananKiloan dan LayananSatuan mewarisi ItemLayanan (super())
4. Polymorphism  : Method overriding hitung_subtotal() & get_kategori() berbeda perilaku
Dilengkapi Dunder Method __str__ dan __repr__.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal, InvalidOperation

from exceptions import LaundryValidationError


class ItemLayanan(ABC):
    """Abstract Base Class untuk setiap item transaksi nota laundry."""

    def __init__(
        self,
        no_nota: int,
        tgl_selesai: str,
        id_pelanggan: str,
        nama_pelanggan: str,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan: float,
        satuan: str,
        jumlah: float,
    ) -> None:
        # Inisialisasi melalui property setter agar seluruh validasi langsung aktif
        self.no_nota = no_nota
        self.tgl_selesai = tgl_selesai
        self.id_pelanggan = id_pelanggan
        self.nama_pelanggan = nama_pelanggan
        self.id_layanan = id_layanan
        self.nama_layanan = nama_layanan
        self.harga_satuan = harga_satuan
        self.satuan = satuan
        self.jumlah = jumlah

    # ------------------------------------------------------------------
    # ENCAPSULATION: Getter & Setter dengan validasi ketat
    # ------------------------------------------------------------------
    @property
    def no_nota(self) -> int:
        return self.__no_nota

    @no_nota.setter
    def no_nota(self, value) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError("Nomor Nota wajib diisi.", field="No. Nota")
        try:
            nomor = int(str(value).strip())
        except (ValueError, TypeError) as exc:
            raise LaundryValidationError(
                "Nomor Nota harus berupa bilangan bulat positif.",
                field="No. Nota",
            ) from exc
        if nomor <= 0:
            raise LaundryValidationError(
                "Nomor Nota harus lebih besar dari 0.",
                field="No. Nota",
            )
        self.__no_nota = nomor

    @property
    def tgl_selesai(self) -> str:
        return self.__tgl_selesai

    @tgl_selesai.setter
    def tgl_selesai(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Tanggal Selesai wajib diisi (format: YYYY-MM-DD).",
                field="Tanggal Selesai",
            )
        teks_tgl = str(value).strip()
        try:
            datetime.strptime(teks_tgl, "%Y-%m-%d")
        except ValueError as exc:
            raise LaundryValidationError(
                "Format Tanggal Selesai tidak valid. Gunakan format YYYY-MM-DD (contoh: 2026-12-27).",
                field="Tanggal Selesai",
            ) from exc
        self.__tgl_selesai = teks_tgl

    @property
    def id_pelanggan(self) -> str:
        return self.__id_pelanggan

    @id_pelanggan.setter
    def id_pelanggan(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Pelanggan wajib dipilih.",
                field="Pelanggan",
            )
        cleaned = str(value).strip()
        if len(cleaned) > 5:
            raise LaundryValidationError(
                "ID Pelanggan maksimal 5 karakter.",
                field="ID Pelanggan",
            )
        self.__id_pelanggan = cleaned

    @property
    def nama_pelanggan(self) -> str:
        return self.__nama_pelanggan

    @nama_pelanggan.setter
    def nama_pelanggan(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Nama Pelanggan tidak boleh kosong.",
                field="Nama Pelanggan",
            )
        cleaned = str(value).strip()
        if len(cleaned) > 50:
            raise LaundryValidationError(
                "Nama Pelanggan maksimal 50 karakter.",
                field="Nama Pelanggan",
            )
        self.__nama_pelanggan = cleaned

    @property
    def id_layanan(self) -> str:
        return self.__id_layanan

    @id_layanan.setter
    def id_layanan(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Layanan wajib dipilih.",
                field="Layanan",
            )
        cleaned = str(value).strip()
        if len(cleaned) > 5:
            raise LaundryValidationError(
                "ID Layanan maksimal 5 karakter.",
                field="ID Layanan",
            )
        self.__id_layanan = cleaned

    @property
    def nama_layanan(self) -> str:
        return self.__nama_layanan

    @nama_layanan.setter
    def nama_layanan(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Nama Layanan tidak boleh kosong.",
                field="Nama Layanan",
            )
        cleaned = str(value).strip()
        if len(cleaned) > 30:
            raise LaundryValidationError(
                "Nama Layanan maksimal 30 karakter.",
                field="Nama Layanan",
            )
        self.__nama_layanan = cleaned

    @property
    def harga_satuan(self) -> float:
        return self.__harga_satuan

    @harga_satuan.setter
    def harga_satuan(self, value) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Harga Satuan wajib diisi.",
                field="Harga Satuan",
            )
        try:
            harga = float(Decimal(str(value).strip()))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise LaundryValidationError(
                "Harga Satuan harus berupa angka.",
                field="Harga Satuan",
            ) from exc
        if harga < 0:
            raise LaundryValidationError(
                "Harga Satuan tidak boleh bernilai negatif.",
                field="Harga Satuan",
            )
        self.__harga_satuan = harga

    @property
    def satuan(self) -> str:
        return self.__satuan

    @satuan.setter
    def satuan(self, value: str) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Satuan layanan tidak boleh kosong.",
                field="Satuan",
            )
        cleaned = str(value).strip()
        if len(cleaned) > 15:
            raise LaundryValidationError(
                "Satuan maksimal 15 karakter.",
                field="Satuan",
            )
        self.__satuan = cleaned

    @property
    def jumlah(self) -> float:
        return self.__jumlah

    @jumlah.setter
    def jumlah(self, value) -> None:
        if value is None or str(value).strip() == "":
            raise LaundryValidationError(
                "Jumlah wajib diisi.",
                field="Jumlah",
            )
        teks = str(value).strip().replace(",", ".")
        try:
            qty = float(Decimal(teks))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise LaundryValidationError(
                "Jumlah harus berupa angka valid (contoh: 4 atau 5.5).",
                field="Jumlah",
            ) from exc
        if qty <= 0:
            raise LaundryValidationError(
                "Jumlah harus lebih besar dari 0 (tidak boleh nol atau negatif).",
                field="Jumlah",
            )
        if qty > 9999.9:
            raise LaundryValidationError(
                "Jumlah maksimal adalah 9999.9 sesuai batas kolom database.",
                field="Jumlah",
            )
        self.__jumlah = round(qty, 1)

    # ------------------------------------------------------------------
    # ABSTRACTION: Abstract method wajib di-override oleh setiap Subclass
    # ------------------------------------------------------------------
    @abstractmethod
    def hitung_subtotal(self) -> int:
        """Menghitung total harga transaksi sesuai aturan bisnis masing-masing kategori."""

    @abstractmethod
    def get_kategori(self) -> str:
        """Mengembalikan label kategori layanan (Kiloan / Satuan)."""

    def get_keterangan_biaya(self) -> str:
        """Mengembalikan penjelasan diskon atau biaya tambahan (dapat di-override)."""
        return "Tarif Normal"

    def hitung_harga_dasar(self) -> float:
        """Menghitung harga dasar sebelum diskon atau biaya tambahan."""
        return self.__harga_satuan * self.__jumlah

    # ------------------------------------------------------------------
    # DUNDER METHOD: Representasi string objek transaksi
    # ------------------------------------------------------------------
    def __str__(self) -> str:
        return (
            f"Nota #{self.__no_nota} | {self.__tgl_selesai} | "
            f"{self.__nama_pelanggan} ({self.__id_pelanggan}) | "
            f"{self.__nama_layanan} [{self.get_kategori()}] "
            f"{self.__jumlah:g} {self.__satuan} -> "
            f"Rp{self.hitung_subtotal():,.0f}".replace(",", ".")
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"no_nota={self.__no_nota!r}, "
            f"tgl_selesai={self.__tgl_selesai!r}, "
            f"id_pelanggan={self.__id_pelanggan!r}, "
            f"id_layanan={self.__id_layanan!r}, "
            f"jumlah={self.__jumlah!r}, "
            f"subtotal={self.hitung_subtotal()!r})"
        )


class LayananKiloan(ItemLayanan):
    """Subclass untuk layanan berbasis berat (satuan == 'kg').

    Aturan Polimorfisme:
    - Jika jumlah >= 10 kg : otomatis mendapat diskon grosir 10%
    - Jika jumlah < 10 kg  : tarif normal (harga_satuan * jumlah)
    """

    BATAS_DISKON_KG = 10.0
    PERSEN_DISKON = 0.10

    def __init__(
        self,
        no_nota: int,
        tgl_selesai: str,
        id_pelanggan: str,
        nama_pelanggan: str,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan: float,
        satuan: str,
        jumlah: float,
    ) -> None:
        super().__init__(
            no_nota=no_nota,
            tgl_selesai=tgl_selesai,
            id_pelanggan=id_pelanggan,
            nama_pelanggan=nama_pelanggan,
            id_layanan=id_layanan,
            nama_layanan=nama_layanan,
            harga_satuan=harga_satuan,
            satuan=satuan,
            jumlah=jumlah,
        )

    def hitung_subtotal(self) -> int:
        harga_dasar = self.hitung_harga_dasar()
        if self.jumlah >= self.BATAS_DISKON_KG:
            return int(round(harga_dasar * (1 - self.PERSEN_DISKON)))
        return int(round(harga_dasar))

    def get_kategori(self) -> str:
        return "Kiloan"

    def get_keterangan_biaya(self) -> str:
        if self.jumlah >= self.BATAS_DISKON_KG:
            return "Diskon 10% (>=10 kg)"
        return "Tarif Normal"


class LayananSatuan(ItemLayanan):
    """Subclass untuk layanan non-kiloan (karpet, selimut, seprai, bedcover, sepasang, dll).

    Aturan Polimorfisme:
    - Tarif dasar (harga_satuan * jumlah)
    - Jika jumlah >= 3 item : ditambah biaya packing khusus Rp2.000
    """

    BATAS_PACKING_ITEM = 3.0
    BIAYA_PACKING = 2000

    def __init__(
        self,
        no_nota: int,
        tgl_selesai: str,
        id_pelanggan: str,
        nama_pelanggan: str,
        id_layanan: str,
        nama_layanan: str,
        harga_satuan: float,
        satuan: str,
        jumlah: float,
    ) -> None:
        super().__init__(
            no_nota=no_nota,
            tgl_selesai=tgl_selesai,
            id_pelanggan=id_pelanggan,
            nama_pelanggan=nama_pelanggan,
            id_layanan=id_layanan,
            nama_layanan=nama_layanan,
            harga_satuan=harga_satuan,
            satuan=satuan,
            jumlah=jumlah,
        )

    def hitung_subtotal(self) -> int:
        harga_dasar = self.hitung_harga_dasar()
        if self.jumlah >= self.BATAS_PACKING_ITEM:
            return int(round(harga_dasar + self.BIAYA_PACKING))
        return int(round(harga_dasar))

    def get_kategori(self) -> str:
        return "Satuan"

    def get_keterangan_biaya(self) -> str:
        if self.jumlah >= self.BATAS_PACKING_ITEM:
            return "+Packing Rp2.000 (>=3)"
        return "Tarif Normal"


def buat_objek_transaksi(
    no_nota: int,
    tgl_selesai: str,
    id_pelanggan: str,
    nama_pelanggan: str,
    id_layanan: str,
    nama_layanan: str,
    harga_satuan: float,
    satuan: str,
    jumlah: float,
) -> ItemLayanan:
    """Factory helper untuk membuat instance Subclass sesuai kolom satuan layanan."""
    if str(satuan).strip().lower() == "kg":
        return LayananKiloan(
            no_nota=no_nota,
            tgl_selesai=tgl_selesai,
            id_pelanggan=id_pelanggan,
            nama_pelanggan=nama_pelanggan,
            id_layanan=id_layanan,
            nama_layanan=nama_layanan,
            harga_satuan=harga_satuan,
            satuan=satuan,
            jumlah=jumlah,
        )
    return LayananSatuan(
        no_nota=no_nota,
        tgl_selesai=tgl_selesai,
        id_pelanggan=id_pelanggan,
        nama_pelanggan=nama_pelanggan,
        id_layanan=id_layanan,
        nama_layanan=nama_layanan,
        harga_satuan=harga_satuan,
        satuan=satuan,
        jumlah=jumlah,
    )