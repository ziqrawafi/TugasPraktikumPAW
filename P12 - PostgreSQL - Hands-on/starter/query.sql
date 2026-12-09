-- =========================================================
-- BAGIAN 1: BASIS DATA DI APLIKASI WEB DAN POSTGRESQL
-- Ganti <NIM> dan <NAMA_LENGKAP> sesuai data diri Anda
-- =========================================================

-- 1. Buat basis data krs_NIM (jalankan di psql / pgAdmin)
-- CREATE DATABASE krs_124140XXX;
-- \c krs_124140XXX
-- \i schema.sql
-- \i seed.sql

-- 2. Tambahkan diri ke tabel mahasiswa, lalu ambil 3 mata kuliah lewat INSERT ke krs (semester 3)
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140XXX', 'Wafi Ziqra Maulana')
ON CONFLICT (nim) DO NOTHING;

-- Mengambil 3 mata kuliah (id 1, 2, 3) untuk mahasiswa yang baru ditambahkan pada semester 3
INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m
CROSS JOIN matkul mk
WHERE m.nim = '124140XXX'
  AND mk.id IN (1, 2, 3)
ON CONFLICT DO NOTHING;

-- Cek mata kuliah ber-SKS 3 urut nama (SEBELUM UPDATE)
SELECT id, kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama ASC;

-- Ubah SKS satu mata kuliah pilihan dengan UPDATE WHERE
UPDATE matkul
SET sks = 4
WHERE kode = 'IF25-21020';

-- Cek mata kuliah (SESUDAH UPDATE)
SELECT id, kode, nama, sks
FROM matkul
WHERE kode = 'IF25-21020';

-- 3. KRS lengkap semester 3 dengan JOIN tiga tabel
SELECT
  m.nim,
  m.nama AS nama_mahasiswa,
  mk.kode,
  mk.nama AS nama_matkul,
  mk.sks,
  k.semester
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
WHERE k.semester = 3
ORDER BY m.nama ASC, mk.nama ASC;

-- 4. Total SKS per mahasiswa yang di atas 6, dengan GROUP BY dan HAVING
SELECT
  m.id,
  m.nim,
  m.nama,
  COALESCE(SUM(mk.sks), 0) AS total_sks
FROM mahasiswa m
LEFT JOIN krs k ON m.id = k.mahasiswa_id
LEFT JOIN matkul mk ON k.matkul_id = mk.id
GROUP BY m.id, m.nim, m.nama
HAVING COALESCE(SUM(mk.sks), 0) > 6
ORDER BY total_sks DESC, m.nama ASC;
