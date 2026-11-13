import os
import flet as ft
from database import get_connection
from models import Admin, Sejarah, MakananKhas, PakaianAdat, Kesenian, Tradisi


def main(page: ft.Page):
    # Konfigurasi Jendela Desktop Native
    page.title = "Bengkalis Kami — Ensiklopedia Budaya Negeri Junjungan"
    page.window.width = 1180
    page.window.height = 750
    page.window.min_width = 920
    page.window.min_height = 620
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#FFFBEB"  # Latar Krem Gading hangat
    page.padding = 0

    state = {
        "admin": None,
        "kategori_aktif": "Beranda",
        "kata_kunci": ""
    }

    kategori_info = {
        "Sejarah": {
            "cls": Sejarah,
            "icon": ft.Icons.HISTORY_EDU,
            "color": "#047857",
            "gradient": ["#065F46", "#10B981"],
            "desc": "Jejak peristiwa dan situs bersejarah Kabupaten Bengkalis"
        },
        "Makanan Khas": {
            "cls": MakananKhas,
            "icon": ft.Icons.RESTAURANT_MENU,
            "color": "#D97706",
            "gradient": ["#B45309", "#F59E0B"],
            "desc": "Kuliner tradisional dan bahan khas Negeri Junjungan"
        },
        "Pakaian Adat": {
            "cls": PakaianAdat,
            "icon": ft.Icons.CHECKROOM,
            "color": "#7C3AED",
            "gradient": ["#5B21B6", "#8B5CF6"],
            "desc": "Busana Melayu dan makna simboliknya"
        },
        "Kesenian": {
            "cls": Kesenian,
            "icon": ft.Icons.THEATER_COMEDY,
            "color": "#DC2626",
            "gradient": ["#991B1B", "#EF4444"],
            "desc": "Seni tari, musik, dan pertunjukan budaya"
        },
        "Tradisi": {
            "cls": Tradisi,
            "icon": ft.Icons.CELEBRATION,
            "color": "#0284C7",
            "gradient": ["#075985", "#0EA5E9"],
            "desc": "Ritual adat dan perayaan masyarakat Bengkalis"
        },
    }

    def tampilkan_snackbar(pesan: str, warna="#065F46"):
        sb = ft.SnackBar(
            content=ft.Text(pesan, color="white", weight=ft.FontWeight.W_600),
            bgcolor=warna
        )
        page.show_dialog(sb)

    # ==========================================
    # DIALOG DETAIL KONTEN (FRONT END)
    # ==========================================
    def buka_detail_konten(item, kategori_nama="Budaya"):
        info_khusus = ""
        if isinstance(item, Sejarah):
            info_khusus = item.tampilkanLinimasa()
        elif isinstance(item, MakananKhas):
            info_khusus = item.tampilkanResep()
        elif isinstance(item, PakaianAdat):
            info_khusus = item.tampilkanMaknaSimbol()
        elif isinstance(item, Kesenian):
            info_khusus = f"Jenis Kesenian: {item.jenis_kesenian}"
        elif isinstance(item, Tradisi):
            info_khusus = item.tampilkanJadwal()

        kat_meta = kategori_info.get(kategori_nama, {
            "icon": ft.Icons.EXPLORE,
            "gradient": ["#065F46", "#10B981"]
        })

        if item.gambar and os.path.exists(item.gambar):
            media_widget = ft.Image(
                src=item.gambar,
                width=540,
                height=230,
                fit=ft.BoxFit.COVER,
                border_radius=12
            )
        else:
            media_widget = ft.Container(
                width=540,
                height=170,
                border_radius=12,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_LEFT,
                    end=ft.Alignment.BOTTOM_RIGHT,
                    colors=kat_meta["gradient"]
                ),
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=6,
                    controls=[
                        ft.Icon(kat_meta["icon"], size=52, color="white"),
                        ft.Text(kategori_nama.upper(), size=12, color="#FEF3C7", weight=ft.FontWeight.BOLD)
                    ]
                )
            )

        tombol_aksi = [
            ft.TextButton("Tutup", on_click=lambda e: page.pop_dialog())
        ]

        if isinstance(item, Kesenian) and item.path_video:
            def aksi_video(e):
                ok, msg = item.putarVideo()
                tampilkan_snackbar(msg, "#047857" if ok else "#DC2626")

            tombol_aksi.insert(
                0,
                ft.Button(
                    "Putar Video Offline",
                    icon=ft.Icons.PLAY_CIRCLE_FILL,
                    bgcolor="#DC2626",
                    color="white",
                    on_click=aksi_video
                )
            )

        dlg_detail = ft.AlertDialog(
            bgcolor="#FFFFFF",
            title=ft.Text(item.judul, weight=ft.FontWeight.BOLD, size=20, color="#064E3B"),
            content=ft.Container(
                width=540,
                content=ft.Column(
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                    controls=[
                        media_widget,
                        ft.Container(height=10),
                        ft.Container(
                            padding=12,
                            bgcolor="#FEF3C7",
                            border=ft.Border.all(1, "#F59E0B"),
                            border_radius=10,
                            content=ft.Row([
                                ft.Icon(ft.Icons.INFO_OUTLINE, color="#B45309", size=20),
                                ft.Text(info_khusus, color="#92400E", weight=ft.FontWeight.BOLD, expand=True)
                            ])
                        ),
                        ft.Container(height=10),
                        ft.Text(item.deskripsi, size=14, color="#334155"),
                    ]
                )
            ),
            actions=tombol_aksi,
        )
        page.show_dialog(dlg_detail)

    # ==========================================
    # DIALOG CRUD ADMIN (TAMBAH & EDIT)
    # ==========================================
    def buka_form_konten(kategori: str, mode="tambah", target_obj=None):
        tf_judul = ft.TextField(label="Judul Konten", value=target_obj.judul if target_obj else "")
        tf_desk = ft.TextField(
            label="Deskripsi Lengkap",
            multiline=True,
            min_lines=3,
            max_lines=5,
            value=target_obj.deskripsi if target_obj else ""
        )
        tf_gambar = ft.TextField(
            label="Path Gambar (misal: assets/images/zapin.jpg)",
            value=target_obj.gambar if (target_obj and target_obj.gambar) else ""
        )

        async def pilih_gambar(e):
            files = await ft.FilePicker().pick_files(allowed_extensions=["png", "jpg", "jpeg", "webp"])
            if files:
                tf_gambar.value = files[0].path
                tf_gambar.update()

        row_gambar = ft.Row([
            ft.Container(content=tf_gambar, expand=True),
            ft.IconButton(
                icon=ft.Icons.FOLDER_OPEN,
                icon_color="#047857",
                tooltip="Pilih File Gambar",
                on_click=pilih_gambar
            )
        ])

        label_unik = {
            "Sejarah": "Tahun Peristiwa (Angka)",
            "Makanan Khas": "Bahan Utama",
            "Pakaian Adat": "Daerah Asal",
            "Kesenian": "Jenis Kesenian",
            "Tradisi": "Waktu Pelaksanaan"
        }[kategori]

        val_awal_unik = ""
        if target_obj:
            if isinstance(target_obj, Sejarah):
                val_awal_unik = str(target_obj.tahun_peristiwa)
            elif isinstance(target_obj, MakananKhas):
                val_awal_unik = target_obj.bahan_utama
            elif isinstance(target_obj, PakaianAdat):
                val_awal_unik = target_obj.daerah_asal
            elif isinstance(target_obj, Kesenian):
                val_awal_unik = target_obj.jenis_kesenian
            elif isinstance(target_obj, Tradisi):
                val_awal_unik = target_obj.waktu_pelaksanaan

        tf_unik = ft.TextField(label=label_unik, value=val_awal_unik)
        form_controls = [tf_judul, tf_desk, row_gambar, tf_unik]

        tf_video = None
        if kategori == "Kesenian":
            tf_video = ft.TextField(
                label="Path Video Lokal (.mp4 / .mkv)",
                value=target_obj.path_video if (target_obj and target_obj.path_video) else ""
            )

            async def pilih_video(e):
                files = await ft.FilePicker().pick_files(allowed_extensions=["mp4", "mkv", "avi"])
                if files:
                    tf_video.value = files[0].path
                    tf_video.update()

            form_controls.append(
                ft.Row([
                    ft.Container(content=tf_video, expand=True),
                    ft.IconButton(
                        icon=ft.Icons.VIDEO_LIBRARY,
                        icon_color="#DC2626",
                        tooltip="Pilih File Video",
                        on_click=pilih_video
                    )
                ])
            )

        def simpan_data(e):
            if not tf_judul.value.strip():
                tampilkan_snackbar("Judul tidak boleh kosong!", "#DC2626")
                return
            try:
                conn = get_connection()
                cls = kategori_info[kategori]["cls"]

                if mode == "tambah":
                    if kategori == "Sejarah":
                        obj = cls(judul=tf_judul.value, deskripsi=tf_desk.value, gambar=tf_gambar.value, tahun_peristiwa=int(tf_unik.value or 0))
                    elif kategori == "Makanan Khas":
                        obj = cls(judul=tf_judul.value, deskripsi=tf_desk.value, gambar=tf_gambar.value, bahan_utama=tf_unik.value)
                    elif kategori == "Pakaian Adat":
                        obj = cls(judul=tf_judul.value, deskripsi=tf_desk.value, gambar=tf_gambar.value, daerah_asal=tf_unik.value)
                    elif kategori == "Kesenian":
                        obj = cls(judul=tf_judul.value, deskripsi=tf_desk.value, gambar=tf_gambar.value, jenis_kesenian=tf_unik.value, path_video=tf_video.value)
                    elif kategori == "Tradisi":
                        obj = cls(judul=tf_judul.value, deskripsi=tf_desk.value, gambar=tf_gambar.value, waktu_pelaksanaan=tf_unik.value)
                    obj.simpanKeDatabase(conn)
                else:
                    target_obj.judul = tf_judul.value
                    target_obj.deskripsi = tf_desk.value
                    target_obj.gambar = tf_gambar.value
                    if kategori == "Sejarah":
                        target_obj.tahun_peristiwa = int(tf_unik.value or 0)
                    elif kategori == "Makanan Khas":
                        target_obj.bahan_utama = tf_unik.value
                    elif kategori == "Pakaian Adat":
                        target_obj.daerah_asal = tf_unik.value
                    elif kategori == "Kesenian":
                        target_obj.jenis_kesenian = tf_unik.value
                        target_obj.path_video = tf_video.value
                    elif kategori == "Tradisi":
                        target_obj.waktu_pelaksanaan = tf_unik.value
                    target_obj.updateKeDatabase(conn)

                conn.close()
                page.pop_dialog()
                tampilkan_snackbar("Data berhasil disimpan ke MySQL!", "#047857")
                render_halaman()
            except Exception as ex:
                tampilkan_snackbar(f"Error: {ex}", "#DC2626")

        dlg_form = ft.AlertDialog(
            bgcolor="#FFFFFF",
            title=ft.Text(
                f"{'Tambah' if mode == 'tambah' else 'Edit'} Data {kategori}",
                color="#064E3B",
                weight=ft.FontWeight.BOLD
            ),
            content=ft.Container(width=460, content=ft.Column(tight=True, controls=form_controls)),
            actions=[
                ft.TextButton("Batal", on_click=lambda e: page.pop_dialog()),
                ft.Button("Simpan", bgcolor="#047857", color="white", on_click=simpan_data)
            ]
        )
        page.show_dialog(dlg_form)

    def konfirmasi_hapus(item):
        def eksekusi_hapus(e):
            try:
                conn = get_connection()
                item.hapus(conn)
                conn.close()
                page.pop_dialog()
                tampilkan_snackbar("Konten berhasil dihapus.", "#047857")
                render_halaman()
            except Exception as ex:
                tampilkan_snackbar(f"Gagal menghapus: {ex}", "#DC2626")

        dlg_hapus = ft.AlertDialog(
            bgcolor="#FFFFFF",
            title=ft.Text("Konfirmasi Hapus", color="#991B1B", weight=ft.FontWeight.BOLD),
            content=ft.Text(f"Yakin ingin menghapus '{item.judul}'?", color="#334155"),
            actions=[
                ft.TextButton("Batal", on_click=lambda e: page.pop_dialog()),
                ft.Button("Hapus", bgcolor="#DC2626", color="white", on_click=eksekusi_hapus)
            ]
        )
        page.show_dialog(dlg_hapus)

    # ==========================================
    # DIALOG LOGIN ADMIN
    # ==========================================
    def buka_dialog_login(e):
        if state["admin"]:
            state["admin"] = None
            tampilkan_snackbar("Berhasil logout dari mode Admin.")
            update_sidebar()
            render_halaman()
            return

        tf_user = ft.TextField(label="Username", autofocus=True)
        tf_pass = ft.TextField(label="Password", password=True, can_reveal_password=True)

        def proses_login(ev):
            try:
                conn = get_connection()
                adm = Admin.login(conn, tf_user.value, tf_pass.value)
                conn.close()
                if adm:
                    state["admin"] = adm
                    page.pop_dialog()
                    tampilkan_snackbar(f"Login berhasil! Selamat datang, {adm.nama_lengkap}", "#047857")
                    update_sidebar()
                    render_halaman()
                else:
                    tampilkan_snackbar("Username atau password salah!", "#DC2626")
            except Exception as ex:
                tampilkan_snackbar(f"Koneksi DB gagal: {ex}", "#DC2626")

        dlg_login = ft.AlertDialog(
            bgcolor="#FFFFFF",
            title=ft.Text("Login Back End Admin", color="#064E3B", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=320,
                content=ft.Column(tight=True, controls=[tf_user, tf_pass])
            ),
            actions=[
                ft.TextButton("Batal", on_click=lambda ev: page.pop_dialog()),
                ft.Button("Masuk", bgcolor="#047857", color="white", on_click=proses_login)
            ]
        )
        page.show_dialog(dlg_login)

    # ==========================================
    # PEMBANGUN KARTU KONTEN (GRID CARD CERAH & BERGRADASI)
    # ==========================================
    def buat_kartu_konten(item, kategori_nama):
        info_kat = kategori_info[kategori_nama]

        if item.gambar and os.path.exists(item.gambar):
            thumb = ft.Image(src=item.gambar, height=135, width=float("inf"), fit=ft.BoxFit.COVER)
        else:
            thumb = ft.Container(
                height=135,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_LEFT,
                    end=ft.Alignment.BOTTOM_RIGHT,
                    colors=info_kat["gradient"]
                ),
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=4,
                    controls=[
                        ft.Icon(info_kat["icon"], size=44, color="white"),
                        ft.Text(
                            "NEGERI JUNJUNGAN",
                            size=9,
                            color="#FEF3C7",
                            weight=ft.FontWeight.BOLD
                        )
                    ]
                )
            )

        admin_buttons = []
        if state["admin"]:
            admin_buttons = [
                ft.IconButton(
                    icon=ft.Icons.EDIT,
                    icon_color="#D97706",
                    tooltip="Edit Konten",
                    on_click=lambda e, obj=item, k=kategori_nama: buka_form_konten(k, "edit", obj)
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color="#DC2626",
                    tooltip="Hapus Konten",
                    on_click=lambda e, obj=item: konfirmasi_hapus(obj)
                )
            ]

        return ft.Container(
            bgcolor="#FFFFFF",
            border_radius=16,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            border=ft.Border.all(1, "#FDE68A"),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=12,
                color="#14000000",
                offset=ft.Offset(0, 4)
            ),
            content=ft.Column(
                spacing=0,
                controls=[
                    thumb,
                    ft.Container(
                        padding=14,
                        content=ft.Column(
                            spacing=6,
                            controls=[
                                ft.Container(
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                                    bgcolor=info_kat["color"],
                                    border_radius=20,
                                    content=ft.Text(
                                        kategori_nama,
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color="white"
                                    )
                                ),
                                ft.Text(
                                    item.judul,
                                    size=16,
                                    color="#1E293B",
                                    weight=ft.FontWeight.BOLD,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS
                                ),
                                ft.Text(
                                    item.deskripsi,
                                    size=12,
                                    color="#475569",
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS
                                ),
                                ft.Container(height=6),
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Button(
                                            "Lihat Detail",
                                            bgcolor="#047857",
                                            color="white",
                                            height=34,
                                            on_click=lambda e, obj=item, k=kategori_nama: buka_detail_konten(obj, k)
                                        ),
                                        ft.Row(spacing=0, controls=admin_buttons)
                                    ]
                                )
                            ]
                        )
                    )
                ]
            )
        )

    # ==========================================
    # ORNAMEN GARIS SONGKET EMAS
    # ==========================================
    def garis_songket():
        return ft.Container(
            height=4,
            border_radius=2,
            gradient=ft.LinearGradient(
                begin=ft.Alignment.CENTER_LEFT,
                end=ft.Alignment.CENTER_RIGHT,
                colors=["#065F46", "#F59E0B", "#D97706", "#065F46"]
            )
        )

    # ==========================================
    # RENDER HALAMAN UTAMA & KATEGORI
    # ==========================================
    konten_area = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=16)

    def pindah_menu(nama_menu):
        state["kategori_aktif"] = nama_menu
        state["kata_kunci"] = ""
        update_sidebar()
        render_halaman()

    def on_cari(e):
        state["kata_kunci"] = e.control.value.lower().strip()
        render_halaman()

    def render_halaman():
        konten_area.controls.clear()
        kat = state["kategori_aktif"]

        search_box = ft.TextField(
            hint_text="Cari budaya Bengkalis...",
            prefix_icon=ft.Icons.SEARCH,
            value=state["kata_kunci"],
            width=280,
            height=42,
            border_radius=12,
            bgcolor="#FFFFFF",
            border_color="#D97706",
            focused_border_color="#047857",
            color="#1E293B",
            on_change=on_cari
        )

        header_actions = [search_box]
        if state["admin"] and kat != "Beranda":
            header_actions.append(
                ft.Button(
                    f"+ Tambah {kat}",
                    icon=ft.Icons.ADD,
                    bgcolor="#D97706",
                    color="white",
                    height=42,
                    on_click=lambda e: buka_form_konten(kat, "tambah")
                )
            )

        # Header Atas
        konten_area.controls.append(
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(
                                "Ensiklopedia Budaya Bengkalis" if kat == "Beranda" else f"Kategori {kat}",
                                size=24,
                                color="#064E3B",
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Warisan Sejarah, Kuliner, Busana, Kesenian, dan Tradisi Melayu Negeri Junjungan"
                                if kat == "Beranda" else kategori_info[kat]["desc"],
                                size=13,
                                color="#64748B"
                            )
                        ]
                    ),
                    ft.Row(spacing=10, controls=header_actions)
                ]
            )
        )

        if kat == "Beranda":
            # Hero Banner Melayu Bengkalis
            hero_banner = ft.Container(
                padding=22,
                border_radius=16,
                border=ft.Border.all(2, "#F59E0B"),
                gradient=ft.LinearGradient(
                    begin=ft.Alignment.TOP_LEFT,
                    end=ft.Alignment.BOTTOM_RIGHT,
                    colors=["#022C22", "#065F46", "#047857"]
                ),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=6,
                            expand=True,
                            controls=[
                                ft.Container(
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                    bgcolor="#F59E0B",
                                    border_radius=20,
                                    content=ft.Text(
                                        "PORTAL BUDAYA MELAYU BENGKALIS",
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color="#022C22"
                                    )
                                ),
                                ft.Text(
                                    "Selamat Datang di Bengkalis Kami",
                                    size=24,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF"
                                ),
                                ft.Text(
                                    "Mengenal lebih dekat khazanah budaya, kuliner khas, pakaian adat, kesenian, serta tradisi masyarakat Kabupaten Bengkalis.",
                                    size=13,
                                    color="#D1FAE5"
                                )
                            ]
                        ),
                        ft.Container(
                            padding=16,
                            bgcolor="#1AFFFFFF",
                            border_radius=14,
                            border=ft.Border.all(1, "#F59E0B"),
                            content=ft.Icon(ft.Icons.ACCOUNT_BALANCE, size=54, color="#FBBF24")
                        )
                    ]
                )
            )
            konten_area.controls.append(hero_banner)

            try:
                conn = get_connection()
                kartu_kategori = []
                semua_konten = []

                for nama_k, info in kategori_info.items():
                    items = info["cls"].ambil_semua(conn)
                    for it in items:
                        semua_konten.append((it, nama_k))

                    kartu_kategori.append(
                        ft.Container(
                            expand=True,
                            padding=16,
                            bgcolor="#FFFFFF",
                            border_radius=14,
                            border=ft.Border.all(1.5, "#FDE68A"),
                            shadow=ft.BoxShadow(
                                spread_radius=0,
                                blur_radius=8,
                                color="#10000000",
                                offset=ft.Offset(0, 3)
                            ),
                            ink=True,
                            on_click=lambda e, nk=nama_k: pindah_menu(nk),
                            content=ft.Column(
                                spacing=6,
                                controls=[
                                    ft.Container(
                                        padding=10,
                                        border_radius=10,
                                        bgcolor="#FEF3C7",
                                        content=ft.Icon(info["icon"], color=info["color"], size=26)
                                    ),
                                    ft.Text(nama_k, weight=ft.FontWeight.BOLD, size=15, color="#1E293B"),
                                    ft.Text(f"{len(items)} Konten Tersedia", size=12, color="#047857", weight=ft.FontWeight.W_600)
                                ]
                            )
                        )
                    )
                conn.close()

                konten_area.controls.append(ft.Row(spacing=12, controls=kartu_kategori))
                konten_area.controls.append(garis_songket())
                konten_area.controls.append(
                    ft.Text("Jelajahi Katalog Budaya", size=18, weight=ft.FontWeight.BOLD, color="#064E3B")
                )

                if state["kata_kunci"]:
                    semua_konten = [
                        (it, nk) for it, nk in semua_konten
                        if state["kata_kunci"] in it.judul.lower() or state["kata_kunci"] in it.deskripsi.lower()
                    ]

                grid = ft.GridView(
                    runs_count=3,
                    max_extent=380,
                    child_aspect_ratio=0.95,
                    spacing=16,
                    run_spacing=16,
                    controls=[buat_kartu_konten(it, nk) for it, nk in semua_konten]
                )
                konten_area.controls.append(grid)

            except Exception as ex:
                konten_area.controls.append(ft.Text(f"Gagal terhubung ke MySQL: {ex}", color="#DC2626"))

        else:
            konten_area.controls.append(garis_songket())
            try:
                conn = get_connection()
                items = kategori_info[kat]["cls"].ambil_semua(conn)
                conn.close()

                if state["kata_kunci"]:
                    items = [
                        it for it in items
                        if state["kata_kunci"] in it.judul.lower() or state["kata_kunci"] in it.deskripsi.lower()
                    ]

                if not items:
                    konten_area.controls.append(
                        ft.Container(
                            padding=40,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text("Belum ada konten pada kategori ini.", color="#64748B")
                        )
                    )
                else:
                    grid = ft.GridView(
                        runs_count=3,
                        max_extent=380,
                        child_aspect_ratio=0.95,
                        spacing=16,
                        run_spacing=16,
                        controls=[buat_kartu_konten(it, kat) for it in items]
                    )
                    konten_area.controls.append(grid)

            except Exception as ex:
                konten_area.controls.append(ft.Text(f"Gagal memuat data: {ex}", color="#DC2626"))

        page.update()

    # ==========================================
    # SIDEBAR NAVIGASI (HIJAU TUA MELAYU & AKSEN EMAS)
    # ==========================================
    sidebar_col = ft.Column(spacing=6)

    def update_sidebar():
        sidebar_col.controls.clear()

        sidebar_col.controls.append(
            ft.Container(
                padding=ft.Padding.only(left=8, top=10, bottom=16),
                border=ft.Border.only(bottom=ft.BorderSide(1, "#065F46")),
                content=ft.Row([
                    ft.Container(
                        padding=8,
                        bgcolor="#F59E0B",
                        border_radius=10,
                        content=ft.Icon(ft.Icons.EXPLORE, color="#022C22", size=24)
                    ),
                    ft.Column(
                        spacing=0,
                        controls=[
                            ft.Text("BENGKALIS KAMI", size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                            ft.Text("Negeri Junjungan", size=11, color="#FBBF24", weight=ft.FontWeight.W_600)
                        ]
                    )
                ])
            )
        )

        sidebar_col.controls.append(ft.Container(height=8))

        menus = [("Beranda", ft.Icons.DASHBOARD)] + [(k, v["icon"]) for k, v in kategori_info.items()]

        for nama, ikon in menus:
            aktif = state["kategori_aktif"] == nama
            sidebar_col.controls.append(
                ft.Container(
                    padding=ft.Padding.symmetric(horizontal=12, vertical=11),
                    border_radius=10,
                    bgcolor="#065F46" if aktif else "transparent",
                    border=ft.Border.all(1, "#F59E0B") if aktif else None,
                    ink=True,
                    on_click=lambda e, m=nama: pindah_menu(m),
                    content=ft.Row([
                        ft.Icon(ikon, color="#FBBF24" if aktif else "#A7F3D0", size=20),
                        ft.Text(
                            nama,
                            color="#FFFFFF" if aktif else "#D1FAE5",
                            weight=ft.FontWeight.BOLD if aktif else ft.FontWeight.NORMAL
                        )
                    ])
                )
            )

        sidebar_col.controls.append(ft.Container(expand=True))

        if state["admin"]:
            sidebar_col.controls.append(
                ft.Container(
                    padding=12,
                    bgcolor="#064E3B",
                    border=ft.Border.all(1, "#F59E0B"),
                    border_radius=12,
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Text("MODE ADMIN AKTIF", size=10, color="#FBBF24", weight=ft.FontWeight.BOLD),
                            ft.Text(state["admin"].nama_lengkap, size=13, weight=ft.FontWeight.W_600, color="#FFFFFF"),
                            ft.Button(
                                "Logout",
                                icon=ft.Icons.LOGOUT,
                                bgcolor="#DC2626",
                                color="white",
                                width=float("inf"),
                                on_click=buka_dialog_login
                            )
                        ]
                    )
                )
            )
        else:
            sidebar_col.controls.append(
                ft.Button(
                    "Login Admin",
                    icon=ft.Icons.ADMIN_PANEL_SETTINGS,
                    bgcolor="#D97706",
                    color="white",
                    width=float("inf"),
                    height=44,
                    on_click=buka_dialog_login
                )
            )

    update_sidebar()
    render_halaman()

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    width=245,
                    bgcolor="#022C22",
                    border=ft.Border.only(right=ft.BorderSide(3, "#F59E0B")),
                    padding=16,
                    content=sidebar_col
                ),
                ft.Container(
                    expand=True,
                    padding=24,
                    content=konten_area
                )
            ]
        )
    )


if __name__ == "__main__":
    ft.run(main)