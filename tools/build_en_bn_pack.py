#!/usr/bin/env python3
"""Build the English to Bangla offline dictionary pack (.lpdpack, data only).

Source: MinhasKamal/BengaliDictionary `BengaliDictionary_93.csv`
(English headword, Bangla meaning), licensed GPL-3.0. This pack is a
separate download, never bundled in the LangPlayer app binary, and the
GPL-3.0 licence text, attribution and source link travel inside the pack
(`LICENSE.txt`, `ATTRIBUTION.md`, `pack.json`).

Usage:
    python3 tools/build_en_bn_pack.py BengaliDictionary_93.csv \
        langplayer-dict-en-bn.lpdpack --license-file GPL-3.0.txt
"""
import argparse, csv, json, re, subprocess, sys, tempfile
from pathlib import Path

BANGLA = re.compile(r"[\u0980-\u09FF]")

def clean_rows(csv_path):
    """Yield (headword, [bangla meanings]) with duplicates merged.

    Drops rows with no Bangla-script meaning (untranslated leftovers) and
    strips stray trailing punctuation from meanings. Headwords are
    lowercased because LangPlayer lookups are lowercase.
    """
    merged, order = {}, []
    stats = {"rows": 0, "dropped_no_bangla": 0, "dropped_empty": 0, "merged_duplicates": 0}
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            stats["rows"] += 1
            if len(row) < 2:
                stats["dropped_empty"] += 1
                continue
            word = row[0].strip().lower()
            meaning = row[1].strip().strip(",;").strip()
            if not word or not meaning:
                stats["dropped_empty"] += 1
                continue
            if not BANGLA.search(meaning):
                stats["dropped_no_bangla"] += 1
                continue
            if word in merged:
                stats["merged_duplicates"] += 1
                if meaning not in merged[word]:
                    merged[word].append(meaning)
            else:
                merged[word] = [meaning]
                order.append(word)
    return [(w, merged[w]) for w in order], stats

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="BengaliDictionary_93.csv")
    ap.add_argument("output", help="langplayer-dict-en-bn.lpdpack")
    ap.add_argument("--version", default="1.0.0")
    ap.add_argument("--license-file", default="", help="GPL-3.0 licence text to copy into the pack")
    ap.add_argument("--update-url", default=
        "https://raw.githubusercontent.com/profile-palash/langplayer-dictionary-packs/main/packs/en-bn/latest.json")
    a = ap.parse_args()

    rows, stats = clean_rows(a.input)
    with tempfile.TemporaryDirectory() as td:
        jsonl = Path(td) / "en-bn.jsonl"
        with open(jsonl, "w", encoding="utf-8") as f:
            for word, meanings in rows:
                f.write(json.dumps(
                    {"word": word, "phonetic": "",
                     "entries": [{"pos": "", "defs": meanings[:3],
                                  "examples": [""] * min(len(meanings), 3)}]},
                    ensure_ascii=False) + "\n")
        cmd = [sys.executable, str(Path(__file__).with_name("build_dictionary_pack.py")),
               str(jsonl), a.output,
               "--id", "en-bn", "--name", "English to Bangla dictionary",
               "--language", "en", "--definition-language", "bn",
               "--version", a.version, "--author", "Minhas Kamal",
               "--source", "MinhasKamal/BengaliDictionary (BengaliDictionary_93.csv) https://github.com/MinhasKamal/BengaliDictionary",
               "--license", "GPL-3.0",
               "--attribution",
               "English to Bangla meanings from Minhas Kamal's BengaliDictionary "
               "dataset (BengaliDictionary_93.csv), licensed GPL-3.0. "
               "Source: https://github.com/MinhasKamal/BengaliDictionary "
               "The GPL-3.0 licence text is in LICENSE.txt in this pack; "
               "this pack is a separate download and is not part of the LangPlayer app.",
               "--update-url", a.update_url]
        if a.license_file:
            cmd += ["--license-file", a.license_file]
        subprocess.run(cmd, check=True)
    multi = sum(1 for w, _ in rows if " " in w)
    print(f"audit: {stats}, headwords {len(rows)}, multiword {multi}")

if __name__ == "__main__":
    main()
