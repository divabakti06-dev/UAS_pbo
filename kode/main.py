"""
main.py
-------
Antarmuka GUI Tkinter Multi-Tab berbasis OOP untuk Proyek UAS PBO:
Sistem Kasir & Katalog UMKM - Laundry DF 2.

Tab Tersedia:
1. Dashboard       : Grafik Pendapatan Mingguan & Layanan Terpopuler (real-time)
2. Transaksi Nota  : Single Core-Flow CRUD (nota + detail_nota) & Kalkulasi OOP
3. Data Pelanggan  : CRUD Master Pelanggan
4. Katalog Layanan : CRUD Master Layanan & Harga
5. Laporan         : SQL View v_total_bayar_pelanggan & Subquery Nota di Atas Rata-Rata

Identitas Mahasiswa:
- Nama  : Nadivatul Latifah
- NIM   : 202512014
- Prodi : Teknik Informatika - STITEK Bontang
"""

from datetime import date, datetime
import hashlib
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from database import DatabaseManager
from exceptions import DatabaseOperationError, LaundryValidationError
from models import ItemLayanan, buat_objek_transaksi


def _aktifkan_high_dpi() -> None:
    """Mengaktifkan mode High-DPI di Windows agar font dan tampilan Tkinter tajam (HD)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def format_rupiah(nominal: float) -> str:
    """Memformat angka ke tampilan mata uang Rupiah (contoh: Rp27.000)."""
    return f"Rp{int(round(nominal)):,.0f}".replace(",", ".")


def _format_rp_singkat(nominal: float) -> str:
    """Memformat angka Rupiah singkat untuk label grafik (contoh: Rp150k, Rp1,2jt)."""
    if nominal <= 0:
        return "Rp0"
    if nominal >= 1_000_000:
        jt = nominal / 1_000_000
        return f"Rp{int(jt)}jt" if abs(jt - round(jt)) < 0.05 else f"Rp{jt:.1f}".replace(".", ",") + "jt"
    if nominal >= 1_000:
        rb = int(round(nominal / 1_000))
        return f"Rp{rb}k"
    return f"Rp{int(round(nominal))}"


def _indeks_hari_senin(tgl_val) -> int:
    """Mengonversi tanggal (date atau string YYYY-MM-DD) ke indeks 0=Sen .. 6=Min."""
    try:
        if isinstance(tgl_val, (date, datetime)):
            return tgl_val.weekday()
        teks = str(tgl_val).strip()[:10]
        return datetime.strptime(teks, "%Y-%m-%d").weekday()
    except Exception:
        return -1


def _hash_password(teks: str) -> str:
    """Menghasilkan hash SHA-256 untuk pencocokan password yang aman."""
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


def _base_resource_dir() -> str:
    """Mengembalikan folder aset baik saat dijalankan via Python maupun .exe (PyInstaller)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def _muat_gambar_asset(nama_file: str) -> tk.PhotoImage | None:
    """Memuat gambar PNG lokal dari folder assets/ tanpa library eksternal (Pillow)."""
    jalur = os.path.join(_base_resource_dir(), "assets", nama_file)
    if not os.path.isfile(jalur):
        return None
    try:
        return tk.PhotoImage(file=jalur)
    except Exception:
        return None


