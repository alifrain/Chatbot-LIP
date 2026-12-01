# Chatbot Materi (Gemini + Vercel)

Chatbot tanya-jawab yang menjawab **hanya dari isi `knowledge.md`**. Gratis: Vercel Hobby + Gemini API free tier.

## Struktur
```
index.html      → tampilan chat (nama bot, sapaan, contoh pertanyaan di bagian CONFIG)
api/chat.js     → server yang memanggil Gemini (aturan bot / system prompt ada di sini)
knowledge.md    → MATERI yang dijawab bot (ganti isinya)
vercel.json     → memastikan knowledge.md ikut ter-deploy
```

## Mengganti materi
Edit `knowledge.md` → commit & push → Vercel otomatis deploy ulang (±30 detik).
Tips: tulis dalam bentuk FAQ atau poin-poin yang jelas; hapus bagian yang tidak boleh dijawab.

## Mengganti nama / tampilan
- `index.html` → bagian `CONFIG` (nama, tagline, sapaan, contoh pertanyaan) dan warna di `:root`.
- Nama yang dipakai AI saat memperkenalkan diri: env `BOT_NAME` di Vercel (atau ubah default di `api/chat.js`).

## Pengaturan opsional (Environment Variables)
| Nama | Fungsi |
|---|---|
| `GEMINI_API_KEY` | **Wajib.** API key Gemini |
| `BOT_NAME` | Nama bot dalam jawaban AI |
| `GEMINI_MODEL` | Model yang dipakai, misal `gemini-3.5-flash-lite` (bisa beberapa, dipisah koma) |

## Kalau ada masalah
- *"GEMINI_API_KEY belum diisi"* → langkah 4–5 belum dilakukan / belum Redeploy.
- *"Kuota AI sedang penuh"* → batas free tier per menit tercapai; tunggu sebentar.
- *"layanan AI sedang tidak bisa dihubungi"* → cek *Vercel → Logs* untuk pesan error dari Gemini
  (misalnya key salah atau nama model tidak tersedia → set `GEMINI_MODEL`).

⚠️ Jangan masukkan data rahasia/internal ke `knowledge.md`: di free tier, Google dapat memakai data untuk meningkatkan produknya.
