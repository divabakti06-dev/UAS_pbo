
<div align="center">

# 🧺 LAUNDRY DF 2
### SISTEM KASIR & PENCATATAN TRANSAKSI NOTA

<p>
  <strong>Aplikasi Desktop Pengelolaan Transaksi dan Katalog UMKM Laundry</strong>
</p>

<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/GUI-Tkinter-FF69B4?style=for-the-badge" />
<img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
<img src="https://img.shields.io/badge/Paradigm-OOP-orange?style=for-the-badge" />

**Ujian Akhir Semester – Pemrograman Berorientasi Objek**

STITEK Bontang | Teknik Informatika

</div>

---

## 📌 Tentang Proyek

**Laundry DF 2** merupakan aplikasi desktop yang dikembangkan untuk membantu pengelolaan transaksi dan operasional usaha laundry. Aplikasi ini dirancang sebagai sistem kasir dan pencatatan nota yang mengintegrasikan pengelolaan data pelanggan, katalog layanan, transaksi, serta laporan.

Aplikasi dibangun menggunakan bahasa pemrograman Python dengan antarmuka grafis Tkinter dan penyimpanan data menggunakan SQLite.

Pengembangan proyek ini juga menerapkan konsep Object-Oriented Programming (OOP), khususnya empat pilar utama OOP, untuk membangun struktur program yang lebih terorganisir, modular, dan mudah dikembangkan.

## 🎯 Tujuan Proyek

- Membantu proses pencatatan transaksi nota laundry secara digital.
- Mempermudah pengelolaan data pelanggan dan katalog layanan.
- Mengotomatisasi perhitungan subtotal berdasarkan kategori layanan.
- Menyediakan informasi pendapatan dan laporan transaksi.
- Menerapkan konsep OOP dalam pengembangan aplikasi desktop.
- Mengurangi ketergantungan pada pencatatan transaksi secara manual.

## 🛠️ Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Tkinter | Pembuatan antarmuka aplikasi desktop |
| SQLite | Penyimpanan dan pengelolaan database |
| SQL | Pengolahan dan pengambilan data |
| Python ABC | Penerapan abstract class dan abstract method |

Aplikasi memanfaatkan modul bawaan Python, sehingga tidak memerlukan instalasi server database atau driver database tambahan untuk menjalankannya.

## ✨ Fitur Aplikasi

Aplikasi memiliki lima bagian utama yang dapat diakses melalui antarmuka multi-tab.

### 1. 🔐 Login Kasir

- Menyediakan halaman login sebelum pengguna masuk ke aplikasi.
- Memvalidasi username dan password.
- Menampilkan identitas serta peran pengguna yang sedang masuk.
- Menyediakan fitur logout untuk mengakhiri sesi.

### 2. 📊 Dashboard

- Menampilkan ringkasan jumlah nota.
- Menampilkan total pendapatan.
- Menampilkan jumlah pelanggan dan layanan.
- Menyajikan grafik pendapatan mingguan.
- Menampilkan informasi layanan terpopuler.
- Memperbarui ringkasan berdasarkan data transaksi.

### 3. 🧾 Transaksi Nota

- Menambahkan transaksi nota baru.
- Menampilkan daftar transaksi.
- Mengubah data transaksi.
- Menghapus transaksi.
- Melakukan pencarian transaksi.
- Memilih pelanggan dan layanan melalui pilihan data.
- Menghitung subtotal secara otomatis berdasarkan kategori layanan.
- Menampilkan preview perhitungan sebelum transaksi disimpan.

### 4. 👥 Data Pelanggan

- Menambahkan data pelanggan.
- Menampilkan daftar pelanggan.
- Mengubah informasi pelanggan.
- Menghapus data pelanggan.
- Memilih data pelanggan dari tabel.

### 5. 🧺 Katalog Layanan

- Menambahkan jenis layanan laundry.
- Menampilkan daftar layanan.
- Mengubah nama layanan, harga, dan satuan.
- Menghapus layanan.
- Mengelola kategori layanan kiloan maupun satuan.

### 6. 📑 Laporan

- Menampilkan ringkasan total pembayaran setiap pelanggan melalui SQL VIEW.
- Menampilkan transaksi dengan total harga di atas rata-rata menggunakan Subquery.
- Menyediakan tombol untuk memperbarui tampilan laporan.

## 🧮 Aturan Perhitungan Transaksi

Perhitungan subtotal dilakukan menggunakan konsep Polymorphism pada masing-masing kategori layanan.

| Kategori | Ketentuan | Perhitungan |
|---|---|---|
| Kiloan | Jumlah kurang dari 10 kg | Harga normal |
| Kiloan | Jumlah minimal 10 kg | Diskon 10% |
| Satuan | Jumlah kurang dari 3 item | Harga normal |
| Satuan | Jumlah minimal 3 item | Tambahan biaya packing Rp2.000 |

Perhitungan tersebut diterapkan secara otomatis melalui method `hitung_subtotal()` pada masing-masing class layanan.

## 🧠 Penerapan Object-Oriented Programming (OOP)

Proyek ini menerapkan empat pilar utama Object-Oriented Programming.

### 1. Abstraction

Menggunakan abstract class `ItemLayanan` yang diturunkan dari `ABC`.

Class ini memiliki abstract method:

- `hitung_subtotal()`
- `get_kategori()`

Method tersebut wajib diimplementasikan oleh setiap subclass.

### 2. Encapsulation

