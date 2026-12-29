
<div align="center">

# 🧺 LAUNDRY DF 2
### Sistem Kasir dan Pencatatan Transaksi Nota

Aplikasi desktop berbasis Python untuk membantu pengelolaan transaksi, pelanggan, layanan, dan laporan pada usaha Laundry DF 2.

<br>

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange?style=for-the-badge)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![OOP](https://img.shields.io/badge/Programming-OOP-success?style=for-the-badge)

</div>

---

## 📌 Tentang Proyek

**Laundry DF 2** merupakan aplikasi desktop yang dikembangkan menggunakan bahasa pemrograman Python dengan antarmuka grafis Tkinter dan database SQLite.

Aplikasi ini dirancang untuk membantu proses administrasi usaha laundry, mulai dari pencatatan transaksi nota, pengelolaan data pelanggan, pengelolaan katalog layanan, hingga penyajian laporan.

Proyek ini dikembangkan sebagai bagian dari pemenuhan tugas **Ujian Akhir Semester (UAS) mata kuliah Pemrograman Berorientasi Objek (PBO)**.

## 🎯 Tujuan Aplikasi

- Mempermudah proses pencatatan transaksi laundry.
- Mengelola data pelanggan dan katalog layanan.
- Membantu perhitungan biaya transaksi.
- Menyediakan informasi ringkasan pendapatan.
- Menerapkan konsep Object-Oriented Programming (OOP) dalam pengembangan aplikasi desktop.

## 🖥️ Preview Aplikasi

Berikut merupakan tampilan antarmuka aplikasi Laundry DF 2.

### 1. Login

Halaman login digunakan sebagai akses masuk kasir ke dalam aplikasi.

<p align="center">
  <img src="SSan_app/login.png" width="85%" alt="Halaman Login Laundry DF 2">
</p>

### 2. Dashboard

Dashboard menyajikan ringkasan informasi aplikasi, seperti jumlah nota, pendapatan, pelanggan, layanan, grafik pendapatan mingguan, dan layanan terpopuler.

<p align="center">
  <img src="SSan_app/dashboard.png" width="100%" alt="Dashboard Laundry DF 2">
</p>

### 3. Transaksi Nota

Halaman transaksi digunakan untuk mencatat transaksi laundry, memilih pelanggan dan layanan, memasukkan jumlah, serta melihat estimasi subtotal.

<p align="center">
  <img src="SSan_app/transaksi_nota.png" width="100%" alt="Halaman Transaksi Nota">
</p>

### 4. Data Pelanggan

Halaman ini digunakan untuk mengelola informasi pelanggan, termasuk menambah, mengubah, dan menghapus data.

<p align="center">
  <img src="SSan_app/data_pelanggan.png" width="100%" alt="Halaman Data Pelanggan">
</p>

### 5. Katalog Layanan

Halaman katalog layanan digunakan untuk mengelola informasi layanan laundry, harga, dan satuan layanan.

<p align="center">
  <img src="SSan_app/katalog_layanan.png" width="100%" alt="Katalog Layanan">
</p>

### 6. Laporan

Halaman laporan menyajikan informasi total pembayaran pelanggan melalui SQL View serta nota dengan nilai di atas rata-rata menggunakan Subquery.

<p align="center">
  <img src="SSan_app/laporan.png" width="100%" alt="Halaman Laporan">
</p>

---

## ✨ Fitur Aplikasi

| Fitur | Deskripsi |
|---|---|
| Login Kasir | Autentikasi untuk masuk ke aplikasi. |
| Dashboard | Menampilkan ringkasan transaksi dan pendapatan. |
| Transaksi Nota | Mengelola pencatatan transaksi laundry. |
| Data Pelanggan | Menambah, mengubah, menghapus, dan melihat data pelanggan. |
| Katalog Layanan | Mengelola informasi layanan dan harga. |
| Estimasi Subtotal | Menghitung estimasi biaya berdasarkan layanan dan jumlah. |
| Laporan SQL View | Menampilkan total pembayaran setiap pelanggan. |
| Laporan Subquery | Menampilkan nota dengan nilai di atas rata-rata. |

## 🧮 Aturan Perhitungan Transaksi

Aplikasi menerapkan aturan perhitungan berdasarkan kategori layanan.

| Kategori | Ketentuan |
|---|---|
| Kiloan | Jumlah kurang dari 10 kg menggunakan tarif normal. |
| Kiloan | Jumlah minimal 10 kg mendapatkan diskon 10%. |
| Satuan | Jumlah kurang dari 3 item menggunakan tarif normal. |
| Satuan | Jumlah minimal 3 item mendapatkan tambahan biaya packing Rp2.000. |

## 🛠️ Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama. |
| Tkinter | Membuat antarmuka aplikasi desktop. |
| SQLite | Menyimpan dan mengelola data aplikasi. |
| sqlite3 | Menghubungkan Python dengan database SQLite. |
| SQL | Mengelola dan mengolah data database. |

## 🧩 Penerapan Konsep Object-Oriented Programming

Proyek ini menerapkan empat konsep utama OOP:

### 1. Encapsulation

Menggunakan atribut private dengan tanda `__`, serta property getter dan setter untuk mengatur akses dan validasi data.

### 2. Inheritance

Menggunakan pewarisan class `ItemLayanan` kepada class `LayananKiloan` dan `LayananSatuan`.

### 3. Polymorphism

Menerapkan method `hitung_subtotal()` dan `get_kategori()` dengan implementasi yang berbeda pada setiap class turunan.

### 4. Abstraction

Menggunakan Abstract Base Class (ABC) pada `ItemLayanan` dengan method abstrak yang harus diimplementasikan oleh class turunannya.

Selain empat konsep utama tersebut, aplikasi juga menerapkan custom exception, magic method seperti `__str__` dan `__repr__`, serta factory helper untuk membantu pembuatan objek transaksi.

## 🗄️ Database

Aplikasi menggunakan SQLite sebagai database utama untuk menyimpan dan mengelola data.

Database memiliki empat tabel utama:

| Tabel | Fungsi |
|---|---|
| `pelanggan` | Menyimpan data pelanggan. |
| `layanan` | Menyimpan data layanan dan harga. |
| `nota` | Menyimpan data transaksi nota. |
| `detail_nota` | Menyimpan rincian layanan dalam setiap nota. |

Selain tabel, terdapat SQL View bernama `v_total_bayar_pelanggan` untuk menampilkan ringkasan total pembayaran setiap pelanggan.

Repository juga menyediakan file `db_uas_laundry_df2.sql` sebagai file SQL pendukung database.

## 📂 Struktur Repository

```text
UAS_pbo/
│
├── SSan_app/
│   ├── login.png
│   ├── dashboard.png
│   ├── transaksi_nota.png
│   ├── data_pelanggan.png
│   ├── katalog_layanan.png
│   └── laporan.png
│
├── assets/
│
├── kode/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── exceptions.py
│
├── db_uas_laundry_df2.db
├── db_uas_laundry_df2.sql
└── README.md
```

## 🚀 Cara Menjalankan Aplikasi

### 1. Persyaratan

Pastikan perangkat telah memiliki:

- Python versi 3.10 atau lebih baru.
- Tkinter.
- SQLite melalui modul `sqlite3` bawaan Python.

### 2. Clone Repository

Buka terminal atau CMD, kemudian jalankan:

```bash
git clone https://github.com/divabakti06-dev/UAS_pbo.git
```

### 3. Masuk ke Folder Proyek

```bash
cd UAS_pbo
```

### 4. Jalankan Aplikasi

```bash
cd kode
python main.py
```

Aplikasi akan dijalankan melalui antarmuka desktop Tkinter.

## 👩‍💻 Pengembang

<div align="center">

### Nadivatul Latifah

Mahasiswa Teknik Informatika  
STITEK Bontang

[![GitHub](https://img.shields.io/badge/GitHub-divabakti06--dev-181717?style=for-the-badge&logo=github)](https://github.com/divabakti06-dev)

</div>

---

<div align="center">

**LAUNDRY DF 2**

*Sistem Kasir dan Pencatatan Transaksi Nota*

Dikembangkan sebagai proyek Ujian Akhir Semester  
Mata Kuliah Pemrograman Berorientasi Objek.

</div>
