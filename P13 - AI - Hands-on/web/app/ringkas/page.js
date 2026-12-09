"use client";
import { useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [status, setStatus] = useState("diam"); // diam | memuat | selesai | galat | batal
  const [detik, setDetik] = useState(0);
  const [hasil, setHasil] = useState(null);
  const [pesan, setPesan] = useState("");
  const ac = useRef(null);
  const timer = useRef(null);

  const berhentiTimer = () => clearInterval(timer.current);

  async function ringkas() {
    ac.current = new AbortController();
    setStatus("memuat");
    setHasil(null);
    setPesan("");
    setDetik(0);
    timer.current = setInterval(() => setDetik((d) => d + 1), 1000);
    try {
      const res = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: ac.current.signal,
      });
      if (res.status === 502) throw new Error("Layanan AI sedang bermasalah (502). Coba lagi nanti.");
      if (res.status === 422) throw new Error("Teks tidak valid: minimal 50 karakter dan jangan terlalu panjang.");
      if (!res.ok) throw new Error(`Terjadi kesalahan (${res.status}).`);
      setHasil(await res.json());
      setStatus("selesai");
    } catch (e) {
      if (e.name === "AbortError") {
        setStatus("batal");
        setPesan("Permintaan dibatalkan.");
      } else {
        setStatus("galat");
        setPesan(e.message === "Failed to fetch" ? "Tidak bisa terhubung ke server. Pastikan FastAPI menyala." : e.message);
      }
    } finally {
      berhentiTimer();
    }
  }

  const ubahPoin = (i, nilai) =>
    setHasil((h) => ({ ...h, poin: h.poin.map((p, j) => (j === i ? nilai : p)) }));

  const memuat = status === "memuat";

  return (
    <main style={{ maxWidth: 640, margin: "2rem auto", padding: "0 1rem" }}>
      <h1>Ringkas pengumuman</h1>
      <textarea
        rows={8}
        style={{ width: "100%" }}
        placeholder="Tempel teks pengumuman di sini (minimal 50 karakter)"
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
        disabled={memuat}
      />
      <div style={{ display: "flex", gap: 8, margin: "8px 0" }}>
        <button onClick={ringkas} disabled={memuat || teks.trim().length < 50}>
          {memuat ? "Meringkas..." : "Ringkas"}
        </button>
        {memuat && <button onClick={() => ac.current?.abort()}>Batalkan</button>}
      </div>

      {memuat && (
        <p role="status">
          AI sedang meringkas... {detik} detik (biasanya sekitar 5-15 detik)
        </p>
      )}
      {(status === "galat" || status === "batal") && (
        <p role="alert" style={{ color: status === "galat" ? "crimson" : "gray" }}>{pesan}</p>
      )}

      {status === "selesai" && hasil && (
        <section style={{ border: "1px solid #ccc", padding: 12, borderRadius: 8 }}>
          <span style={{ background: "#eef", padding: "2px 8px", borderRadius: 4, fontSize: 12 }}>
            Dibuat AI
          </span>{" "}
          <small>Periksa dan edit sebelum dipakai. AI bisa salah.</small>
          <p>Kategori: <b>{hasil.kategori}</b></p>
          {hasil.poin.map((p, i) => (
            <textarea
              key={i}
              rows={2}
              style={{ width: "100%", marginBottom: 6 }}
              value={p}
              onChange={(e) => ubahPoin(i, e.target.value)}
            />
          ))}
        </section>
      )}
    </main>
  );
}
