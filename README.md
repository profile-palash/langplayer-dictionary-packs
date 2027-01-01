# LangPlayer dictionary packs

Offline dictionary packs for LangPlayer, as separate downloads. Packs are
data only (no code) and are never bundled in the LangPlayer app binary.

Install a pack in LangPlayer: Settings → Dictionary → Offline dictionary
packs → Install dictionary pack from file. Word lookups then use the pack
first and fall back to the online dictionary.

## Data and licence

Most pack data comes from Wiktionary via Wiktextract/kaikki.org and is
licensed CC BY-SA 4.0: attribution is inside every pack (`ATTRIBUTION.md`)
and packs must stay shareable under the same licence. FreeDict sources have
mixed licences per dictionary; a pack built from FreeDict must record that
dictionary's licence and attribution in its manifest before release.

The English to Bangla pack (`en-bn`) is different: English headwords with
Bangla meanings from Minhas Kamal's BengaliDictionary dataset
(https://github.com/MinhasKamal/BengaliDictionary), licensed GPL-3.0.
The licence text, attribution and source link are inside that pack
(`LICENSE.txt`, `ATTRIBUTION.md`, `pack.json`). It is a separate download,
like every pack, and is not part of the LangPlayer app. Build it with
`tools/build_en_bn_pack.py`.

## Building a pack

    python3 tools/build_dictionary_pack.py kaikki-es.jsonl langplayer-dict-es.lpdpack \
      --id es --name "Spanish dictionary" --language es --version 1.0.0 \
      --update-url https://raw.githubusercontent.com/profile-palash/langplayer-dictionary-packs/main/packs/es/latest.json

Each pack folder under `packs/<language>/` holds `latest.json`
(version, downloadUrl, sha256) used by LangPlayer's user-initiated update
check. Releases attach the `.lpdpack` files.

## Pack contract

New packs declare `kind: "dictionary-pack"` (with the older
`dictionary` kind kept as an alias), category, capabilities and
languages in `pack.json`, for LangPlayer's pluggable add-on core.
Already-published packs are unchanged and keep working; a pack is
only rebuilt when its data changes.
