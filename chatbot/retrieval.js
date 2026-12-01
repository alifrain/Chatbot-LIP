// Pencarian pasal relevan (BM25 sederhana, tanpa library) untuk chatbot LIP.

const STOP = new Set(`yang dan di ke dari untuk dengan atau pada dalam ini itu adalah sebagai oleh akan tidak juga
dapat bisa ada apa apakah bagaimana berapa kapan siapa mana saya kami kamu anda nya pun lah kah tersebut secara
para serta bila jika apabila sudah belum harus wajib paling lambat sebagaimana dimaksud ayat huruf angka pasal
tentang kepada saat agar karena maka hal setiap seluruh lain antara mohon tolong ya dong sih gimana gak ga`.split(/\s+/));

// Sinonim / istilah awam -> istilah peraturan
const EXPAND = {
  lama: ["hari", "lambat"], durasi: ["hari", "lambat"], dijawab: ["tanggap", "pemberitahuan"], jawab: ["tanggap", "pemberitahuan"], respon: ["tanggap"], deadline: ["jangka", "waktu", "lambat"],
  tenggat: ["jangka", "waktu"], berapa: [], ditolak: ["tolak", "keberatan"], tolak: ["tolak", "keberatan"],
  banding: ["keberatan", "sengketa"], komplain: ["keberatan"], protes: ["keberatan"], gugat: ["gugat", "pengadil"],
  bayar: ["biaya", "bayar"], gratis: ["biaya"], tarif: ["biaya"], ongkos: ["biaya"],
  rahasia: ["kecuali", "rahasia"], dikecualikan: ["kecuali", "17"], email: ["elektronik", "email"],
  ktp: ["identitas", "penduduk"], syarat: ["identitas", "lampir", "formulir"], ppid: ["ppid", "pejabat", "kelola"],
  mediasi: ["mediasi"], sidang: ["ajudikasi", "sidang"], ki: ["komisi"], pidana: ["pidana"], sanksi: ["pidana", "denda"],
  disabilitas: ["disabilitas"], kuasa: ["kuasa"], online: ["elektronik"],
};

// Stemmer kasar Bahasa Indonesia: cukup untuk mencocokkan "permohonan" ~ "mohon", "mengajukan" ~ "aju"
export function stem(w) {
  if (w.length <= 4) return w;
  w = w.replace(/(nya|lah|kah|pun)$/, "");
  w = w.replace(/(kan|an|i)$/, (m) => (w.length - m.length >= 4 ? "" : m));
  w = w.replace(/^(meng|meny|mem|men|me|peng|peny|pem|pen|pe|ber|ter|di|ke|se)/, (m) => (w.length - m.length >= 4 ? "" : m));
  w = w.replace(/^(per|ber)/, (m) => (w.length - m.length >= 4 ? "" : m));
  return w;
}

export function tokenize(text) {
  return (text.toLowerCase().match(/[a-z0-9]+/g) || [])
    .filter((t) => t.length > 1 && !STOP.has(t))
    .map(stem);
}

export function buildIndex(chunks) {
  const docs = chunks.map((c) => {
    const tokens = tokenize(`${c.title} ${c.title} ${c.bab || ""} ${c.text}`);
    const tf = new Map();
    for (const t of tokens) tf.set(t, (tf.get(t) || 0) + 1);
    return { tf, len: tokens.length };
  });
  const df = new Map();
  for (const d of docs) for (const t of d.tf.keys()) df.set(t, (df.get(t) || 0) + 1);
  const avgLen = docs.reduce((s, d) => s + d.len, 0) / Math.max(docs.length, 1);
  return { chunks, docs, df, avgLen, N: docs.length };
}

export function search(index, query, k = 8) {
  const raw = query.toLowerCase().match(/[a-z0-9]+/g) || [];
  const extra = raw.flatMap((w) => EXPAND[w] || []);
  const qTokens = [...new Set([...tokenize(query), ...extra.map(stem)])];

  // Sebutan langsung, mis. "pasal 17" atau "UU 14" -> beri bobot ekstra
  const pasalRefs = [...query.matchAll(/pasal\s+(\d+[a-z]?)/gi)].map((m) => m[1].toUpperCase());

  const { docs, df, avgLen, N, chunks } = index;
  const k1 = 1.4, b = 0.75;
  const scored = docs.map((d, i) => {
    let s = 0;
    for (const t of qTokens) {
      const f = d.tf.get(t);
      if (!f) continue;
      const idf = Math.log(1 + (N - df.get(t) + 0.5) / (df.get(t) + 0.5));
      s += idf * ((f * (k1 + 1)) / (f + k1 * (1 - b + (b * d.len) / avgLen)));
    }
    for (const p of pasalRefs) {
      if (new RegExp(`Pasal ${p}(\\b|$)`).test(chunks[i].title)) s += 6;
    }
    return { i, s };
  });
  return scored
    .filter((x) => x.s > 0)
    .sort((a, b) => b.s - a.s)
    .slice(0, k)
    .map((x) => ({ ...chunks[x.i], score: x.s }));
}
