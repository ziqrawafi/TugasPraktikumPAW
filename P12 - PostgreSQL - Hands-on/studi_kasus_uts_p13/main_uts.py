import os
from typing import Generator
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import ForeignKey, Integer, Numeric, String, Text, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    kode: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)

    items: Mapped[list["Item"]] = relationship(back_populates="kategori")


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    kategori_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("kategori.id", ondelete="RESTRICT"), nullable=False
    )
    kode_item: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    nama_item: Mapped[str] = mapped_column(Text, nullable=False)
    harga: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    stok: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="aktif", nullable=False)

    kategori: Mapped["Kategori"] = relationship(back_populates="items")


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ItemCreate(BaseModel):
    kategori_id: int
    kode_item: str = Field(..., min_length=1, max_length=30)
    nama_item: str = Field(..., min_length=1)
    harga: float = Field(..., ge=0)
    stok: int = Field(default=0, ge=0)
    status: str = Field(default="aktif", pattern="^(aktif|nonaktif|habis)$")


class ItemUpdate(BaseModel):
    kategori_id: int | None = None
    nama_item: str | None = Field(default=None, min_length=1)
    harga: float | None = Field(default=None, ge=0)
    stok: int | None = Field(default=None, ge=0)
    status: str | None = Field(default=None, pattern="^(aktif|nonaktif|habis)$")


class ItemOut(BaseModel):
    id: int
    kategori_id: int
    kode_item: str
    nama_item: str
    harga: float
    stok: int
    status: str

    model_config = {"from_attributes": True}


app = FastAPI(title="API Studi Kasus UTS PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/items", response_model=list[ItemOut])
def list_items(db: Session = Depends(get_db)):
    return db.scalars(select(Item).order_by(Item.id.asc())).all()


@app.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, db: Session = Depends(get_db)):
    kategori = db.get(Kategori, payload.kategori_id)
    if kategori is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")

    item = Item(**payload.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="kode_item sudah digunakan")
    return item


@app.put("/items/{item_id}", response_model=ItemOut)
def update_item(item_id: int, payload: ItemUpdate, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")

    updates = payload.model_dump(exclude_unset=True)
    if "kategori_id" in updates and db.get(Kategori, updates["kategori_id"]) is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")

    for k, v in updates.items():
        setattr(item, k, v)

    db.commit()
    db.refresh(item)
    return item


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")

    db.delete(item)
    db.commit()
    return None
