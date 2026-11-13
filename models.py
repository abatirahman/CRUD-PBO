import os
import platform
import subprocess
import hashlib

class Admin:
    def __init__(self, id_admin=None, username="", nama_lengkap="", status="aktif"):
        self.id_admin = id_admin
        self.username = username
        self.nama_lengkap = nama_lengkap
        self.status = status

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    @classmethod
    def login(cls, conn, username, password):
        cursor = conn.cursor(dictionary=True)
        pwd_hash = cls.hash_password(password)
        cursor.execute(
            "SELECT * FROM admin WHERE username = %s AND password = %s AND status = 'aktif'",
            (username, pwd_hash)
        )
        row = cursor.fetchone()
        if row:
            return cls(row['id'], row['username'], row['nama_lengkap'], row['status'])
        return None


class Konten:
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar=""):
        self.id_konten = id_konten
        self.judul = judul
        self.deskripsi = deskripsi
        self.gambar = gambar

    def tampilkan(self):
        return {
            "id": self.id_konten,
            "judul": self.judul,
            "deskripsi": self.deskripsi,
            "gambar": self.gambar
        }

    def simpanParent(self, cursor):
        """Insert atribut umum ke tabel konten"""
        query = "INSERT INTO konten (judul, deskripsi, gambar) VALUES (%s, %s, %s)"
        cursor.execute(query, (self.judul, self.deskripsi, self.gambar))
        self.id_konten = cursor.lastrowid
        return self.id_konten

    def updateParent(self, cursor):
        """Update atribut umum di tabel konten"""
        query = "UPDATE konten SET judul = %s, deskripsi = %s, gambar = %s WHERE id = %s"
        cursor.execute(query, (self.judul, self.deskripsi, self.gambar, self.id_konten))

    def hapus(self, conn):
        """Delete dari tabel konten; data child terhapus otomatis via CASCADE"""
        cursor = conn.cursor()
        cursor.execute("DELETE FROM konten WHERE id = %s", (self.id_konten,))
        conn.commit()


class Sejarah(Konten):
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar="", tahun_peristiwa=0):
        super().__init__(id_konten, judul, deskripsi, gambar)
        self.tahun_peristiwa = tahun_peristiwa

    def tampilkanLinimasa(self):
        return f"Tahun Peristiwa: {self.tahun_peristiwa}"

    def simpanKeDatabase(self, conn):
        cursor = conn.cursor()
        parent_id = super().simpanParent(cursor)
        query = "INSERT INTO sejarah (konten_id, tahun_peristiwa) VALUES (%s, %s)"
        cursor.execute(query, (parent_id, self.tahun_peristiwa))
        conn.commit()

    def updateKeDatabase(self, conn):
        cursor = conn.cursor()
        super().updateParent(cursor)
        query = "UPDATE sejarah SET tahun_peristiwa = %s WHERE konten_id = %s"
        cursor.execute(query, (self.tahun_peristiwa, self.id_konten))
        conn.commit()

    @staticmethod
    def ambil_semua(conn):
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT k.id, k.judul, k.deskripsi, k.gambar, s.tahun_peristiwa 
            FROM konten k JOIN sejarah s ON k.id = s.konten_id
        """
        cursor.execute(query)
        return [Sejarah(r['id'], r['judul'], r['deskripsi'], r['gambar'], r['tahun_peristiwa']) for r in cursor.fetchall()]


class MakananKhas(Konten):
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar="", bahan_utama=""):
        super().__init__(id_konten, judul, deskripsi, gambar)
        self.bahan_utama = bahan_utama

    def tampilkanResep(self):
        return f"Bahan Utama: {self.bahan_utama}"

    def simpanKeDatabase(self, conn):
        cursor = conn.cursor()
        parent_id = super().simpanParent(cursor)
        query = "INSERT INTO makanan_khas (konten_id, bahan_utama) VALUES (%s, %s)"
        cursor.execute(query, (parent_id, self.bahan_utama))
        conn.commit()

    def updateKeDatabase(self, conn):
        cursor = conn.cursor()
        super().updateParent(cursor)
        query = "UPDATE makanan_khas SET bahan_utama = %s WHERE konten_id = %s"
        cursor.execute(query, (self.bahan_utama, self.id_konten))
        conn.commit()

    @staticmethod
    def ambil_semua(conn):
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT k.id, k.judul, k.deskripsi, k.gambar, m.bahan_utama 
            FROM konten k JOIN makanan_khas m ON k.id = m.konten_id
        """
        cursor.execute(query)
        return [MakananKhas(r['id'], r['judul'], r['deskripsi'], r['gambar'], r['bahan_utama']) for r in cursor.fetchall()]


