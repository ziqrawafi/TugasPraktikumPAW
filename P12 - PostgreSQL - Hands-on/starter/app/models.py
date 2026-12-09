from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Mahasiswa(Base):
    __tablename__ = "mahasiswa"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nim: Mapped[str] = mapped_column(String(9), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)

    krs_list: Mapped[list["Krs"]] = relationship(back_populates="mahasiswa", cascade="all, delete-orphan")


class Matkul(Base):
    __tablename__ = "matkul"
    __table_args__ = (
        CheckConstraint("sks BETWEEN 1 AND 6", name="ck_matkul_sks_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)

    krs_list: Mapped[list["Krs"]] = relationship(back_populates="matkul")


class Krs(Base):
    __tablename__ = "krs"

    mahasiswa_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("mahasiswa.id", ondelete="CASCADE"), primary_key=True
    )
    matkul_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matkul.id"), primary_key=True
    )
    semester: Mapped[int] = mapped_column(Integer, primary_key=True)

    mahasiswa: Mapped["Mahasiswa"] = relationship(back_populates="krs_list")
    matkul: Mapped["Matkul"] = relationship(back_populates="krs_list")
