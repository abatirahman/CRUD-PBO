import customtkinter as ctk
from tkinter import messagebox
from database import get_connection
from models import Admin, Sejarah, MakananKhas, PakaianAdat, Kesenian, Tradisi

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bengkalis Kami - Ensiklopedia Budaya")
        self.geometry("900x600")

        self.user_admin = None
        self.kategori_map = {
            "Sejarah": Sejarah,
            "Makanan Khas": MakananKhas,
            "Pakaian Adat": PakaianAdat,
            "Kesenian": Kesenian,
            "Tradisi": Tradisi
        }

        self.setup_ui()
        self.muat_konten("Kesenian")

    def setup_ui(self):
        # 1. Sidebar Navigasi Kategori (Front End)
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        lbl_app = ctk.CTkLabel(self.sidebar, text="BENGKALIS KAMI", font=("Arial", 18, "bold"))
        lbl_app.pack(pady=20, padx=10)

        for kat in self.kategori_map.keys():
            btn = ctk.CTkButton(self.sidebar, text=kat, command=lambda k=kat: self.muat_konten(k))
            btn.pack(pady=5, padx=15, fill="x")

        # Tombol Login / Status Admin
        self.btn_auth = ctk.CTkButton(self.sidebar, text="Login Admin", fg_color="#E67E22", command=self.handle_auth)
        self.btn_auth.pack(side="bottom", pady=20, padx=15, fill="x")

        # 2. Kontainer Utama
        self.main_content = ctk.CTkFrame(self)
        self.main_content.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Header Area
        self.header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=5)

        self.lbl_judul_kategori = ctk.CTkLabel(self.header_frame, text="", font=("Arial", 20, "bold"))
        self.lbl_judul_kategori.pack(side="left")

        self.btn_tambah = ctk.CTkButton(self.header_frame, text="+ Tambah Data", fg_color="green", command=self.buka_form_tambah)

        # Scrollable Frame untuk Daftar Konten
        self.list_container = ctk.CTkScrollableFrame(self.main_content)
        self.list_container.pack(fill="both", expand=True, pady=10)

    def handle_auth(self):
        if self.user_admin:
            self.user_admin = None
            self.btn_auth.configure(text="Login Admin", fg_color="#E67E22")
            self.btn_tambah.pack_forget()
            messagebox.showinfo("Logout", "Berhasil keluar dari mode Admin.")
            self.muat_konten(self.kategori_aktif)
        else:
            self.buka_dialog_login()

    def buka_dialog_login(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Login Admin")
        dialog.geometry("300x250")
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Username:").pack(pady=(15, 2))
        e_user = ctk.CTkEntry(dialog)
        e_user.pack(padx=20, fill="x")

        ctk.CTkLabel(dialog, text="Password:").pack(pady=(10, 2))
        e_pass = ctk.CTkEntry(dialog, show="*")
        e_pass.pack(padx=20, fill="x")

        def proses_login():
            try:
                conn = get_connection()
                admin = Admin.login(conn, e_user.get(), e_pass.get())
                conn.close()
                if admin:
                    self.user_admin = admin
                    self.btn_auth.configure(text=f"Logout ({admin.nama_lengkap})", fg_color="#C0392B")
                    self.btn_tambah.pack(side="right")
                    dialog.destroy()
                    messagebox.showinfo("Sukses", f"Selamat datang, {admin.nama_lengkap}!")
                    self.muat_konten(self.kategori_aktif)
                else:
                    messagebox.showerror("Gagal", "Username atau Password salah!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(dialog, text="Masuk", command=proses_login).pack(pady=20)

    def muat_konten(self, kategori):
        self.kategori_aktif = kategori
        self.lbl_judul_kategori.configure(text=f"Kategori: {kategori}")

        for widget in self.list_container.winfo_children():
            widget.destroy()

        cls = self.kategori_map[kategori]
        try:
            conn = get_connection()
            daftar_objek = cls.ambil_semua(conn)
            conn.close()

            if not daftar_objek:
                ctk.CTkLabel(self.list_container, text="Belum ada data pada kategori ini.").pack(pady=20)
                return

            for item in daftar_objek:
                self.tampilkan_kartu_konten(item)
        except Exception as e:
            ctk.CTkLabel(self.list_container, text=f"Gagal memuat database: {e}").pack(pady=20)

    def tampilkan_kartu_konten(self, item):
        card = ctk.CTkFrame(self.list_container)
        card.pack(fill="x", pady=6, padx=5)

        lbl_j = ctk.CTkLabel(card, text=item.judul, font=("Arial", 15, "bold"))
        lbl_j.pack(anchor="w", padx=10, pady=(6, 2))

        # Atribut spesifik anak
        info_tambahan = ""
        if isinstance(item, Sejarah):
            info_tambahan = item.tampilkanLinimasa()
        elif isinstance(item, MakananKhas):
            info_tambahan = item.tampilkanResep()
        elif isinstance(item, PakaianAdat):
            info_tambahan = item.tampilkanMaknaSimbol()
        elif isinstance(item, Kesenian):
            info_tambahan = f"Jenis: {item.jenis_kesenian}"
        elif isinstance(item, Tradisi):
            info_tambahan = item.tampilkanJadwal()

        if info_tambahan:
            ctk.CTkLabel(card, text=info_tambahan, font=("Arial", 12, "italic"), text_color="#3498DB").pack(anchor="w", padx=10)

        lbl_d = ctk.CTkLabel(card, text=item.deskripsi, wraplength=600, justify="left")
        lbl_d.pack(anchor="w", padx=10, pady=4)

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=10, pady=5)

        # Tombol putar video jika objek merupakan Kesenian
        if isinstance(item, Kesenian) and item.path_video:
            ctk.CTkButton(
                btn_row, 
                text="Putar Video", 
                width=110, 
                command=lambda k=item: self.putar_video_item(k)
            ).pack(side="left", padx=(0, 10))

        # Opsi Admin: Update & Delete
        if self.user_admin:
            ctk.CTkButton(btn_row, text="Edit", width=70, fg_color="#D4AC0D", command=lambda obj=item: self.buka_form_edit(obj)).pack(side="right", padx=5)
            ctk.CTkButton(btn_row, text="Hapus", width=70, fg_color="#C0392B", command=lambda obj=item: self.hapus_konten(obj)).pack(side="right")

    def putar_video_item(self, kesenian_obj):
        success, pesan = kesenian_obj.putarVideo()
        if not success:
            messagebox.showwarning("Perhatian", pesan)

    def hapus_konten(self, obj):
        if messagebox.askyesno("Konfirmasi", f"Hapus '{obj.judul}'?"):
            try:
                conn = get_connection()
                obj.hapus(conn)
                conn.close()
                messagebox.showinfo("Berhasil", "Data berhasil dihapus.")
                self.muat_konten(self.kategori_aktif)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def buka_form_tambah(self):
        self.buka_form_dialog(mode="tambah")

    def buka_form_edit(self, obj):
        self.buka_form_dialog(mode="edit", target_obj=obj)

    def buka_form_dialog(self, mode="tambah", target_obj=None):
        form = ctk.CTkToplevel(self)
        form.title(f"{mode.capitalize()} {self.kategori_aktif}")
        form.geometry("380x420")
        form.grab_set()

        ctk.CTkLabel(form, text="Judul:").pack(anchor="w", padx=20, pady=(10, 0))
        e_judul = ctk.CTkEntry(form)
        e_judul.pack(fill="x", padx=20)

        ctk.CTkLabel(form, text="Deskripsi:").pack(anchor="w", padx=20, pady=(6, 0))
        e_desk = ctk.CTkEntry(form)
        e_desk.pack(fill="x", padx=20)

        ctk.CTkLabel(form, text="Path File Gambar:").pack(anchor="w", padx=20, pady=(6, 0))
        e_gbr = ctk.CTkEntry(form)
        e_gbr.pack(fill="x", padx=20)

        # Input dinamis sesuai atribut unik anak
        kat = self.kategori_aktif
        lbl_unik_text = {
            "Sejarah": "Tahun Peristiwa:",
            "Makanan Khas": "Bahan Utama:",
            "Pakaian Adat": "Daerah Asal:",
            "Kesenian": "Jenis Kesenian:",
            "Tradisi": "Waktu Pelaksanaan:"
        }[kat]

        ctk.CTkLabel(form, text=lbl_unik_text).pack(anchor="w", padx=20, pady=(6, 0))
        e_unik = ctk.CTkEntry(form)
        e_unik.pack(fill="x", padx=20)

        e_video = None
        if kat == "Kesenian":
            ctk.CTkLabel(form, text="Path Video Lokal (.mp4):").pack(anchor="w", padx=20, pady=(6, 0))
            e_video = ctk.CTkEntry(form)
            e_video.pack(fill="x", padx=20)

        # Isi value awal jika dalam mode edit
        if mode == "edit" and target_obj:
            e_judul.insert(0, target_obj.judul)
            e_desk.insert(0, target_obj.deskripsi)
            if target_obj.gambar: e_gbr.insert(0, target_obj.gambar)

            if isinstance(target_obj, Sejarah): e_unik.insert(0, str(target_obj.tahun_peristiwa))
            elif isinstance(target_obj, MakananKhas): e_unik.insert(0, target_obj.bahan_utama)
            elif isinstance(target_obj, PakaianAdat): e_unik.insert(0, target_obj.daerah_asal)
            elif isinstance(target_obj, Kesenian):
                e_unik.insert(0, target_obj.jenis_kesenian)
                if target_obj.path_video and e_video: e_video.insert(0, target_obj.path_video)
            elif isinstance(target_obj, Tradisi): e_unik.insert(0, target_obj.waktu_pelaksanaan)

        def simpan_aksi():
            jdl, dsk, gbr = e_judul.get(), e_desk.get(), e_gbr.get()
            val_unik = e_unik.get()

            try:
                conn = get_connection()
                cls = self.kategori_map[kat]

                if mode == "tambah":
                    if kat == "Sejarah":
                        obj = cls(judul=jdl, deskripsi=dsk, gambar=gbr, tahun_peristiwa=int(val_unik or 0))
                    elif kat == "Makanan Khas":
                        obj = cls(judul=jdl, deskripsi=dsk, gambar=gbr, bahan_utama=val_unik)
                    elif kat == "Pakaian Adat":
                        obj = cls(judul=jdl, deskripsi=dsk, gambar=gbr, daerah_asal=val_unik)
                    elif kat == "Kesenian":
                        obj = cls(judul=jdl, deskripsi=dsk, gambar=gbr, jenis_kesenian=val_unik, path_video=e_video.get())
                    elif kat == "Tradisi":
                        obj = cls(judul=jdl, deskripsi=dsk, gambar=gbr, waktu_pelaksanaan=val_unik)
                    obj.simpanKeDatabase(conn)
                else: # Mode Update
                    target_obj.judul = jdl
                    target_obj.deskripsi = dsk
                    target_obj.gambar = gbr
                    if kat == "Sejarah": target_obj.tahun_peristiwa = int(val_unik or 0)
                    elif kat == "Makanan Khas": target_obj.bahan_utama = val_unik
                    elif kat == "Pakaian Adat": target_obj.daerah_asal = val_unik
                    elif kat == "Kesenian":
                        target_obj.jenis_kesenian = val_unik
                        target_obj.path_video = e_video.get()
                    elif kat == "Tradisi": target_obj.waktu_pelaksanaan = val_unik
                    target_obj.updateKeDatabase(conn)

                conn.close()
                form.destroy()
                self.muat_konten(kat)
                messagebox.showinfo("Sukses", "Data berhasil disimpan!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(form, text="Simpan", command=simpan_aksi).pack(pady=15)

if __name__ == "__main__":
    app = App()
    app.mainloop()