class PakaianAdat(Konten):
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar="", daerah_asal=""):
        super().__init__(id_konten, judul, deskripsi, gambar)
        self.daerah_asal = daerah_asal

    def tampilkanMaknaSimbol(self):
        return f"Daerah Asal: {self.daerah_asal}"

    def simpanKeDatabase(self, conn):
        cursor = conn.cursor()
        parent_id = super().simpanParent(cursor)
        query = "INSERT INTO pakaian_adat (konten_id, daerah_asal) VALUES (%s, %s)"
        cursor.execute(query, (parent_id, self.daerah_asal))
        conn.commit()

    def updateKeDatabase(self, conn):
        cursor = conn.cursor()
        super().updateParent(cursor)
        query = "UPDATE pakaian_adat SET daerah_asal = %s WHERE konten_id = %s"
        cursor.execute(query, (self.daerah_asal, self.id_konten))
        conn.commit()

    @staticmethod
    def ambil_semua(conn):
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT k.id, k.judul, k.deskripsi, k.gambar, p.daerah_asal 
            FROM konten k JOIN pakaian_adat p ON k.id = p.konten_id
        """
        cursor.execute(query)
        return [PakaianAdat(r['id'], r['judul'], r['deskripsi'], r['gambar'], r['daerah_asal']) for r in cursor.fetchall()]


class Kesenian(Konten):
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar="", jenis_kesenian="", path_video=""):
        super().__init__(id_konten, judul, deskripsi, gambar)
        self.jenis_kesenian = jenis_kesenian
        self.path_video = path_video

    def putarVideo(self):
        """Memutar file video lokal via default media player OS secara offline"""
        if not self.path_video or not os.path.exists(self.path_video):
            return False, "File video tidak ditemukan!"
        
        sys_os = platform.system()
        if sys_os == "Linux":
            subprocess.Popen(["xdg-open", self.path_video])
        elif sys_os == "Windows":
            os.startfile(self.path_video)
        elif sys_os == "Darwin":
            subprocess.Popen(["open", self.path_video])
        return True, "Video sedang diputar..."

    def simpanKeDatabase(self, conn):
        cursor = conn.cursor()
        parent_id = super().simpanParent(cursor)
        query = "INSERT INTO kesenian (konten_id, jenis_kesenian, path_video) VALUES (%s, %s, %s)"
        cursor.execute(query, (parent_id, self.jenis_kesenian, self.path_video))
        conn.commit()

    def updateKeDatabase(self, conn):
        cursor = conn.cursor()
        super().updateParent(cursor)
        query = "UPDATE kesenian SET jenis_kesenian = %s, path_video = %s WHERE konten_id = %s"
        cursor.execute(query, (self.jenis_kesenian, self.path_video, self.id_konten))
        conn.commit()

    @staticmethod
    def ambil_semua(conn):
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT k.id, k.judul, k.deskripsi, k.gambar, ks.jenis_kesenian, ks.path_video 
            FROM konten k JOIN kesenian ks ON k.id = ks.konten_id
        """
        cursor.execute(query)
        return [Kesenian(r['id'], r['judul'], r['deskripsi'], r['gambar'], r['jenis_kesenian'], r['path_video']) for r in cursor.fetchall()]


class Tradisi(Konten):
    def __init__(self, id_konten=None, judul="", deskripsi="", gambar="", waktu_pelaksanaan=""):
        super().__init__(id_konten, judul, deskripsi, gambar)
        self.waktu_pelaksanaan = waktu_pelaksanaan

    def tampilkanJadwal(self):
        return f"Waktu Pelaksanaan: {self.waktu_pelaksanaan}"

    def simpanKeDatabase(self, conn):
        cursor = conn.cursor()
        parent_id = super().simpanParent(cursor)
        query = "INSERT INTO tradisi (konten_id, waktu_pelaksanaan) VALUES (%s, %s)"
        cursor.execute(query, (parent_id, self.waktu_pelaksanaan))
        conn.commit()

    def updateKeDatabase(self, conn):
        cursor = conn.cursor()
        super().updateParent(cursor)
        query = "UPDATE tradisi SET waktu_pelaksanaan = %s WHERE konten_id = %s"
        cursor.execute(query, (self.waktu_pelaksanaan, self.id_konten))
        conn.commit()

    @staticmethod
    def ambil_semua(conn):
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT k.id, k.judul, k.deskripsi, k.gambar, t.waktu_pelaksanaan 
            FROM konten k JOIN tradisi t ON k.id = t.konten_id
        """
        cursor.execute(query)
        return [Tradisi(r['id'], r['judul'], r['deskripsi'], r['gambar'], r['waktu_pelaksanaan']) for r in cursor.fetchall()]