class LoginWindow(tk.Tk):
    """Jendela Login bertema Soft & Rose Pink sebelum masuk ke dashboard utama."""

    BG_MAIN = "#FFF0F5"
    BG_CARD = "#FFFFFF"
    BORDER_PINK = "#F48FB1"
    HEADER_PINK = "#D81B60"
    HEADER_HOVER = "#AD1457"
    TEXT_DARK = "#4A0D25"
    TEXT_MUTED = "#880E4F"

    # Daftar akun kasir (password disimpan dalam bentuk hash SHA-256)
    AKUN_KASIR = {
        "nadiva": {
            "password_hash": _hash_password("202512014"),
            "nama_lengkap": "Nadivatul Latifah",
            "role": "Admin Kasir",
        },
        "admin": {
            "password_hash": _hash_password("laundrydf2"),
            "nama_lengkap": "Operator Laundry DF 2",
            "role": "Kasir",
        },
    }

    def __init__(self, pesan_logout: str | None = None) -> None:
        super().__init__()
        self.user_terautentikasi: dict | None = None

        self.title("Login - LAUNDRY DF 2")
        self.resizable(False, False)
        self.configure(bg=self.BG_MAIN)

        # Faktor skala DPI agar padding, ikon, dan ukuran jendela proporsional & tajam
        self._scale = max(1.0, self.winfo_fpixels("1i") / 96.0)
        s = self._px

        self.var_username = tk.StringVar()
        self.var_password = tk.StringVar()
        self._pw_terlihat = False
        self.var_pesan_error = tk.StringVar(value="")

        # Muat ilustrasi mesin cuci pink dari folder assets/ (opsional, aman jika file tidak ada)
        self._img_login = _muat_gambar_asset("mesin_cuci_pink.png")

        # Container luar blush pink
        outer = tk.Frame(self, bg=self.BG_MAIN, padx=s(22), pady=s(22))
        outer.pack(fill="both", expand=True)

        # Card utama 2 kolom dengan border soft pink
        card = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True)

        # Panel Kiri (Rose Pink + Ilustrasi Mesin Cuci Pink)
        panel_kiri = tk.Frame(card, bg=self.HEADER_PINK, padx=s(26), pady=s(26))
        panel_kiri.pack(side="left", fill="both", expand=True)

        kiri_isi = tk.Frame(panel_kiri, bg=self.HEADER_PINK)
        kiri_isi.pack(expand=True)

        if self._img_login is not None:
            tk.Label(
                kiri_isi,
                image=self._img_login,
                bg=self.HEADER_PINK,
                bd=0,
            ).pack(pady=(0, s(12)))

        tk.Label(
            kiri_isi,
            text="LAUNDRY DF 2",
            bg=self.HEADER_PINK,
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
        ).pack()
        tk.Label(
            kiri_isi,
            text="Sistem Kasir & Pencatatan Transaksi Nota",
            bg=self.HEADER_PINK,
            fg="#FCE4EC",
            font=("Segoe UI", 9),
            wraplength=s(230),
            justify="center",
        ).pack(pady=(s(4), 0))

        # Panel Kanan (Form Login Kasir)
        panel_kanan = tk.Frame(card, bg=self.BG_CARD, padx=s(28), pady=s(26))
        panel_kanan.pack(side="right", fill="both", expand=True)

        tk.Label(
            panel_kanan,
            text="Masuk Kasir",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            panel_kanan,
            text="Silakan masuk menggunakan akun kasir Anda.",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(s(2), s(14)))

        if pesan_logout:
            banner = tk.Frame(
                panel_kanan,
                bg="#FCE4EC",
                highlightbackground=self.BORDER_PINK,
                highlightcolor=self.BORDER_PINK,
                highlightthickness=1,
                padx=s(10),
                pady=s(7),
            )
            banner.pack(fill="x", pady=(0, s(12)))
            tk.Label(
                banner,
                text=pesan_logout,
                bg="#FCE4EC",
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8, "bold"),
                wraplength=s(260),
                justify="center",
            ).pack(fill="x")

        # Input Username dengan border soft pink & highlight saat fokus
        tk.Label(
            panel_kanan,
            text="Username",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        self.user_wrap = tk.Frame(
            panel_kanan,
            bg="#FFFFFF",
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=s(10),
            pady=s(6),
        )
        self.user_wrap.pack(fill="x", pady=(s(5), s(12)))

        self.entry_user = tk.Entry(
            self.user_wrap,
            textvariable=self.var_username,
            width=26,
            bg="#FFFFFF",
            fg=self.TEXT_DARK,
            insertbackground=self.HEADER_PINK,
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 10),
        )
        self.entry_user.pack(fill="x", expand=True)
        self.entry_user.bind("<FocusIn>", lambda _e: self._set_focus_border(self.user_wrap, True))
        self.entry_user.bind("<FocusOut>", lambda _e: self._set_focus_border(self.user_wrap, False))

        # Input Password dengan tombol ikon mata di sisi kanan
        tk.Label(
            panel_kanan,
            text="Password",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        self.pw_wrap = tk.Frame(
            panel_kanan,
            bg="#FFFFFF",
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=s(10),
            pady=s(6),
        )
        self.pw_wrap.pack(fill="x", pady=(s(5), s(4)))

        self.entry_pw = tk.Entry(
            self.pw_wrap,
            textvariable=self.var_password,
            show="•",
            width=23,
            bg="#FFFFFF",
            fg=self.TEXT_DARK,
            insertbackground=self.HEADER_PINK,
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 10),
        )
        self.entry_pw.pack(side="left", fill="x", expand=True)
        self.entry_pw.bind("<FocusIn>", lambda _e: self._set_focus_border(self.pw_wrap, True))
        self.entry_pw.bind("<FocusOut>", lambda _e: self._set_focus_border(self.pw_wrap, False))

        eye_size = s(22)
        self.eye_canvas = tk.Canvas(
            self.pw_wrap,
            width=eye_size,
            height=eye_size,
            bg="#FFFFFF",
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.eye_canvas.pack(side="right", padx=(s(6), 0))
        self.eye_canvas.bind("<Button-1>", lambda _e: self._toggle_password())
        self.eye_canvas.bind("<Enter>", lambda _e: self._gambar_ikon_mata(self.HEADER_PINK))
        self.eye_canvas.bind("<Leave>", lambda _e: self._gambar_ikon_mata(self.TEXT_MUTED))
        self._gambar_ikon_mata(self.TEXT_MUTED)

        tk.Label(
            panel_kanan,
            textvariable=self.var_pesan_error,
            bg=self.BG_CARD,
            fg="#C62828",
            font=("Segoe UI", 8, "bold"),
            wraplength=s(270),
            anchor="w",
            justify="left",
        ).pack(fill="x", pady=(s(4), s(6)))

        btn_masuk = tk.Button(
            panel_kanan,
            text="Masuk",
            command=self._proses_login,
            bg=self.HEADER_PINK,
            fg="#FFFFFF",
            activebackground=self.HEADER_HOVER,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            highlightthickness=0,
            takefocus=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            pady=s(9),
        )
        btn_masuk.pack(fill="x", pady=(s(4), 0))
        btn_masuk.bind("<Enter>", lambda _e: btn_masuk.configure(bg=self.HEADER_HOVER))
        btn_masuk.bind("<Leave>", lambda _e: btn_masuk.configure(bg=self.HEADER_PINK))

        self.bind("<Return>", lambda _e: self._proses_login())

        # Hitung ukuran otomatis agar kedua panel & tombol Masuk selalu pas di layar Windows
        self.update_idletasks()
        lebar = max(s(690), self.winfo_reqwidth())
        tinggi = max(s(430 if pesan_logout else 390), self.winfo_reqheight() + s(6))
        pos_x = max(0, (self.winfo_screenwidth() - lebar) // 2)
        pos_y = max(0, (self.winfo_screenheight() - tinggi) // 2)
        self.geometry(f"{lebar}x{tinggi}+{pos_x}+{pos_y}")

        self.entry_user.focus_set()

    def _px(self, nilai: int) -> int:
        return max(1, int(round(nilai * self._scale)))

    def _set_focus_border(self, frame: tk.Frame, aktif: bool) -> None:
        warna = self.HEADER_PINK if aktif else self.BORDER_PINK
        frame.configure(highlightbackground=warna, highlightcolor=warna)

    def _gambar_ikon_mata(self, warna: str) -> None:
        """Menggambar ikon mata vektor tajam pada Canvas agar seragam di semua versi Windows."""
        c = self.eye_canvas
        c.delete("all")
        w = int(c["width"])
        h = int(c["height"])
        cx, cy = w / 2, h / 2
        rx, ry = w * 0.40, h * 0.25
        stroke = max(1.4, w * 0.08)

        # Garis luar kelopak mata
        c.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, outline=warna, width=stroke)
        # Pupil tengah
        r_p = w * 0.12
        c.create_oval(cx - r_p, cy - r_p, cx + r_p, cy + r_p, fill=warna, outline=warna)
        # Garis silang saat password ditampilkan (eye-off)
        if self._pw_terlihat:
            c.create_line(
                cx - rx * 0.85,
                cy + ry * 1.15,
                cx + rx * 0.85,
                cy - ry * 1.15,
                fill=warna,
                width=stroke,
            )

    def _toggle_password(self) -> None:
        self._pw_terlihat = not self._pw_terlihat
        self.entry_pw.configure(show="" if self._pw_terlihat else "•")
        self._gambar_ikon_mata(self.HEADER_PINK)

    def _proses_login(self) -> None:
        username = self.var_username.get().strip().lower()
        password = self.var_password.get().strip()

        if not username:
            self.var_pesan_error.set("Username wajib diisi.")
            self.entry_user.focus_set()
            return
        if not password:
            self.var_pesan_error.set("Password wajib diisi.")
            self.entry_pw.focus_set()
            return

        akun = self.AKUN_KASIR.get(username)
        if not akun or akun["password_hash"] != _hash_password(password):
            self.var_pesan_error.set("Username atau password salah.")
            self.var_password.set("")
            self.entry_pw.focus_set()
            return

        self.user_terautentikasi = {
            "username": username,
            "nama_lengkap": akun["nama_lengkap"],
            "role": akun["role"],
        }
        self.destroy()


class AplikasiLaundryGUI(tk.Tk):
    """Aplikasi Desktop Tkinter Multi-Tab bertema Soft & Rose Pink untuk Laundry DF 2."""

    # ------------------------------------------------------------------
    # PALET WARNA SOFT & ROSE PINK THEME
    # ------------------------------------------------------------------
    BG_MAIN = "#FFF0F5"        # Soft Blush Pink
    BG_CARD = "#FFFFFF"        # Card Putih Bersih
    BORDER_PINK = "#F48FB1"    # Border tipis pink
    HEADER_PINK = "#D81B60"    # Rose Pink banner atas
    HEADER_SUB = "#FCE4EC"     # Subtitle banner
    TEXT_DARK = "#4A0D25"      # Maroon gelap (kontras tinggi)
    TEXT_MUTED = "#880E4F"     # Rose gelap untuk label

    BTN_TAMBAH_BG = "#D81B60"
    BTN_TAMBAH_HOVER = "#AD1457"
    BTN_UBAH_BG = "#EC407A"
    BTN_UBAH_HOVER = "#D81B60"
    BTN_HAPUS_BG = "#E53935"
    BTN_HAPUS_HOVER = "#C62828"
    BTN_RESET_BG = "#F8BBD0"
    BTN_RESET_HOVER = "#F48FB1"
    BTN_RESET_FG = "#880E4F"

    TREE_HEADER_BG = "#C2185B"
    TREE_HEADER_FG = "#FFFFFF"
    ROW_EVEN = "#FFFFFF"
    ROW_ODD = "#FCE4EC"
    ROW_SELECT_BG = "#F48FB1"
    ROW_SELECT_FG = "#4A0D25"

    def __init__(self, db_manager: DatabaseManager, user: dict) -> None:
        super().__init__()
        self.db = db_manager
        self.user = user
        self.is_logout = False

        # Collections of Objects: menampung list objek LayananKiloan / LayananSatuan
        self.daftar_transaksi: list[ItemLayanan] = []
        self.daftar_pelanggan: list[dict] = []
        self.daftar_layanan: list[dict] = []
        self.map_pelanggan: dict[str, dict] = {}
        self.map_layanan: dict[str, dict] = {}
        self._id_layanan_lama: str | None = None

        # Konfigurasi jendela utama responsif & tajam mengikuti resolusi layar
        self._scale = max(1.0, self.winfo_fpixels("1i") / 96.0)
        self.title("LAUNDRY DF 2 - Sistem Transaksi Nota")
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        lebar = min(int(sw * 0.90), int(1280 * self._scale))
        tinggi = min(int(sh * 0.86), int(800 * self._scale))
        pos_x = max(0, (sw - lebar) // 2)
        pos_y = max(0, (sh - tinggi) // 2)
        self.geometry(f"{lebar}x{tinggi}+{pos_x}+{pos_y}")
        self.minsize(min(int(1000 * self._scale), sw - 40), min(int(640 * self._scale), sh - 60))
        self.configure(bg=self.BG_MAIN)

        # Variabel KPI Summary Cards
        self.var_kpi_nota = tk.StringVar(value="0")
        self.var_kpi_pendapatan = tk.StringVar(value="Rp0")
        self.var_kpi_pelanggan = tk.StringVar(value="0")
        self.var_kpi_layanan = tk.StringVar(value="0")

        # Variabel Form Tab 1: Transaksi Nota
        self.var_no_nota = tk.StringVar()
        self.var_tgl_selesai = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.var_pelanggan = tk.StringVar()
        self.var_layanan = tk.StringVar()
        self.var_jumlah = tk.StringVar()
        self.var_cari = tk.StringVar()
        self.var_preview_keterangan = tk.StringVar(value="Pilih layanan & masukkan jumlah")
        self.var_preview_subtotal = tk.StringVar(value="Rp0")
        self.var_ringkasan_tabel = tk.StringVar(value="Total Nota: 0 · Total Pendapatan (OOP): Rp0")

        # Variabel Form Tab 2: Data Pelanggan
        self.var_plg_id = tk.StringVar()
        self.var_plg_nama = tk.StringVar()
        self.var_plg_cari = tk.StringVar()

        # Variabel Form Tab 3: Katalog Layanan
        self.var_lyn_id = tk.StringVar()
        self.var_lyn_nama = tk.StringVar()
        self.var_lyn_harga = tk.StringVar()
        self.var_lyn_satuan = tk.StringVar()

        # Variabel Tab 4: Laporan SQL
        self.var_laporan_rata = tk.StringVar(value="Rata-rata Total Nota: Rp0")

        # Bangun tema ttk & komponen UI
        self._konfigurasi_style()
        self._bangun_header()
        self._bangun_kpi_bar()
        self._bangun_notebook()
        self._bangun_footer()

        # Listener otomatis preview kalkulasi polimorfisme
        self.var_layanan.trace_add("write", lambda *_: self._update_preview_subtotal())
        self.var_jumlah.trace_add("write", lambda *_: self._update_preview_subtotal())

        # Muat seluruh data awal dari SQLite
        self._muat_semua_data()
        self.reset_form()

    # ------------------------------------------------------------------
    # KONFIGURASI STYLE TTK ('clam')
    # ------------------------------------------------------------------
    def _konfigurasi_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Pink.TNotebook",
            background=self.BG_MAIN,
            borderwidth=0,
            tabmargins=(2, 4, 2, 0),
        )
        style.configure(
            "Pink.TNotebook.Tab",
            background="#FCE4EC",
            foreground=self.TEXT_MUTED,
            padding=(18, 9),
            borderwidth=1,
            bordercolor=self.BORDER_PINK,
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Pink.TNotebook.Tab",
            background=[("selected", self.HEADER_PINK), ("active", "#F8BBD0")],
            foreground=[("selected", "#FFFFFF"), ("active", self.TEXT_DARK)],
            expand=[("selected", (1, 1, 1, 0))],
        )

        style.configure(
            "Pink.TCombobox",
            fieldbackground="#FFFFFF",
            background="#F8BBD0",
            foreground=self.TEXT_DARK,
            bordercolor=self.BORDER_PINK,
            lightcolor=self.BORDER_PINK,
            darkcolor=self.BORDER_PINK,
            arrowcolor=self.TEXT_MUTED,
            padding=5,
        )
        style.map(
            "Pink.TCombobox",
            fieldbackground=[("readonly", "#FFFFFF"), ("disabled", "#FCE4EC")],
            selectbackground=[("readonly", "#F8BBD0")],
            selectforeground=[("readonly", self.TEXT_DARK)],
        )

        style.configure(
            "Pink.Treeview",
            background=self.ROW_EVEN,
            foreground=self.TEXT_DARK,
            fieldbackground=self.ROW_EVEN,
            rowheight=int(round(29 * self._scale)),
            bordercolor=self.BORDER_PINK,
            lightcolor=self.BORDER_PINK,
            darkcolor=self.BORDER_PINK,
            font=("Segoe UI", 9),
        )
        style.map(
            "Pink.Treeview",
            background=[("selected", self.ROW_SELECT_BG)],
            foreground=[("selected", self.ROW_SELECT_FG)],
        )

        style.configure(
            "Pink.Treeview.Heading",
            background=self.TREE_HEADER_BG,
            foreground=self.TREE_HEADER_FG,
            relief="flat",
            bordercolor="#AD1457",
            padding=(6, 7),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Pink.Treeview.Heading",
            background=[("active", "#AD1457")],
            foreground=[("active", "#FFFFFF")],
        )

        style.configure(
            "Pink.Vertical.TScrollbar",
            background="#F8BBD0",
            troughcolor=self.BG_MAIN,
            bordercolor=self.BORDER_PINK,
            arrowcolor=self.TEXT_MUTED,
        )
        style.configure(
            "Pink.Horizontal.TScrollbar",
            background="#F8BBD0",
            troughcolor=self.BG_MAIN,
            bordercolor=self.BORDER_PINK,
            arrowcolor=self.TEXT_MUTED,
        )

    def _entry_opts(self) -> dict:
        return {
            "bg": "#FFFFFF",
            "fg": self.TEXT_DARK,
            "insertbackground": self.HEADER_PINK,
            "relief": "flat",
            "bd": 0,
            "highlightthickness": 1,
            "highlightbackground": self.BORDER_PINK,
            "highlightcolor": self.HEADER_PINK,
            "font": ("Segoe UI", 9),
        }

    def _label_opts(self) -> dict:
        return {
            "bg": self.BG_CARD,
            "fg": self.TEXT_DARK,
            "font": ("Segoe UI", 9, "bold"),
        }

    def _buat_tombol(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover_bg: str,
        fg: str = "#FFFFFF",
        width: int = 14,
    ) -> tk.Button:
        """Membuat tombol dengan efek hover warna lembut yang konsisten."""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            highlightthickness=0,
            takefocus=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=7,
            width=width,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover_bg))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    # ------------------------------------------------------------------
    # HEADER & KARTU RINGKASAN (KPI)
    # ------------------------------------------------------------------
    def _bangun_header(self) -> None:
        header = tk.Frame(self, bg=self.HEADER_PINK, padx=24, pady=12)
        header.pack(fill="x")

        kiri = tk.Frame(header, bg=self.HEADER_PINK)
        kiri.pack(side="left", fill="x", expand=True)

        # Logo emblem keranjang laundry pink dari folder assets/ (opsional, aman jika file tidak ada)
        self._img_logo = _muat_gambar_asset("logo_header.png")
        if self._img_logo is not None:
            tk.Label(
                kiri,
                image=self._img_logo,
                bg=self.HEADER_PINK,
                bd=0,
            ).pack(side="left", padx=(0, 12))

        judul_wrap = tk.Frame(kiri, bg=self.HEADER_PINK)
        judul_wrap.pack(side="left", fill="x", expand=True)

        tk.Label(
            judul_wrap,
            text="LAUNDRY DF 2 - SISTEM TRANSAKSI NOTA",
            bg=self.HEADER_PINK,
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            judul_wrap,
            text="Sistem Kasir & Katalog UMKM Laundry DF 2",
            bg=self.HEADER_PINK,
            fg=self.HEADER_SUB,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        kanan = tk.Frame(header, bg=self.HEADER_PINK)
        kanan.pack(side="right")

        tk.Label(
            kanan,
            text=f"{self.user['nama_lengkap']}  ·  {self.user['role']}",
            bg=self.HEADER_PINK,
            fg=self.HEADER_SUB,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 12))

        btn_logout = tk.Button(
            kanan,
            text="Logout",
            command=self.aksi_logout,
            bg="#FFFFFF",
            fg="#AD1457",
            activebackground="#FCE4EC",
            activeforeground="#880E4F",
            relief="flat",
            bd=0,
            highlightthickness=0,
            takefocus=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=16,
            pady=6,
        )
        btn_logout.pack(side="left")
        btn_logout.bind("<Enter>", lambda _e: btn_logout.configure(bg="#FCE4EC"))
        btn_logout.bind("<Leave>", lambda _e: btn_logout.configure(bg="#FFFFFF"))

    def aksi_logout(self) -> None:
        """Keluar dari sesi aktif dan kembali (loop) ke jendela Login."""
        self.is_logout = True
        self.destroy()

    def _bangun_kpi_bar(self) -> None:
        wrapper = tk.Frame(self, bg=self.BG_MAIN, padx=20, pady=10)
        wrapper.pack(fill="x")

        self._kpi_imgs: list[tk.PhotoImage | None] = []
        self._kpi_cards: list[tuple[tk.Frame, list[tk.Widget], int]] = []
        cards = [
            ("Total Transaksi Nota", self.var_kpi_nota, self.HEADER_PINK, "kpi_nota.png", 1),
            ("Total Pendapatan (OOP)", self.var_kpi_pendapatan, "#AD1457", "kpi_pendapatan.png", 4),
            ("Jumlah Pelanggan", self.var_kpi_pelanggan, "#C2185B", "kpi_pelanggan.png", 2),
            ("Jumlah Layanan", self.var_kpi_layanan, "#EC407A", "kpi_layanan.png", 3),
        ]

        for idx, (judul, var_nilai, warna_angka, nama_img, target_tab) in enumerate(cards):
            card = tk.Frame(
                wrapper,
                bg=self.BG_CARD,
                highlightbackground=self.BORDER_PINK,
                highlightcolor=self.BORDER_PINK,
                highlightthickness=1,
                padx=16,
                pady=10,
                cursor="hand2",
            )
            pad_left = 0 if idx == 0 else 6
            pad_right = 0 if idx == len(cards) - 1 else 6
            card.grid(row=0, column=idx, sticky="ew", padx=(pad_left, pad_right))
            wrapper.columnconfigure(idx, weight=1)

            teks_wrap = tk.Frame(card, bg=self.BG_CARD, cursor="hand2")
            teks_wrap.pack(side="left", fill="x", expand=True)

            lbl_judul = tk.Label(
                teks_wrap,
                text=judul,
                bg=self.BG_CARD,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8, "bold"),
                cursor="hand2",
            )
            lbl_judul.pack(anchor="w")

            lbl_nilai = tk.Label(
                teks_wrap,
                textvariable=var_nilai,
                bg=self.BG_CARD,
                fg=warna_angka,
                font=("Segoe UI", 15, "bold"),
                cursor="hand2",
            )
            lbl_nilai.pack(anchor="w", pady=(2, 0))

            anak: list[tk.Widget] = [card, teks_wrap, lbl_judul, lbl_nilai]

            img_kpi = _muat_gambar_asset(nama_img)
            self._kpi_imgs.append(img_kpi)
            if img_kpi is not None:
                lbl_img = tk.Label(
                    card,
                    image=img_kpi,
                    bg=self.BG_CARD,
                    bd=0,
                    cursor="hand2",
                )
                lbl_img.pack(side="right", padx=(10, 0))
                anak.append(lbl_img)

            def _klik(_e: tk.Event, tab_idx: int = target_tab) -> None:
                self.notebook.select(tab_idx)

            def _hover_on(
                _e: tk.Event, frame_ref: tk.Frame = card, items: list[tk.Widget] = anak
            ) -> None:
                frame_ref.configure(
                    bg="#FFF8FA",
                    highlightbackground=self.HEADER_PINK,
                    highlightcolor=self.HEADER_PINK,
                )
                for w in items[1:]:
                    w.configure(bg="#FFF8FA")

            def _hover_off(
                _e: tk.Event,
                frame_ref: tk.Frame = card,
                items: list[tk.Widget] = anak,
                tab_idx: int = target_tab,
            ) -> None:
                aktif = self._tab_aktif_idx() == tab_idx
                bg_warna = "#FFF8FA" if aktif else self.BG_CARD
                border_warna = self.HEADER_PINK if aktif else self.BORDER_PINK
                frame_ref.configure(
                    bg=bg_warna,
                    highlightbackground=border_warna,
                    highlightcolor=border_warna,
                )
                for w in items[1:]:
                    w.configure(bg=bg_warna)

            for w in anak:
                w.bind("<Button-1>", _klik)
                w.bind("<Enter>", _hover_on)
                w.bind("<Leave>", _hover_off)

            self._kpi_cards.append((card, anak, target_tab))

    def _tab_aktif_idx(self) -> int:
        if not hasattr(self, "notebook"):
            return 0
        try:
            return int(self.notebook.index(self.notebook.select()))
        except Exception:
            return 0

    def _perbarui_highlight_kpi(self) -> None:
        aktif_idx = self._tab_aktif_idx()
        for frame_ref, items, tab_idx in getattr(self, "_kpi_cards", []):
            aktif = tab_idx == aktif_idx
            bg_warna = "#FFF8FA" if aktif else self.BG_CARD
            border_warna = self.HEADER_PINK if aktif else self.BORDER_PINK
            frame_ref.configure(
                bg=bg_warna,
                highlightbackground=border_warna,
                highlightcolor=border_warna,
            )
            for w in items[1:]:
                w.configure(bg=bg_warna)

    def _bangun_notebook(self) -> None:
        holder = tk.Frame(self, bg=self.BG_MAIN, padx=20)
        holder.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(holder, style="Pink.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        self.tab_dashboard = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.tab_transaksi = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.tab_pelanggan = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.tab_layanan = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.tab_laporan = tk.Frame(self.notebook, bg=self.BG_MAIN)

        self.notebook.add(self.tab_dashboard, text="  Dashboard  ")
        self.notebook.add(self.tab_transaksi, text="  Transaksi Nota  ")
        self.notebook.add(self.tab_pelanggan, text="  Data Pelanggan  ")
        self.notebook.add(self.tab_layanan, text="  Katalog Layanan  ")
        self.notebook.add(self.tab_laporan, text="  Laporan  ")

        self._bangun_tab_dashboard()
        self._bangun_tab_transaksi()
        self._bangun_tab_pelanggan()
        self._bangun_tab_layanan()
        self._bangun_tab_laporan()

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _bangun_tab_dashboard(self) -> None:
        self._data_dashboard: list = []
        outer = tk.Frame(self.tab_dashboard, bg=self.BG_MAIN, pady=10)
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.columnconfigure(1, weight=1)
        outer.rowconfigure(0, weight=1)

        # Panel kiri: Ringkasan Pendapatan Mingguan (grafik batang dinamis)
        kiri_card = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        kiri_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        hdr_kiri = tk.Frame(kiri_card, bg=self.BG_CARD)
        hdr_kiri.pack(fill="x", pady=(0, 10))
        tk.Label(
            hdr_kiri,
            text="Ringkasan Pendapatan Mingguan",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")
        self.var_dash_total_nota = tk.StringVar(value="Total 0 transaksi aktif")
        tk.Label(
            hdr_kiri,
            textvariable=self.var_dash_total_nota,
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(side="right")

        self.canvas_mingguan = tk.Canvas(
            kiri_card,
            bg=self.BG_CARD,
            highlightthickness=0,
            bd=0,
            height=290,
        )
        self.canvas_mingguan.pack(fill="both", expand=True)
        self.canvas_mingguan.bind("<Configure>", lambda _e: self._gambar_grafik_mingguan())

        # Panel kanan: Layanan Terpopuler (ikon vektor + progress bar dinamis)
        kanan_card = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        kanan_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        hdr_kanan = tk.Frame(kanan_card, bg=self.BG_CARD)
        hdr_kanan.pack(fill="x", pady=(0, 10))
        tk.Label(
            hdr_kanan,
            text="Layanan Terpopuler",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")
        tk.Label(
            hdr_kanan,
            text="Berdasarkan jumlah nota",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(side="right")

        self.frame_layanan_populer = tk.Frame(kanan_card, bg=self.BG_CARD)
        self.frame_layanan_populer.pack(fill="both", expand=True)

    def _perbarui_dashboard(self) -> None:
        if not hasattr(self, "canvas_mingguan"):
            return
        total = len(getattr(self, "_data_dashboard", []))
        self.var_dash_total_nota.set(f"Total {total} transaksi aktif")
        self._gambar_grafik_mingguan()
        self._gambar_layanan_populer()

    def _gambar_grafik_mingguan(self) -> None:
        c = self.canvas_mingguan
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 120 or h < 120:
            return

        hari_labels = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
        totals = [0.0] * 7
        for obj in getattr(self, "_data_dashboard", []):
            idx = _indeks_hari_senin(obj.tgl_selesai)
            if 0 <= idx < 7:
                totals[idx] += float(obj.hitung_subtotal())

        max_val = max(totals) if totals else 0.0
        if max_val <= 0:
            y_max, step = 250_000.0, 50_000.0
        else:
            raw_step = max_val / 5.0
            nice_steps = [
                10_000, 20_000, 25_000, 50_000, 75_000, 100_000,
                150_000, 200_000, 250_000, 500_000, 1_000_000,
            ]
            step = next((s for s in nice_steps if s >= raw_step), int((raw_step // 500_000 + 1) * 500_000))
            import math
            y_max = max(math.ceil(max_val / step) * step, step * 5)

        pad_left = 56
        pad_right = 18
        pad_top = 28
        pad_bottom = 34
        plot_w = max(40, w - pad_left - pad_right)
        plot_h = max(40, h - pad_top - pad_bottom)
        y_base = pad_top + plot_h

        # Garis grid horizontal & label sumbu Y
        val = 0.0
        while val <= y_max + 0.1:
            y = y_base - (val / y_max) * plot_h
            line_col = self.BORDER_PINK if val == 0 else "#FCE4EC"
            c.create_line(pad_left, y, w - pad_right, y, fill=line_col, width=1)
            c.create_text(
                pad_left - 8,
                y,
                text=_format_rp_singkat(val),
                anchor="e",
                fill=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            )
            val += step

        # Batang grafik per hari
        slot_w = plot_w / 7.0
        bar_w = min(48, max(20, slot_w * 0.56))
        for i, hari in enumerate(hari_labels):
            cx = pad_left + slot_w * i + slot_w / 2.0
            total_hari = totals[i]
            ratio = (total_hari / max_val) if max_val > 0 else 0.0

            if total_hari > 0:
                bh = max(8, (total_hari / y_max) * plot_h)
                y_top = y_base - bh
                if ratio >= 0.85:
                    col = "#EC407A"
                elif ratio >= 0.65:
                    col = "#F06292"
                elif ratio >= 0.45:
                    col = "#F48FB1"
                elif ratio >= 0.25:
                    col = "#F8BBD0"
                else:
                    col = "#FCE4EC"

                x0, x1 = cx - bar_w / 2.0, cx + bar_w / 2.0
                r = min(6, bar_w / 4.0, bh / 2.0)
                c.create_polygon(
                    x0, y_base,
                    x0, y_top + r,
                    x0 + r, y_top,
                    x1 - r, y_top,
                    x1, y_top + r,
                    x1, y_base,
                    fill=col,
                    outline="",
                    smooth=False,
                )
                c.create_text(
                    cx,
                    y_top - 10,
                    text=_format_rp_singkat(total_hari),
                    fill=self.TEXT_DARK,
                    font=("Segoe UI", 8, "bold"),
                )
            else:
                c.create_text(
                    cx,
                    y_base - 10,
                    text="Rp0",
                    fill=self.TEXT_MUTED,
                    font=("Segoe UI", 8),
                )

            c.create_text(
                cx,
                y_base + 16,
                text=hari,
                fill=self.TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
            )

    def _gambar_ikon_layanan(self, canvas: tk.Canvas, nama_layanan: str) -> None:
        s = 32
        pink = self.HEADER_PINK
        lower = nama_layanan.lower()
        if "setrika" in lower and "cuci" not in lower:
            # Ikon setrika sederhana
            canvas.create_line(7, 23, 25, 23, fill=pink, width=2)
            canvas.create_line(7, 23, 12, 14, 24, 14, 25, 23, fill=pink, width=2)
            canvas.create_line(14, 14, 14, 10, 21, 10, 21, 14, fill=pink, width=2)
        elif "bed" in lower or "selimut" in lower or "seprai" in lower:
            # Ikon selimut / bedcover terlipat
            canvas.create_rectangle(6, 12, 26, 18, outline=pink, width=2)
            canvas.create_rectangle(6, 18, 26, 24, outline=pink, width=2)
            canvas.create_line(10, 15, 22, 15, fill=pink, width=1.5)
        elif "cuci" in lower:
            # Ikon mesin cuci
            canvas.create_rectangle(7, 6, 25, 26, outline=pink, width=2)
            canvas.create_line(7, 11, 25, 11, fill=pink, width=1.5)
            canvas.create_oval(11, 14, 21, 24, outline=pink, width=2)
            canvas.create_oval(10, 8, 12, 10, fill=pink, outline="")
        else:
            # Ikon baju / karpet / lainnya
            canvas.create_polygon(
                11, 8, 14, 11, 18, 11, 21, 8,
                26, 12, 23, 16, 21, 15, 21, 25,
                11, 25, 11, 15, 9, 16, 6, 12,
                outline=pink, fill="", width=2,
            )

    def _gambar_layanan_populer(self) -> None:
        container = self.frame_layanan_populer
        for child in container.winfo_children():
            child.destroy()

        data = getattr(self, "_data_dashboard", [])
        total_nota = len(data)
        if total_nota == 0:
            tk.Label(
                container,
                text="Belum ada transaksi tercatat.\nTambahkan nota baru di tab Transaksi Nota.",
                bg=self.BG_CARD,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 9),
                justify="center",
            ).pack(expand=True, pady=24)
            return

        agregat: dict[str, dict] = {}
        for obj in data:
            kunci = str(obj.nama_layanan)
            item = agregat.get(kunci)
            if item is None:
                item = {
                    "nama": obj.nama_layanan,
                    "satuan": str(obj.satuan).upper(),
                    "count": 0,
                    "revenue": 0.0,
                }
                agregat[kunci] = item
            item["count"] += 1
            item["revenue"] += float(obj.hitung_subtotal())

        top_list = sorted(
            agregat.values(), key=lambda x: (x["count"], x["revenue"]), reverse=True
        )[:5]

        wrap = tk.Frame(container, bg=self.BG_CARD)
        wrap.pack(fill="both", expand=True, pady=(6, 0))

        for item in top_list:
            pct = int(round((item["count"] / total_nota) * 100))
            row = tk.Frame(wrap, bg=self.BG_CARD)
            row.pack(fill="x", pady=8)

            icon_box = tk.Frame(
                row,
                bg=self.BG_MAIN,
                highlightbackground="#FCE4EC",
                highlightcolor="#FCE4EC",
                highlightthickness=1,
                padx=4,
                pady=4,
            )
            icon_box.pack(side="left", padx=(0, 12))
            ic = tk.Canvas(
                icon_box, width=32, height=32, bg=self.BG_MAIN, highlightthickness=0, bd=0
            )
            ic.pack()
            self._gambar_ikon_layanan(ic, item["nama"])

            info = tk.Frame(row, bg=self.BG_CARD)
            info.pack(side="left", fill="x", expand=True)

            baris_atas = tk.Frame(info, bg=self.BG_CARD)
            baris_atas.pack(fill="x")
            tk.Label(
                baris_atas,
                text=f"{item['nama']} ({item['satuan']})",
                bg=self.BG_CARD,
                fg=self.TEXT_DARK,
                font=("Segoe UI", 9, "bold"),
            ).pack(side="left")
            tk.Label(
                baris_atas,
                text=f"{pct}%",
                bg=self.BG_CARD,
                fg=self.TEXT_DARK,
                font=("Segoe UI", 9, "bold"),
            ).pack(side="right")

            track = tk.Canvas(
                info, height=10, bg=self.BG_CARD, highlightthickness=0, bd=0
            )
            track.pack(fill="x", pady=(4, 2))

            def _lukis_bar(event: tk.Event, c_ref: tk.Canvas = track, persen: int = pct) -> None:
                c_ref.delete("all")
                cw = max(40, event.width)
                c_ref.create_rectangle(0, 0, cw, 10, fill="#EEF2F6", outline="")
                fw = max(6, int(cw * (persen / 100.0)))
                c_ref.create_rectangle(0, 0, fw, 10, fill=self.HEADER_PINK, outline="")

            track.bind("<Configure>", _lukis_bar)

            tk.Label(
                info,
                text=f"{item['count']} nota  ·  {format_rupiah(item['revenue'])}",
                bg=self.BG_CARD,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            ).pack(anchor="w")

    def _bangun_footer(self) -> None:
        footer = tk.Frame(self, bg=self.BG_MAIN, padx=20)
        footer.pack(fill="x", pady=(6, 10))
        tk.Label(
            footer,
            text=(
                "Klik baris pada tabel untuk mengisi form otomatis sebelum mengubah atau menghapus data.  ·  "
                "Semua perubahan langsung tersimpan di SQLite db_uas_laundry_df2.db."
            ),
            bg=self.BG_MAIN,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack(side="left")

    # ------------------------------------------------------------------
    # TAB 1: TRANSAKSI NOTA (SINGLE CORE-FLOW)
    # ------------------------------------------------------------------
    def _bangun_tab_transaksi(self) -> None:
        outer_form = tk.Frame(self.tab_transaksi, bg=self.BG_MAIN, pady=10)
        outer_form.pack(fill="x")

        card = tk.Frame(
            outer_form,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=18,
            pady=12,
        )
        card.pack(fill="x")

        form_kiri = tk.Frame(card, bg=self.BG_CARD)
        form_kiri.pack(side="left", fill="both", expand=True)

        tk.Label(
            form_kiri,
            text="Form Pencatatan Transaksi Nota",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        label_opts = self._label_opts()
        entry_opts = self._entry_opts()

        tk.Label(form_kiri, text="No. Nota", **label_opts).grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=4
        )
        self.entry_no_nota = tk.Entry(form_kiri, textvariable=self.var_no_nota, width=26, **entry_opts)
        self.entry_no_nota.grid(row=1, column=1, sticky="ew", padx=(0, 24), pady=4, ipady=4)

        tk.Label(form_kiri, text="Tgl. Selesai (YYYY-MM-DD)", **label_opts).grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=4
        )
        self.entry_tgl = tk.Entry(form_kiri, textvariable=self.var_tgl_selesai, width=26, **entry_opts)
        self.entry_tgl.grid(row=2, column=1, sticky="ew", padx=(0, 24), pady=4, ipady=4)

        tk.Label(form_kiri, text="Pelanggan", **label_opts).grid(
            row=3, column=0, sticky="w", padx=(0, 10), pady=4
        )
        self.combo_pelanggan = ttk.Combobox(
            form_kiri,
            textvariable=self.var_pelanggan,
            state="readonly",
            style="Pink.TCombobox",
            width=28,
            font=("Segoe UI", 9),
        )
        self.combo_pelanggan.grid(row=3, column=1, sticky="ew", padx=(0, 24), pady=4)

        tk.Label(form_kiri, text="Layanan", **label_opts).grid(
            row=1, column=2, sticky="w", padx=(0, 10), pady=4
        )
        self.combo_layanan = ttk.Combobox(
            form_kiri,
            textvariable=self.var_layanan,
            state="readonly",
            style="Pink.TCombobox",
            width=30,
            font=("Segoe UI", 9),
        )
        self.combo_layanan.grid(row=1, column=3, sticky="ew", pady=4)

        tk.Label(form_kiri, text="Jumlah (kg / item)", **label_opts).grid(
            row=2, column=2, sticky="w", padx=(0, 10), pady=4
        )
        self.entry_jumlah = tk.Entry(form_kiri, textvariable=self.var_jumlah, width=30, **entry_opts)
        self.entry_jumlah.grid(row=2, column=3, sticky="ew", pady=4, ipady=4)

        preview_box = tk.Frame(
            form_kiri,
            bg="#FCE4EC",
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=12,
            pady=5,
        )
        preview_box.grid(row=3, column=2, columnspan=2, sticky="ew", pady=4)

        tk.Label(
            preview_box,
            text="Estimasi Subtotal (OOP):",
            bg="#FCE4EC",
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            preview_box,
            textvariable=self.var_preview_subtotal,
            bg="#FCE4EC",
            fg=self.HEADER_PINK,
            font=("Segoe UI", 11, "bold"),
        ).grid(row=0, column=1, sticky="e", padx=(10, 0))
        tk.Label(
            preview_box,
            textvariable=self.var_preview_keterangan,
            bg="#FCE4EC",
            fg=self.TEXT_DARK,
            font=("Segoe UI", 8),
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(1, 0))
        preview_box.columnconfigure(1, weight=1)

        form_kiri.columnconfigure(1, weight=1)
        form_kiri.columnconfigure(3, weight=1)

        btn_bar = tk.Frame(form_kiri, bg=self.BG_CARD)
        btn_bar.grid(row=4, column=0, columnspan=4, sticky="w", pady=(12, 0))

        self._buat_tombol(
            btn_bar, "Tambah", self.aksi_tambah, self.BTN_TAMBAH_BG, self.BTN_TAMBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Ubah", self.aksi_ubah, self.BTN_UBAH_BG, self.BTN_UBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Hapus", self.aksi_hapus, self.BTN_HAPUS_BG, self.BTN_HAPUS_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar,
            "Reset / Bersihkan",
            self.reset_form,
            self.BTN_RESET_BG,
            self.BTN_RESET_HOVER,
            fg=self.BTN_RESET_FG,
            width=17,
        ).pack(side="left")

        tk.Label(
            form_kiri,
            text="Kiloan >= 10 kg: diskon 10%  ·  Satuan >= 3 item: +packing Rp2.000",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8, "italic"),
        ).grid(row=5, column=0, columnspan=4, sticky="w", pady=(8, 0))

        # Panel kanan: Ilustrasi mesin cetak nota Laundry DF 2 (opsional, aman jika file tidak ada)
        self._img_mesin_nota = _muat_gambar_asset("mesin_nota.png")
        if self._img_mesin_nota is not None:
            panel_nota = tk.Frame(
                card,
                bg=self.BG_MAIN,
                highlightbackground="#FCE4EC",
                highlightcolor="#FCE4EC",
                highlightthickness=1,
                padx=14,
                pady=8,
            )
            panel_nota.pack(side="right", fill="y", padx=(18, 0))
            tk.Label(
                panel_nota,
                image=self._img_mesin_nota,
                bg=self.BG_MAIN,
                bd=0,
            ).pack()
            tk.Label(
                panel_nota,
                text="Nota Transaksi",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
            ).pack(pady=(4, 0))
            tk.Label(
                panel_nota,
                text="Laundry DF 2",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            ).pack()

        # Toolbar pencarian
        toolbar = tk.Frame(self.tab_transaksi, bg=self.BG_MAIN, pady=2)
        toolbar.pack(fill="x")

        tk.Label(
            toolbar,
            text="Daftar Transaksi Nota",
            bg=self.BG_MAIN,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        tk.Label(
            toolbar,
            textvariable=self.var_ringkasan_tabel,
            bg=self.BG_MAIN,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(14, 0))

        search_box = tk.Frame(toolbar, bg=self.BG_MAIN)
        search_box.pack(side="right")

        self.entry_cari = tk.Entry(search_box, textvariable=self.var_cari, width=22, **entry_opts)
        self.entry_cari.pack(side="left", ipady=3, padx=(0, 6))
        self.entry_cari.bind("<Return>", lambda _e: self._muat_data_transaksi(self.var_cari.get()))

        tk.Button(
            search_box,
            text="Cari",
            command=lambda: self._muat_data_transaksi(self.var_cari.get()),
            bg=self.BTN_UBAH_BG,
            fg="#FFFFFF",
            activebackground=self.BTN_TAMBAH_BG,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            highlightthickness=0,
            takefocus=0,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
        ).pack(side="left", padx=(0, 4))

        tk.Button(
            search_box,
            text="Semua",
            command=self._tampilkan_semua_transaksi,
            bg=self.BTN_RESET_BG,
            fg=self.BTN_RESET_FG,
            activebackground=self.BTN_RESET_HOVER,
            activeforeground=self.BTN_RESET_FG,
            relief="flat",
            bd=0,
            highlightthickness=0,
            takefocus=0,
            cursor="hand2",
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
        ).pack(side="left")

        # Tabel transaksi
        table_card = tk.Frame(
            self.tab_transaksi,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
        )
        table_card.pack(fill="both", expand=True, pady=(6, 0))

        columns = (
            "no_nota",
            "tgl_selesai",
            "pelanggan",
            "layanan",
            "kategori",
            "jumlah",
            "harga_satuan",
            "subtotal",
            "keterangan",
        )
        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            style="Pink.Treeview",
            selectmode="browse",
        )

        headers = {
            "no_nota": ("No. Nota", 72, "center"),
            "tgl_selesai": ("Tgl. Selesai", 100, "center"),
            "pelanggan": ("Pelanggan", 135, "w"),
            "layanan": ("Layanan", 130, "w"),
            "kategori": ("Kategori", 78, "center"),
            "jumlah": ("Jumlah", 105, "center"),
            "harga_satuan": ("Harga Satuan", 105, "e"),
            "subtotal": ("Subtotal (OOP)", 115, "e"),
            "keterangan": ("Keterangan Biaya", 175, "w"),
        }
        for col, (text, width, anchor) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, minwidth=65, anchor=anchor)

        self.tree.tag_configure("even", background=self.ROW_EVEN)
        self.tree.tag_configure("odd", background=self.ROW_ODD)

        vsb = ttk.Scrollbar(
            table_card, orient="vertical", command=self.tree.yview, style="Pink.Vertical.TScrollbar"
        )
        hsb = ttk.Scrollbar(
            table_card, orient="horizontal", command=self.tree.xview, style="Pink.Horizontal.TScrollbar"
        )
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_card.rowconfigure(0, weight=1)
        table_card.columnconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", self._on_baris_transaksi_dipilih)

    # ------------------------------------------------------------------
    # TAB 2: DATA PELANGGAN
    # ------------------------------------------------------------------
    def _bangun_tab_pelanggan(self) -> None:
        outer = tk.Frame(self.tab_pelanggan, bg=self.BG_MAIN, pady=10)
        outer.pack(fill="both", expand=True)

        card_form = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=18,
            pady=14,
        )
        card_form.pack(fill="x")

        form_kiri = tk.Frame(card_form, bg=self.BG_CARD)
        form_kiri.pack(side="left", fill="both", expand=True)

        tk.Label(
            form_kiri,
            text="Kelola Data Pelanggan",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        label_opts = self._label_opts()
        entry_opts = self._entry_opts()

        tk.Label(form_kiri, text="ID Pelanggan (maks. 5)", **label_opts).grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=4
        )
        self.entry_plg_id = tk.Entry(form_kiri, textvariable=self.var_plg_id, width=18, **entry_opts)
        self.entry_plg_id.grid(row=1, column=1, sticky="w", padx=(0, 26), pady=4, ipady=4)

        tk.Label(form_kiri, text="Nama Pelanggan", **label_opts).grid(
            row=1, column=2, sticky="w", padx=(0, 10), pady=4
        )
        self.entry_plg_nama = tk.Entry(form_kiri, textvariable=self.var_plg_nama, width=38, **entry_opts)
        self.entry_plg_nama.grid(row=1, column=3, sticky="ew", pady=4, ipady=4)
        form_kiri.columnconfigure(3, weight=1)

        btn_bar = tk.Frame(form_kiri, bg=self.BG_CARD)
        btn_bar.grid(row=2, column=0, columnspan=4, sticky="w", pady=(12, 0))

        self._buat_tombol(
            btn_bar, "Tambah", self.aksi_tambah_pelanggan, self.BTN_TAMBAH_BG, self.BTN_TAMBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Ubah", self.aksi_ubah_pelanggan, self.BTN_UBAH_BG, self.BTN_UBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Hapus", self.aksi_hapus_pelanggan, self.BTN_HAPUS_BG, self.BTN_HAPUS_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar,
            "Reset",
            self.reset_form_pelanggan,
            self.BTN_RESET_BG,
            self.BTN_RESET_HOVER,
            fg=self.BTN_RESET_FG,
            width=12,
        ).pack(side="left")

        # Panel kanan: Ilustrasi pelanggan Laundry DF 2 (opsional, aman jika file tidak ada)
        self._img_pelanggan = _muat_gambar_asset("ikon_pelanggan.png")
        if self._img_pelanggan is not None:
            panel_plg = tk.Frame(
                card_form,
                bg=self.BG_MAIN,
                highlightbackground="#FCE4EC",
                highlightcolor="#FCE4EC",
                highlightthickness=1,
                padx=14,
                pady=8,
            )
            panel_plg.pack(side="right", fill="y", padx=(18, 0))
            tk.Label(
                panel_plg,
                image=self._img_pelanggan,
                bg=self.BG_MAIN,
                bd=0,
            ).pack()
            tk.Label(
                panel_plg,
                text="Data Pelanggan",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
            ).pack(pady=(4, 0))
            tk.Label(
                panel_plg,
                text="Laundry DF 2",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            ).pack()

        toolbar = tk.Frame(outer, bg=self.BG_MAIN, pady=8)
        toolbar.pack(fill="x")
        tk.Label(
            toolbar,
            text="Daftar Pelanggan Terdaftar",
            bg=self.BG_MAIN,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        search_box = tk.Frame(toolbar, bg=self.BG_MAIN)
        search_box.pack(side="right")
        tk.Entry(search_box, textvariable=self.var_plg_cari, width=22, **entry_opts).pack(
            side="left", ipady=3, padx=(0, 6)
        )
        self.var_plg_cari.trace_add("write", lambda *_: self._render_tabel_pelanggan())

        table_card = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
        )
        table_card.pack(fill="both", expand=True)

        self.tree_pelanggan = ttk.Treeview(
            table_card,
            columns=("id_pelanggan", "nama_pelanggan"),
            show="headings",
            style="Pink.Treeview",
            selectmode="browse",
        )
        self.tree_pelanggan.heading("id_pelanggan", text="ID Pelanggan")
        self.tree_pelanggan.heading("nama_pelanggan", text="Nama Pelanggan")
        self.tree_pelanggan.column("id_pelanggan", width=160, anchor="center")
        self.tree_pelanggan.column("nama_pelanggan", width=480, anchor="w")
        self.tree_pelanggan.tag_configure("even", background=self.ROW_EVEN)
        self.tree_pelanggan.tag_configure("odd", background=self.ROW_ODD)

        vsb = ttk.Scrollbar(
            table_card,
            orient="vertical",
            command=self.tree_pelanggan.yview,
            style="Pink.Vertical.TScrollbar",
        )
        self.tree_pelanggan.configure(yscrollcommand=vsb.set)
        self.tree_pelanggan.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        table_card.rowconfigure(0, weight=1)
        table_card.columnconfigure(0, weight=1)
        self.tree_pelanggan.bind("<<TreeviewSelect>>", self._on_baris_pelanggan_dipilih)

    # ------------------------------------------------------------------
    # TAB 3: KATALOG LAYANAN
    # ------------------------------------------------------------------
    def _bangun_tab_layanan(self) -> None:
        outer = tk.Frame(self.tab_layanan, bg=self.BG_MAIN, pady=10)
        outer.pack(fill="both", expand=True)

        card_form = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=18,
            pady=14,
        )
        card_form.pack(fill="x")

        form_kiri = tk.Frame(card_form, bg=self.BG_CARD)
        form_kiri.pack(side="left", fill="both", expand=True)

        tk.Label(
            form_kiri,
            text="Kelola Katalog Layanan & Harga Satuan",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        label_opts = self._label_opts()
        entry_opts = self._entry_opts()

        tk.Label(form_kiri, text="ID Layanan (maks. 5)", **label_opts).grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=4
        )
        tk.Entry(form_kiri, textvariable=self.var_lyn_id, width=20, **entry_opts).grid(
            row=1, column=1, sticky="ew", padx=(0, 24), pady=4, ipady=4
        )

        tk.Label(form_kiri, text="Nama Layanan", **label_opts).grid(
            row=1, column=2, sticky="w", padx=(0, 10), pady=4
        )
        tk.Entry(form_kiri, textvariable=self.var_lyn_nama, width=28, **entry_opts).grid(
            row=1, column=3, sticky="ew", pady=4, ipady=4
        )

        tk.Label(form_kiri, text="Harga Satuan (Rp)", **label_opts).grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=4
        )
        tk.Entry(form_kiri, textvariable=self.var_lyn_harga, width=20, **entry_opts).grid(
            row=2, column=1, sticky="ew", padx=(0, 24), pady=4, ipady=4
        )

        tk.Label(form_kiri, text="Satuan (kg/karpet/selimut/dll)", **label_opts).grid(
            row=2, column=2, sticky="w", padx=(0, 10), pady=4
        )
        tk.Entry(form_kiri, textvariable=self.var_lyn_satuan, width=28, **entry_opts).grid(
            row=2, column=3, sticky="ew", pady=4, ipady=4
        )

        form_kiri.columnconfigure(1, weight=1)
        form_kiri.columnconfigure(3, weight=1)

        btn_bar = tk.Frame(form_kiri, bg=self.BG_CARD)
        btn_bar.grid(row=3, column=0, columnspan=4, sticky="w", pady=(12, 0))

        self._buat_tombol(
            btn_bar, "Tambah", self.aksi_tambah_layanan, self.BTN_TAMBAH_BG, self.BTN_TAMBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Ubah", self.aksi_ubah_layanan, self.BTN_UBAH_BG, self.BTN_UBAH_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar, "Hapus", self.aksi_hapus_layanan, self.BTN_HAPUS_BG, self.BTN_HAPUS_HOVER, width=12
        ).pack(side="left", padx=(0, 8))
        self._buat_tombol(
            btn_bar,
            "Reset",
            self.reset_form_layanan,
            self.BTN_RESET_BG,
            self.BTN_RESET_HOVER,
            fg=self.BTN_RESET_FG,
            width=12,
        ).pack(side="left", padx=(0, 12))

        tk.Label(
            btn_bar,
            text="Tip: Satuan 'kg' = LayananKiloan (diskon 10% >= 10 kg).",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 8, "italic"),
        ).pack(side="left")

        # Panel kanan: Produk botol deterjen Laundry DF 2 (opsional, aman jika file tidak ada)
        self._img_botol = _muat_gambar_asset("botol_df2.png")
        if self._img_botol is not None:
            panel_botol = tk.Frame(
                card_form,
                bg=self.BG_MAIN,
                highlightbackground="#FCE4EC",
                highlightcolor="#FCE4EC",
                highlightthickness=1,
                padx=16,
                pady=8,
            )
            panel_botol.pack(side="right", fill="y", padx=(18, 0))
            tk.Label(
                panel_botol,
                image=self._img_botol,
                bg=self.BG_MAIN,
                bd=0,
            ).pack()
            tk.Label(
                panel_botol,
                text="Laundry DF 2",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
            ).pack(pady=(4, 0))
            tk.Label(
                panel_botol,
                text="Bersih & Wangi",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            ).pack()

        table_card = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
        )
        table_card.pack(fill="both", expand=True, pady=(10, 0))

        self.tree_layanan = ttk.Treeview(
            table_card,
            columns=("id_layanan", "nama_layanan", "kategori", "harga_satuan", "satuan"),
            show="headings",
            style="Pink.Treeview",
            selectmode="browse",
        )
        headers_lyn = {
            "id_layanan": ("ID Layanan", 110, "center"),
            "nama_layanan": ("Nama Layanan", 240, "w"),
            "kategori": ("Kategori OOP", 140, "center"),
            "harga_satuan": ("Harga Satuan", 160, "e"),
            "satuan": ("Satuan", 140, "center"),
        }
        for col, (text, width, anchor) in headers_lyn.items():
            self.tree_layanan.heading(col, text=text)
            self.tree_layanan.column(col, width=width, anchor=anchor)

        self.tree_layanan.tag_configure("even", background=self.ROW_EVEN)
        self.tree_layanan.tag_configure("odd", background=self.ROW_ODD)

        vsb = ttk.Scrollbar(
            table_card,
            orient="vertical",
            command=self.tree_layanan.yview,
            style="Pink.Vertical.TScrollbar",
        )
        self.tree_layanan.configure(yscrollcommand=vsb.set)
        self.tree_layanan.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        table_card.rowconfigure(0, weight=1)
        table_card.columnconfigure(0, weight=1)
        self.tree_layanan.bind("<<TreeviewSelect>>", self._on_baris_layanan_dipilih)

    # ------------------------------------------------------------------
    # TAB 4: LAPORAN SQL (VIEW & SUBQUERY)
    # ------------------------------------------------------------------
    def _bangun_tab_laporan(self) -> None:
        outer = tk.Frame(self.tab_laporan, bg=self.BG_MAIN, pady=10)
        outer.pack(fill="both", expand=True)

        card_top = tk.Frame(
            outer,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=18,
            pady=12,
        )
        card_top.pack(fill="x", pady=(0, 10))

        top_kiri = tk.Frame(card_top, bg=self.BG_CARD)
        top_kiri.pack(side="left", fill="both", expand=True)

        tk.Label(
            top_kiri,
            text="Laporan SQL (v_total_bayar_pelanggan & Subquery Nota di Atas Rata-Rata)",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        tk.Label(
            top_kiri,
            text=(
                "Ringkasan total bayar per pelanggan dari SQL View serta daftar "
                "transaksi yang melebihi nilai rata-rata nota."
            ),
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 9),
            wraplength=580,
            justify="left",
        ).pack(anchor="w", pady=(4, 10))

        bar_aksi = tk.Frame(top_kiri, bg=self.BG_CARD)
        bar_aksi.pack(fill="x")

        self._buat_tombol(
            bar_aksi,
            "Segarkan Laporan",
            self._muat_laporan_sql,
            self.BTN_UBAH_BG,
            self.BTN_TAMBAH_HOVER,
            width=18,
        ).pack(side="left", padx=(0, 14))

        tk.Label(
            bar_aksi,
            textvariable=self.var_laporan_rata,
            bg=self.BG_CARD,
            fg=self.HEADER_PINK,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        # Panel kanan: Ilustrasi buku laporan Laundry DF 2 (opsional, aman jika file tidak ada)
        self._img_buku = _muat_gambar_asset("buku_laporan.png")
        if self._img_buku is not None:
            panel_buku = tk.Frame(
                card_top,
                bg=self.BG_MAIN,
                highlightbackground="#FCE4EC",
                highlightcolor="#FCE4EC",
                highlightthickness=1,
                padx=16,
                pady=8,
            )
            panel_buku.pack(side="right", fill="y", padx=(18, 0))
            tk.Label(
                panel_buku,
                image=self._img_buku,
                bg=self.BG_MAIN,
                bd=0,
            ).pack()
            tk.Label(
                panel_buku,
                text="Buku Laporan",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 9, "bold"),
            ).pack(pady=(4, 0))
            tk.Label(
                panel_buku,
                text="Laundry DF 2",
                bg=self.BG_MAIN,
                fg=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            ).pack()

        split = tk.Frame(outer, bg=self.BG_MAIN)
        split.pack(fill="both", expand=True)
        split.columnconfigure(0, weight=1)
        split.columnconfigure(1, weight=1)
        split.rowconfigure(0, weight=1)

        # Panel kiri: VIEW v_total_bayar_pelanggan
        kiri = tk.Frame(
            split,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        tk.Label(
            kiri,
            text="Total Bayar per Pelanggan (SQL VIEW)",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        kiri_tbl = tk.Frame(kiri, bg=self.BG_CARD)
        kiri_tbl.pack(fill="both", expand=True)

        self.tree_laporan_plg = ttk.Treeview(
            kiri_tbl,
            columns=("id", "nama", "jml", "total"),
            show="headings",
            style="Pink.Treeview",
        )
        for col, (txt, w, anc) in {
            "id": ("ID", 60, "center"),
            "nama": ("Nama Pelanggan", 170, "w"),
            "jml": ("Jml. Nota", 80, "center"),
            "total": ("Total Bayar (DB)", 135, "e"),
        }.items():
            self.tree_laporan_plg.heading(col, text=txt)
            self.tree_laporan_plg.column(col, width=w, anchor=anc)
        self.tree_laporan_plg.tag_configure("even", background=self.ROW_EVEN)
        self.tree_laporan_plg.tag_configure("odd", background=self.ROW_ODD)

        vsb_kiri = ttk.Scrollbar(
            kiri_tbl,
            orient="vertical",
            command=self.tree_laporan_plg.yview,
            style="Pink.Vertical.TScrollbar",
        )
        self.tree_laporan_plg.configure(yscrollcommand=vsb_kiri.set)
        self.tree_laporan_plg.grid(row=0, column=0, sticky="nsew")
        vsb_kiri.grid(row=0, column=1, sticky="ns")
        kiri_tbl.rowconfigure(0, weight=1)
        kiri_tbl.columnconfigure(0, weight=1)

        # Panel kanan: Subquery Nota di Atas Rata-Rata
        kanan = tk.Frame(
            split,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_PINK,
            highlightcolor=self.BORDER_PINK,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        kanan_hdr = tk.Frame(kanan, bg=self.BG_CARD)
        kanan_hdr.pack(fill="x", pady=(0, 6))
        tk.Label(
            kanan_hdr,
            text="Nota di Atas Rata-Rata (Subquery)",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Label(
            kanan_hdr,
            textvariable=self.var_laporan_rata,
            bg=self.BG_CARD,
            fg=self.HEADER_PINK,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="right")

        kanan_tbl = tk.Frame(kanan, bg=self.BG_CARD)
        kanan_tbl.pack(fill="both", expand=True)

        self.tree_laporan_avg = ttk.Treeview(
            kanan_tbl,
            columns=("no_nota", "tgl", "pelanggan", "total"),
            show="headings",
            style="Pink.Treeview",
        )
        for col, (txt, w, anc) in {
            "no_nota": ("No. Nota", 75, "center"),
            "tgl": ("Tgl. Selesai", 105, "center"),
            "pelanggan": ("Pelanggan", 150, "w"),
            "total": ("Total Harga", 125, "e"),
        }.items():
            self.tree_laporan_avg.heading(col, text=txt)
            self.tree_laporan_avg.column(col, width=w, anchor=anc)
        self.tree_laporan_avg.tag_configure("even", background=self.ROW_EVEN)
        self.tree_laporan_avg.tag_configure("odd", background=self.ROW_ODD)

        vsb_kanan = ttk.Scrollbar(
            kanan_tbl,
            orient="vertical",
            command=self.tree_laporan_avg.yview,
            style="Pink.Vertical.TScrollbar",
        )
        self.tree_laporan_avg.configure(yscrollcommand=vsb_kanan.set)
        self.tree_laporan_avg.grid(row=0, column=0, sticky="nsew")
        vsb_kanan.grid(row=0, column=1, sticky="ns")
        kanan_tbl.rowconfigure(0, weight=1)
        kanan_tbl.columnconfigure(0, weight=1)

    # ------------------------------------------------------------------
    # PEMUATAN DATA & SINKRONISASI ANTAR TAB
    # ------------------------------------------------------------------
    def _muat_semua_data(self) -> None:
        self._muat_data_referensi()
        self._muat_data_transaksi(self.var_cari.get())
        self._muat_laporan_sql()

    def _on_tab_changed(self, _event) -> None:
        self._perbarui_highlight_kpi()
        aktif = self.notebook.select()
        if aktif == str(self.tab_laporan):
            self._muat_laporan_sql()
        elif aktif == str(self.tab_dashboard):
            self._perbarui_dashboard()

    def _muat_data_referensi(self) -> None:
        try:
            self.daftar_pelanggan = self.db.get_all_pelanggan()
            self.daftar_layanan = self.db.get_all_layanan()
        except DatabaseOperationError as exc:
            messagebox.showerror("Error Database", str(exc))
            return

        # ComboBox Transaksi
        self.map_pelanggan.clear()
        label_pelanggan = []
        for p in self.daftar_pelanggan:
            label = f"{p['id_pelanggan']} - {p['nama_pelanggan']}"
            self.map_pelanggan[label] = p
            label_pelanggan.append(label)
        self.combo_pelanggan["values"] = label_pelanggan

        self.map_layanan.clear()
        label_layanan = []
        for l in self.daftar_layanan:
            harga_txt = format_rupiah(l["harga_satuan"])
            label = f"{l['id_layanan']} - {l['nama_layanan']} ({harga_txt}/{l['satuan']})"
            self.map_layanan[label] = l
            label_layanan.append(label)
        self.combo_layanan["values"] = label_layanan

        # Update KPI jumlah master data
        self.var_kpi_pelanggan.set(str(len(self.daftar_pelanggan)))
        self.var_kpi_layanan.set(str(len(self.daftar_layanan)))

        self._render_tabel_pelanggan()
        self._render_tabel_layanan()

    def _render_tabel_pelanggan(self) -> None:
        for item_id in self.tree_pelanggan.get_children():
            self.tree_pelanggan.delete(item_id)

        keyword = self.var_plg_cari.get().strip().lower()
        idx_tampil = 0
        for p in self.daftar_pelanggan:
            if keyword and keyword not in p["id_pelanggan"].lower() and keyword not in p["nama_pelanggan"].lower():
                continue
            tag = "even" if idx_tampil % 2 == 0 else "odd"
            self.tree_pelanggan.insert(
                "",
                "end",
                iid=p["id_pelanggan"],
                values=(p["id_pelanggan"], p["nama_pelanggan"]),
                tags=(tag,),
            )
            idx_tampil += 1

    def _render_tabel_layanan(self) -> None:
        for item_id in self.tree_layanan.get_children():
            self.tree_layanan.delete(item_id)

        for idx, l in enumerate(self.daftar_layanan):
            tag = "even" if idx % 2 == 0 else "odd"
            kategori = "Kiloan" if str(l["satuan"]).strip().lower() == "kg" else "Satuan"
            self.tree_layanan.insert(
                "",
                "end",
                iid=l["id_layanan"],
                values=(
                    l["id_layanan"],
                    l["nama_layanan"],
                    kategori,
                    format_rupiah(l["harga_satuan"]),
                    l["satuan"],
                ),
                tags=(tag,),
            )

    def _muat_data_transaksi(self, kata_kunci: str = "") -> None:
        try:
            self.daftar_transaksi = self.db.get_semua_transaksi(kata_kunci=kata_kunci)
        except DatabaseOperationError as exc:
            messagebox.showerror("Error Database", str(exc))
            return

        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        total_pendapatan = 0
        for idx, obj in enumerate(self.daftar_transaksi):
            tag = "even" if idx % 2 == 0 else "odd"
            subtotal = obj.hitung_subtotal()
            total_pendapatan += subtotal

            self.tree.insert(
                "",
                "end",
                iid=str(obj.no_nota),
                values=(
                    obj.no_nota,
                    obj.tgl_selesai,
                    f"{obj.nama_pelanggan} ({obj.id_pelanggan})",
                    obj.nama_layanan,
                    obj.get_kategori(),
                    f"{obj.jumlah:g} {obj.satuan}",
                    format_rupiah(obj.harga_satuan),
                    format_rupiah(subtotal),
                    obj.get_keterangan_biaya(),
                ),
                tags=(tag,),
            )

        self.var_ringkasan_tabel.set(
            f"Total Nota: {len(self.daftar_transaksi)}  ·  "
            f"Total Pendapatan (OOP): {format_rupiah(total_pendapatan)}"
        )

        # KPI & grafik Dashboard selalu mencerminkan seluruh data tanpa filter pencarian
        if not kata_kunci.strip():
            self.var_kpi_nota.set(str(len(self.daftar_transaksi)))
            self.var_kpi_pendapatan.set(format_rupiah(total_pendapatan))
            self._data_dashboard = list(self.daftar_transaksi)
        else:
            try:
                semua = self.db.get_semua_transaksi()
                self.var_kpi_nota.set(str(len(semua)))
                self.var_kpi_pendapatan.set(format_rupiah(sum(x.hitung_subtotal() for x in semua)))
                self._data_dashboard = list(semua)
            except DatabaseOperationError:
                pass
        self._perbarui_dashboard()

    def _muat_laporan_sql(self) -> None:
        try:
            laporan_plg = self.db.get_laporan_total_bayar()
            rata_rata, laporan_avg = self.db.get_nota_di_atas_rata_rata()
        except DatabaseOperationError as exc:
            messagebox.showerror("Error Database", str(exc))
            return

        for item_id in self.tree_laporan_plg.get_children():
            self.tree_laporan_plg.delete(item_id)
        for idx, row in enumerate(laporan_plg):
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree_laporan_plg.insert(
                "",
                "end",
                values=(
                    row["id_pelanggan"],
                    row["nama_pelanggan"],
                    row["jumlah_nota"],
                    format_rupiah(row["total_bayar"]),
                ),
                tags=(tag,),
            )

        for item_id in self.tree_laporan_avg.get_children():
            self.tree_laporan_avg.delete(item_id)
        for idx, row in enumerate(laporan_avg):
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree_laporan_avg.insert(
                "",
                "end",
                values=(
                    row["no_nota"],
                    row["tgl_selesai"],
                    row["nama_pelanggan"],
                    format_rupiah(row["total_harga"]),
                ),
                tags=(tag,),
            )
        self.var_laporan_rata.set(f"Rata-rata: {format_rupiah(rata_rata)}")

    def _tampilkan_semua_transaksi(self) -> None:
        self.var_cari.set("")
        self._muat_data_transaksi()

    # ------------------------------------------------------------------
    # HELPER TAB 1 (TRANSAKSI NOTA)
    # ------------------------------------------------------------------
    def _bangun_objek_dari_form(self) -> ItemLayanan:
        pelanggan_key = self.var_pelanggan.get().strip()
        layanan_key = self.var_layanan.get().strip()

        if not pelanggan_key or pelanggan_key not in self.map_pelanggan:
            raise LaundryValidationError("Silakan pilih Pelanggan dari daftar.", field="Pelanggan")
        if not layanan_key or layanan_key not in self.map_layanan:
            raise LaundryValidationError("Silakan pilih Layanan dari daftar.", field="Layanan")

        pelanggan = self.map_pelanggan[pelanggan_key]
        layanan = self.map_layanan[layanan_key]

        return buat_objek_transaksi(
            no_nota=self.var_no_nota.get(),
            tgl_selesai=self.var_tgl_selesai.get(),
            id_pelanggan=pelanggan["id_pelanggan"],
            nama_pelanggan=pelanggan["nama_pelanggan"],
            id_layanan=layanan["id_layanan"],
            nama_layanan=layanan["nama_layanan"],
            harga_satuan=layanan["harga_satuan"],
            satuan=layanan["satuan"],
            jumlah=self.var_jumlah.get(),
        )

    def _update_preview_subtotal(self) -> None:
        layanan_key = self.var_layanan.get().strip()
        jumlah_str = self.var_jumlah.get().strip()

        if not layanan_key or layanan_key not in self.map_layanan:
            self.var_preview_subtotal.set("Rp0")
            self.var_preview_keterangan.set("Pilih layanan & masukkan jumlah")
            return

        layanan = self.map_layanan[layanan_key]
        if not jumlah_str:
            self.var_preview_subtotal.set("Rp0")
            self.var_preview_keterangan.set(
                f"Harga: {format_rupiah(layanan['harga_satuan'])}/{layanan['satuan']}  ·  Masukkan jumlah"
            )
            return

        try:
            obj_temp = buat_objek_transaksi(
                no_nota=1,
                tgl_selesai=date.today().strftime("%Y-%m-%d"),
                id_pelanggan="P01",
                nama_pelanggan="Preview",
                id_layanan=layanan["id_layanan"],
                nama_layanan=layanan["nama_layanan"],
                harga_satuan=layanan["harga_satuan"],
                satuan=layanan["satuan"],
                jumlah=jumlah_str,
            )
        except LaundryValidationError as exc:
            self.var_preview_subtotal.set("-")
            self.var_preview_keterangan.set(exc.message)
        else:
            self.var_preview_subtotal.set(format_rupiah(obj_temp.hitung_subtotal()))
            self.var_preview_keterangan.set(
                f"{obj_temp.get_kategori()}  ·  "
                f"{format_rupiah(obj_temp.harga_satuan)}/{obj_temp.satuan}  ·  "
                f"{obj_temp.get_keterangan_biaya()}"
            )

    def _on_baris_transaksi_dipilih(self, _event) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        no_nota_dipilih = int(selected[0])
        obj = next((item for item in self.daftar_transaksi if item.no_nota == no_nota_dipilih), None)
        if obj is None:
            return

        self.var_no_nota.set(str(obj.no_nota))
        self.var_tgl_selesai.set(obj.tgl_selesai)
        self.var_jumlah.set(f"{obj.jumlah:g}")
        self._id_layanan_lama = obj.id_layanan

        for label, p in self.map_pelanggan.items():
            if p["id_pelanggan"] == obj.id_pelanggan:
                self.var_pelanggan.set(label)
                break
        for label, l in self.map_layanan.items():
            if l["id_layanan"] == obj.id_layanan:
                self.var_layanan.set(label)
                break

    def reset_form(self) -> None:
        self.var_tgl_selesai.set(date.today().strftime("%Y-%m-%d"))
        self.var_pelanggan.set("")
        self.var_layanan.set("")
        self.var_jumlah.set("")
        self._id_layanan_lama = None

        selected = self.tree.selection()
        if selected:
            self.tree.selection_remove(*selected)

        try:
            self.var_no_nota.set(str(self.db.get_nomor_nota_berikutnya()))
        except DatabaseOperationError:
            self.var_no_nota.set("")

    # ------------------------------------------------------------------
    # CRUD TAB 1: TRANSAKSI NOTA (try - except - else - finally)
    # ------------------------------------------------------------------
    def aksi_tambah(self) -> None:
        self.config(cursor="watch")
        obj_transaksi = None
        try:
            obj_transaksi = self._bangun_objek_dari_form()
            self.db.tambah_transaksi(obj_transaksi)
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Input", str(exc))
        except ValueError as exc:
            messagebox.showwarning("Format Tidak Valid", f"Periksa kembali format input angka: {exc}")
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        except Exception as exc:
            messagebox.showerror("Kesalahan Tak Terduga", f"Terjadi kesalahan: {exc}")
        else:
            messagebox.showinfo(
                "Transaksi Berhasil Disimpan",
                f"Data berhasil ditambahkan ke database!\n\n{obj_transaksi}",
            )
            self._muat_data_transaksi(self.var_cari.get())
            self._muat_laporan_sql()
            self.reset_form()
        finally:
            self.config(cursor="")

    def aksi_ubah(self) -> None:
        self.config(cursor="watch")
        obj_transaksi = None
        try:
            obj_transaksi = self._bangun_objek_dari_form()
            self.db.ubah_transaksi(obj_transaksi, id_layanan_lama=self._id_layanan_lama)
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Input", str(exc))
        except ValueError as exc:
            messagebox.showwarning("Format Tidak Valid", f"Periksa kembali format input angka: {exc}")
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        except Exception as exc:
            messagebox.showerror("Kesalahan Tak Terduga", f"Terjadi kesalahan: {exc}")
        else:
            messagebox.showinfo(
                "Transaksi Berhasil Diubah",
                f"Perubahan berhasil disimpan ke database!\n\n{obj_transaksi}",
            )
            self._muat_data_transaksi(self.var_cari.get())
            self._muat_laporan_sql()
            self.reset_form()
        finally:
            self.config(cursor="")

    def aksi_hapus(self) -> None:
        self.config(cursor="watch")
        no_nota = None
        dibatalkan = False
        try:
            no_nota_teks = self.var_no_nota.get().strip()
            if not no_nota_teks:
                raise LaundryValidationError(
                    "Pilih baris pada tabel atau isi Nomor Nota yang akan dihapus.",
                    field="No. Nota",
                )
            no_nota = int(no_nota_teks)
            if no_nota <= 0:
                raise LaundryValidationError(
                    "Nomor Nota harus bilangan bulat lebih besar dari 0.",
                    field="No. Nota",
                )

            if not messagebox.askyesno(
                "Konfirmasi Hapus",
                f"Apakah Anda yakin ingin menghapus transaksi Nota #{no_nota}?\n"
                "Detail layanan pada nota ini juga akan terhapus otomatis.",
            ):
                dibatalkan = True
                return

            self.db.hapus_transaksi(no_nota)
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Hapus", str(exc))
        except ValueError:
            messagebox.showwarning("Format Tidak Valid", "Nomor Nota harus berupa bilangan bulat positif.")
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        except Exception as exc:
            messagebox.showerror("Kesalahan Tak Terduga", f"Terjadi kesalahan: {exc}")
        else:
            if not dibatalkan:
                messagebox.showinfo(
                    "Transaksi Dihapus",
                    f"Transaksi Nota #{no_nota} berhasil dihapus dari database.",
                )
                self._muat_data_transaksi(self.var_cari.get())
                self._muat_laporan_sql()
                self.reset_form()
        finally:
            self.config(cursor="")

    # ------------------------------------------------------------------
    # CRUD TAB 2: DATA PELANGGAN (try - except - else - finally)
    # ------------------------------------------------------------------
    def _on_baris_pelanggan_dipilih(self, _event) -> None:
        selected = self.tree_pelanggan.selection()
        if not selected:
            return
        values = self.tree_pelanggan.item(selected[0], "values")
        if values:
            self.var_plg_id.set(values[0])
            self.var_plg_nama.set(values[1])

    def reset_form_pelanggan(self) -> None:
        self.var_plg_id.set("")
        self.var_plg_nama.set("")
        selected = self.tree_pelanggan.selection()
        if selected:
            self.tree_pelanggan.selection_remove(*selected)

    def aksi_tambah_pelanggan(self) -> None:
        self.config(cursor="watch")
        try:
            self.db.tambah_pelanggan(self.var_plg_id.get(), self.var_plg_nama.get())
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Pelanggan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            messagebox.showinfo("Berhasil", f"Pelanggan '{self.var_plg_nama.get().strip()}' berhasil ditambahkan.")
            self._muat_data_referensi()
            self._muat_laporan_sql()
            self.reset_form_pelanggan()
        finally:
            self.config(cursor="")

    def aksi_ubah_pelanggan(self) -> None:
        self.config(cursor="watch")
        try:
            self.db.ubah_pelanggan(self.var_plg_id.get(), self.var_plg_nama.get())
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Pelanggan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            messagebox.showinfo("Berhasil", "Data pelanggan berhasil diperbarui.")
            self._muat_data_referensi()
            self._muat_data_transaksi(self.var_cari.get())
            self._muat_laporan_sql()
            self.reset_form_pelanggan()
        finally:
            self.config(cursor="")

    def aksi_hapus_pelanggan(self) -> None:
        self.config(cursor="watch")
        dibatalkan = False
        pid = self.var_plg_id.get().strip()
        try:
            if not pid:
                raise LaundryValidationError("Pilih pelanggan dari tabel terlebih dahulu.", field="ID Pelanggan")
            if not messagebox.askyesno("Konfirmasi Hapus", f"Yakin ingin menghapus pelanggan '{pid}'?"):
                dibatalkan = True
                return
            self.db.hapus_pelanggan(pid)
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Pelanggan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            if not dibatalkan:
                messagebox.showinfo("Berhasil", f"Pelanggan '{pid}' berhasil dihapus.")
                self._muat_data_referensi()
                self._muat_laporan_sql()
                self.reset_form_pelanggan()
        finally:
            self.config(cursor="")

    # ------------------------------------------------------------------
    # CRUD TAB 3: KATALOG LAYANAN (try - except - else - finally)
    # ------------------------------------------------------------------
    def _on_baris_layanan_dipilih(self, _event) -> None:
        selected = self.tree_layanan.selection()
        if not selected:
            return
        lid = selected[0]
        row = next((x for x in self.daftar_layanan if x["id_layanan"] == lid), None)
        if row:
            self.var_lyn_id.set(row["id_layanan"])
            self.var_lyn_nama.set(row["nama_layanan"])
            self.var_lyn_harga.set(f"{int(round(row['harga_satuan']))}")
            self.var_lyn_satuan.set(row["satuan"])

    def reset_form_layanan(self) -> None:
        self.var_lyn_id.set("")
        self.var_lyn_nama.set("")
        self.var_lyn_harga.set("")
        self.var_lyn_satuan.set("")
        selected = self.tree_layanan.selection()
        if selected:
            self.tree_layanan.selection_remove(*selected)

    def aksi_tambah_layanan(self) -> None:
        self.config(cursor="watch")
        try:
            self.db.tambah_layanan(
                self.var_lyn_id.get(),
                self.var_lyn_nama.get(),
                self.var_lyn_harga.get(),
                self.var_lyn_satuan.get(),
            )
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Layanan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            messagebox.showinfo("Berhasil", f"Layanan '{self.var_lyn_nama.get().strip()}' berhasil ditambahkan.")
            self._muat_data_referensi()
            self.reset_form_layanan()
        finally:
            self.config(cursor="")

    def aksi_ubah_layanan(self) -> None:
        self.config(cursor="watch")
        try:
            self.db.ubah_layanan(
                self.var_lyn_id.get(),
                self.var_lyn_nama.get(),
                self.var_lyn_harga.get(),
                self.var_lyn_satuan.get(),
            )
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Layanan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            messagebox.showinfo("Berhasil", "Data layanan berhasil diperbarui.")
            self._muat_data_referensi()
            self._muat_data_transaksi(self.var_cari.get())
            self.reset_form_layanan()
        finally:
            self.config(cursor="")

    def aksi_hapus_layanan(self) -> None:
        self.config(cursor="watch")
        dibatalkan = False
        lid = self.var_lyn_id.get().strip()
        try:
            if not lid:
                raise LaundryValidationError("Pilih layanan dari tabel terlebih dahulu.", field="ID Layanan")
            if not messagebox.askyesno("Konfirmasi Hapus", f"Yakin ingin menghapus layanan '{lid}'?"):
                dibatalkan = True
                return
            self.db.hapus_layanan(lid)
        except LaundryValidationError as exc:
            messagebox.showwarning("Validasi Layanan", str(exc))
        except DatabaseOperationError as exc:
            messagebox.showerror("Kesalahan Database", str(exc))
        else:
            if not dibatalkan:
                messagebox.showinfo("Berhasil", f"Layanan '{lid}' berhasil dihapus.")
                self._muat_data_referensi()
                self.reset_form_layanan()
        finally:
            self.config(cursor="")


def main() -> None:
    _aktifkan_high_dpi()
    try:
        db_manager = DatabaseManager()
        db_manager.cek_koneksi()
    except DatabaseOperationError as exc:
        root_err = tk.Tk()
        root_err.withdraw()
        messagebox.showerror(
            "Database SQLite Gagal",
            f"{exc}\n\n"
            "Pastikan folder aplikasi memiliki izin tulis (write permission).",
        )
        root_err.destroy()
        return

    pesan_keluar = None
    while True:
        login_win = LoginWindow(pesan_logout=pesan_keluar)
        login_win.mainloop()
        if not login_win.user_terautentikasi:
            break

        app = AplikasiLaundryGUI(db_manager, user=login_win.user_terautentikasi)
        app.mainloop()
        if not app.is_logout:
            break
        pesan_keluar = "Anda telah keluar dari sistem. Silakan login kembali."


if __name__ == "__main__":
    main()