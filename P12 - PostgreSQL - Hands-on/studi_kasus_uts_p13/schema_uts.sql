CREATE TABLE kategori (
  id SERIAL PRIMARY KEY,
  kode VARCHAR(20) UNIQUE NOT NULL,
  nama TEXT NOT NULL,
  deskripsi TEXT
);

CREATE TABLE item (
  id SERIAL PRIMARY KEY,
  kategori_id INT NOT NULL REFERENCES kategori(id) ON DELETE RESTRICT,
  kode_item VARCHAR(30) UNIQUE NOT NULL,
  nama_item TEXT NOT NULL,
  harga NUMERIC(12, 2) NOT NULL CHECK (harga >= 0),
  stok INT NOT NULL DEFAULT 0 CHECK (stok >= 0),
  status VARCHAR(20) NOT NULL DEFAULT 'aktif' CHECK (status IN ('aktif', 'nonaktif', 'habis')),
  dibuat_pada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
