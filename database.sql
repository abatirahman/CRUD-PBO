CREATE DATABASE IF NOT EXISTS Bengkalis_Kami;
USE bengkalis_kami;

-- 1. Tabel Akun Admin
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    nama_lengkap VARCHAR(100) NOT NULL,
    status ENUM('aktif', 'nonaktif') DEFAULT 'aktif'
);

-- Akun admin bawaan (password default: admin123, hash SHA-256)
INSERT IGNORE INTO admin (id, username, password, nama_lengkap) 
VALUES (1, 'admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Administrator');

-- 2. Tabel Parent: Konten
CREATE TABLE IF NOT EXISTS konten (
    id INT AUTO_INCREMENT PRIMARY KEY,
    judul VARCHAR(255) NOT NULL,
    deskripsi TEXT NOT NULL,
    gambar VARCHAR(255) NULL
);

-- 3. Tabel Child: Sejarah
CREATE TABLE IF NOT EXISTS sejarah (
    konten_id INT PRIMARY KEY,
    tahun_peristiwa INT NOT NULL,
    FOREIGN KEY (konten_id) REFERENCES konten(id) ON DELETE CASCADE
);

-- 4. Tabel Child: Makanan Khas
CREATE TABLE IF NOT EXISTS makanan_khas (
    konten_id INT PRIMARY KEY,
    bahan_utama TEXT NOT NULL,
    FOREIGN KEY (konten_id) REFERENCES konten(id) ON DELETE CASCADE
);

-- 5. Tabel Child: Pakaian Adat
CREATE TABLE IF NOT EXISTS pakaian_adat (
    konten_id INT PRIMARY KEY,
    daerah_asal VARCHAR(150) NOT NULL,
    FOREIGN KEY (konten_id) REFERENCES konten(id) ON DELETE CASCADE
);

-- 6. Tabel Child: Kesenian
CREATE TABLE IF NOT EXISTS kesenian (
    konten_id INT PRIMARY KEY,
    jenis_kesenian VARCHAR(100) NOT NULL,
    path_video VARCHAR(255) NULL,
    FOREIGN KEY (konten_id) REFERENCES konten(id) ON DELETE CASCADE
);

-- 7. Tabel Child: Tradisi
CREATE TABLE IF NOT EXISTS tradisi (
    konten_id INT PRIMARY KEY,
    waktu_pelaksanaan VARCHAR(150) NOT NULL,
    FOREIGN KEY (konten_id) REFERENCES konten(id) ON DELETE CASCADE
);