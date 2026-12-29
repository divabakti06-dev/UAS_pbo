"""
exceptions.py
-------------
Custom Exception Classes untuk aplikasi Laundry DF 2.
Digunakan untuk menangkap pelanggaran aturan bisnis (validasi input)
maupun kesalahan operasi database MySQL tanpa membuat aplikasi crash.
"""


class LaundryValidationError(Exception):
    """Exception khusus untuk pelanggaran aturan bisnis dan validasi input.

    Contoh pelanggaran:
    - Input wajib kosong
    - Format angka atau tanggal tidak valid
    - Jumlah <= 0 atau melebihi batas kolom DECIMAL(5,1)
    - Harga satuan bernilai negatif
    - Nomor nota duplikat atau tidak ditemukan
    """

    def __init__(self, message: str, field: str | None = None) -> None:
        self.message = message
        self.field = field
        super().__init__(message)

    def __str__(self) -> str:
        if self.field:
            return f"[Validasi - {self.field}] {self.message}"
        return self.message


class DatabaseOperationError(Exception):
    """Exception khusus untuk kesalahan koneksi atau query pada database MySQL."""

    def __init__(self, message: str, error_code: int | None = None) -> None:
        self.message = message
        self.error_code = error_code
        super().__init__(message)

    def __str__(self) -> str:
        if self.error_code is not None:
            return f"[Database Error {self.error_code}] {self.message}"
        return self.message