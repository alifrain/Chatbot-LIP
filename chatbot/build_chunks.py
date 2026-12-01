"""Pecah teks peraturan menjadi potongan per Pasal untuk retrieval chatbot.
Usage: python3 build_chunks.py OUT.json doc_id1 [doc_id2 ...]
"""
import json, re, sys

DOCS = {
    "uu14_2008": "UU No. 14 Tahun 2008 tentang Keterbukaan Informasi Publik",
    "pp61_2010": "PP No. 61 Tahun 2010 tentang Pelaksanaan UU KIP",
    "perki1_2013": "Perki No. 1 Tahun 2013 tentang Prosedur Penyelesaian Sengketa Informasi Publik",
    "perki1_2021": "Perki No. 1 Tahun 2021 tentang Standar Layanan Informasi Publik",
    "pdg23_2024": "PDG No. 23 Tahun 2024 tentang Keterbukaan Informasi Publik (Bank Indonesia)",
}
SHORT = {
    "uu14_2008": "UU 14/2008", "pp61_2010": "PP 61/2010", "perki1_2013": "Perki 1/2013",
    "perki1_2021": "Perki 1/2021", "pdg23_2024": "PDG 23/2024",
}

NOISE_LINE = re.compile(
    r"^(PRESIDEN|REPUBLIK INDONESIA|BANK INDONESIA|DEWAN GUBERNUR|@ BANK INDoNESIA|Halaman.*|"
    r"-\s*\d+\s*-?|\d+|.*sumber:LIMS.*|Novi( Dwi)?|Dwi|Puspita|Novi Dwi Puspita|Br 100 DG.*|DG \(F4B\).*|0000000\d|tt)$"
)
PASAL_LINE = re.compile(r"^Pasal\s+(\d+[A-Z]?)$")
BAB_LINE = re.compile(r"^BAB\s+[IVXLC]+$")
MAX_WORDS = 380


def clean(text):
    text = re.sub(r"\S*\s*\.\s\.\s\.\s*", " ", text)          # catchword ". . ." penanda halaman
    text = text.replace("…", " ")
    text = re.sub(r"PRESIDEN\s+REPUBLIK\s+INDONESIA\s*-?\s*\d*\s*-?", " ", text)
    text = re.sub(r"(?<=\s)-\s?\d{1,3}\s?-?(?=\s|\()", " ", text)   # nomor halaman "- 12"
    text = re.sub(r"\bBr \d+\b", " ", text)
    text = re.sub(r"\s-\d{1,3}(?=\S)", " ", text)                   # "-9h." sisa nomor halaman
    return re.sub(r"\s+", " ", text).strip()


def split_long(words, max_words=MAX_WORDS, overlap=40):
    if len(words) <= max_words:
        return [words]
    parts, i = [], 0
    while i < len(words):
        parts.append(words[i:i + max_words])
        i += max_words - overlap
    return parts


def chunk_doc(doc_id):
    lines = [l.strip() for l in open(f"{doc_id}.txt", encoding="utf8").read().replace("\f", "\n").split("\n")]
    lines = [l for l in lines if l and not NOISE_LINE.match(l)]

    chunks, section, label, bab, buf = [], "body", "Pembukaan", "", []

    def flush():
        text = clean(" ".join(buf))
        if not text or re.fullmatch(r"(Pasal \S+ )?Cukup [Jj]elas\.?", text):
            return
        if section == "penjelasan" and len(text.split()) < 8:
            return
        prefix = {"body": "", "penjelasan": "Penjelasan ", "lampiran": ""}[section]
        for n, part in enumerate(split_long(text.split())):
            title = f"{SHORT[doc_id]} {prefix}{label}" + (f" (bagian {n + 1})" if n else "")
            chunks.append({
                "id": f"{doc_id}-{len(chunks)}",
                "doc": DOCS[doc_id],
                "title": title,
                "bab": bab if section == "body" else "",
                "text": " ".join(part),
            })

    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("PENJELASAN") and section == "body":
            flush(); buf = []; section = "penjelasan"; label = "Umum"; i += 1; continue
        if re.match(r"^LAMPIRAN\s+[IVXLC]+", l) and section != "lampiran" and i > len(lines) * 0.5:
            flush(); buf = []; section = "lampiran"
        if section == "lampiran" and re.match(r"^LAMPIRAN\s+[IVXLC]+", l):
            flush(); buf = []; label = l.split(":")[0][:40]; i += 1; continue
        m = PASAL_LINE.match(l)
        if m and section != "lampiran":
            flush(); buf = [l]; label = f"Pasal {m.group(1)}"; i += 1; continue
        if BAB_LINE.match(l) and section == "body":
            title = lines[i + 1] if i + 1 < len(lines) else ""
            bab = f"{l} {title}".strip()
        buf.append(l)
        i += 1
    flush()
    return chunks


if __name__ == "__main__":
    out, ids = sys.argv[1], sys.argv[2:]
    all_chunks = []
    for d in ids:
        c = chunk_doc(d)
        print(d, len(c), "chunks,", sum(len(x["text"].split()) for x in c), "words")
        all_chunks += c
    json.dump(all_chunks, open(out, "w", encoding="utf8"), ensure_ascii=False)
    print("total", len(all_chunks))
