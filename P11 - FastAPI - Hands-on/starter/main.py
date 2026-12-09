from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

# Digit terakhir NIM = 3, sehingga A = 3 dan batas bawaan = 5 + 3 = 8
A = 3
BATAS_BAWAAN = 5 + A

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    kode: str = Field(..., pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22020"])
    nama: str = Field(..., min_length=3, examples=["Rekayasa Perangkat Lunak"])
    sks: int = Field(..., ge=1, le=6, examples=[3])


class MatkulOut(MatkulIn):
    pass


# Middleware CORS agar frontend Next.js (http://localhost:3000) dapat mengakses API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, ge=1, le=6),
    batas: int = Query(default=BATAS_BAWAAN, ge=1),
):
    hasil = DATA
    if sks is not None:
        hasil = [item for item in hasil if item["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    for item in DATA:
        if item["kode"] == kode:
            return item
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan",
    )


@app.post(
    "/matkul",
    response_model=MatkulOut,
    status_code=status.HTTP_201_CREATED,
)
def tambah_matkul(payload: MatkulIn):
    if any(item["kode"] == payload.kode for item in DATA):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Kode mata kuliah '{payload.kode}' sudah terdaftar",
        )
    baru = payload.model_dump()
    DATA.append(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, payload: MatkulIn):
    for idx, item in enumerate(DATA):
        if item["kode"] == kode:
            if payload.kode != kode and any(
                other["kode"] == payload.kode for other in DATA
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Kode mata kuliah '{payload.kode}' sudah digunakan",
                )
            DATA[idx] = payload.model_dump()
            return DATA[idx]
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan",
    )


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str):
    for idx, item in enumerate(DATA):
        if item["kode"] == kode:
            DATA.pop(idx)
            return None
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan",
    )
