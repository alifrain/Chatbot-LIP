# Asisten LIP — Chatbot Layanan Informasi Publik (Gemini + Vercel)

Chatbot tanya-jawab seputar keterbukaan informasi publik. Jawaban hanya diambil dari:
1. `knowledge.md`: ringkasan "buku saku" yang selalu dibaca bot.
2. `data/chunks.json`: teks lengkap peraturan, dipotong per pasal. Untuk setiap pertanyaan, bot mencari ±8 pasal yang paling relevan.

Sumber yang sudah dimasukkan: UU 14/2008, PP 61/2010, Perki 1/2013, Perki 1/2021.

## Struktur
```
index.html         → tampilan chat (nama bot, sapaan, contoh pertanyaan di bagian CONFIG)
api/chat.js        → server: cari pasal relevan lalu panggil Gemini (aturan bot ada di sini)
lib/retrieval.js   → pencarian pasal (BM25 sederhana, tanpa library)
knowledge.md       → ringkasan buku saku (boleh diedit/ditambah, mis. kontak layanan)
data/chunks.json   → potongan pasal peraturan (dibuat dari PDF)
vercel.json        → memastikan knowledge.md dan data/ ikut ter-deploy
```

## Deploy
1. API key: buka https://aistudio.google.com, pilih *Get API key*, lalu *Create API key*.
2. Push semua file ke GitHub.
3. Di Vercel: *Add New → Project* → import repo → Framework Preset **Other** → Deploy.
   Kalau file berada di dalam subfolder repo, isi *Settings → Build and Deployment → Root Directory* dengan nama subfolder itu.
4. Buka *Settings → Environment Variables*, tambahkan `GEMINI_API_KEY`, lalu Redeploy.

## Mengubah isi
- **Ringkasan atau kontak layanan**: edit `knowledge.md`, lalu commit. Vercel otomatis deploy ulang.
- **Nama dan tampilan**: ubah bagian `CONFIG` di `index.html`, dan env `BOT_NAME` di Vercel.
- **Menambah peraturan baru**: potongan pasal dibuat dengan skrip Python, `build_chunks.py`, dari PDF. Minta bantuan untuk membuat ulang `data/chunks.json`.

## Environment Variables
| Nama | Fungsi |
|---|---|
| `GEMINI_API_KEY` | **Wajib.** API key Gemini |
| `BOT_NAME` | Nama bot dalam jawaban AI (default: Asisten LIP) |
| `GEMINI_MODEL` | Model, mis. `gemini-3.5-flash-lite` (bisa beberapa, dipisah koma) |

## Kalau ada masalah
- *"GEMINI_API_KEY belum diisi"*: env belum diisi, atau belum Redeploy setelah diisi.
- *"Kuota AI sedang penuh"*: batas free tier per menit tercapai. Tunggu sebentar.
- *"layanan AI sedang tidak bisa dihubungi"*: cek *Vercel → Logs*. Misalnya key salah atau model tidak tersedia; atasi dengan mengisi `GEMINI_MODEL`.
- 404 di halaman utama: cek Root Directory (lihat langkah 3).

⚠️ Jangan memasukkan dokumen internal atau rahasia. Di free tier, Google dapat memakai data untuk meningkatkan produknya.
