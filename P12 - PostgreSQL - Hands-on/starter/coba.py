from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import engine
from app.models import Matkul


def main() -> None:
    # 2.2 Cetak mata kuliah ber-SKS 3 urut nama
    with Session(engine) as db:
        stmt = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama.asc())
        matkul_3_sks = db.scalars(stmt).all()
        print("=== Mata Kuliah SKS 3 (Urut Nama) ===")
        for mk in matkul_3_sks:
            print(f"{mk.kode} | {mk.nama} | {mk.sks} SKS")

    # 2.3 Tambah satu mata kuliah (jalankan dua kali untuk bukti idempotensi / UNIQUE constraint)
    with Session(engine) as db:
        kode_baru = "IF25-30001"
        existing = db.scalar(select(Matkul).where(Matkul.kode == kode_baru))
        if existing is None:
            mk_baru = Matkul(
                kode=kode_baru,
                nama="Kecerdasan Buatan",
                sks=3,
                deskripsi="Pengantar konsep dan algoritma AI",
            )
            db.add(mk_baru)
            db.commit()
            print(f"Berhasil menambahkan {kode_baru}.")
        else:
            print(f"Mata kuliah {kode_baru} sudah ada di database (tetap ada & tidak duplikat).")

    # 2.4 Catatan eksperimen tanpa db.commit():
    # Jika objek ditambahkan (db.add(...)) lalu session ditutup tanpa db.commit(),
    # SQLAlchemy akan melakukan rollback otomatis saat konteks Session berakhir,
    # sehingga perubahan tidak tersimpan permanen ke PostgreSQL.


if __name__ == "__main__":
    main()