Menggunakan atribut private dengan awalan double underscore (`__`) serta property getter dan setter.

Setiap perubahan nilai melalui setter akan melewati proses validasi agar data yang digunakan sesuai ketentuan.

### 3. Inheritance

Menggunakan pewarisan class dari `ItemLayanan` ke dua subclass:

- `LayananKiloan`
- `LayananSatuan`

Kedua subclass menggunakan `super()` untuk memanggil konstruktor class induk.

### 4. Polymorphism

Menggunakan method overriding pada `hitung_subtotal()` dan `get_kategori()`.

Setiap kategori layanan memiliki perilaku perhitungan yang berbeda sesuai aturan bisnisnya.

### Implementasi Tambahan

Selain empat pilar OOP, aplikasi juga menggunakan:

- **Dunder Method:** `__str__()` dan `__repr__()` untuk representasi objek.
- **Factory Helper:** `buat_objek_transaksi()` untuk membuat objek sesuai satuan layanan.
- **Custom Exception:** Menangani kesalahan validasi dan operasi database.

## 🗄️ Struktur Database

Aplikasi menggunakan database SQLite dengan nama:

`db_uas_laundry_df2.db`

Terdapat empat tabel utama:

| Tabel | Fungsi |
|---|---|
| `pelanggan` | Menyimpan data pelanggan |
| `layanan` | Menyimpan jenis layanan, harga, dan satuan |
| `nota` | Menyimpan informasi transaksi |
| `detail_nota` | Menyimpan rincian layanan pada setiap transaksi |

### Relasi Antar Tabel

- `pelanggan` berelasi One-to-Many dengan `nota`.
- `nota` berelasi One-to-Many dengan `detail_nota`.
- `layanan` berelasi One-to-Many dengan `detail_nota`.

Tabel `detail_nota` berfungsi sebagai penghubung antara transaksi nota dan layanan yang digunakan.

### Database View

Aplikasi menggunakan VIEW bernama:

`v_total_bayar_pelanggan`

VIEW tersebut menyajikan informasi jumlah nota dan total pembayaran setiap pelanggan.

### Integritas Data

Database menerapkan beberapa constraint, yaitu:

- `PRIMARY KEY`
- `FOREIGN KEY`
- `UNIQUE`
- `NOT NULL`
- `CHECK`
- `DEFAULT`

Relasi antar tabel juga menggunakan aturan `ON UPDATE CASCADE`, `ON DELETE CASCADE`, dan `ON DELETE RESTRICT` sesuai kebutuhan.

## 🏗️ Struktur Proyek

Berikut gambaran struktur repositori:

```text
UAS_pbo/
│
├── assets/
│   └── File ilustrasi dan gambar aplikasi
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

### Keterangan File

| File | Fungsi |
|---|---|
| `main.py` | Mengatur antarmuka GUI, login, dashboard, dan interaksi pengguna |
| `database.py` | Mengelola koneksi, inisialisasi database, serta operasi CRUD SQLite |
| `models.py` | Mendefinisikan class layanan dan logika perhitungan berbasis OOP |
| `exceptions.py` | Mendefinisikan custom exception untuk validasi dan operasi database |
| `db_uas_laundry_df2.db` | File database SQLite |
| `db_uas_laundry_df2.sql` | File implementasi database menggunakan SQL |

## 🚀 Cara Menjalankan Aplikasi

### Persyaratan

Pastikan perangkat telah memiliki:

- Python versi 3.10 atau lebih baru.
- Tkinter yang tersedia pada instalasi Python.
- Sistem operasi desktop yang mendukung Tkinter.

SQLite menggunakan modul bawaan `sqlite3`, sehingga tidak memerlukan instalasi server database tambahan.

### 1. Clone Repository

Buka terminal, kemudian jalankan:

```bash
git clone https://github.com/divabakti06-dev/UAS_pbo.git
```

### 2. Masuk ke Folder Proyek

```bash
cd UAS_pbo
```

### 3. Masuk ke Folder Kode

```bash
cd kode
```

### 4. Jalankan Aplikasi

```bash
python main.py
```

Setelah program dijalankan, aplikasi akan melakukan inisialisasi database SQLite dan menampilkan halaman login kasir.

## 💾 Pengelolaan Database

Database aplikasi menggunakan SQLite dan dikelola langsung melalui file `database.py`.

Pada saat pertama kali dijalankan, aplikasi akan:

1. Membuat database SQLite apabila belum tersedia.
2. Membuat empat tabel utama beserta constraint.
3. Membuat VIEW `v_total_bayar_pelanggan`.
4. Memasukkan data awal apabila database baru dibuat.

File `db_uas_laundry_df2.sql` yang tersedia di repositori merupakan implementasi database dalam bentuk skrip SQL. Aplikasi desktop sendiri menggunakan SQLite melalui modul `sqlite3`.

## 👩‍💻 Identitas Pengembang

| Keterangan | Informasi |
|---|---|
| Nama | Nadivatul Latifah |
| NIM | 202512014 |
| Program Studi | Teknik Informatika |
| Perguruan Tinggi | STITEK Bontang |
| Mata Kuliah | Pemrograman Berorientasi Objek |
| Jenis Proyek | Ujian Akhir Semester (UAS) |

---

<div align="center">

### LAUNDRY DF 2

**Sistem Kasir & Pencatatan Transaksi Nota**

*Developed using Python, Tkinter, SQLite, and Object-Oriented Programming.*

© 2026 Nadivatul Latifah

</div>
