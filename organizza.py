#!/usr/bin/env python3
"""
OrientIAmoci - organizzatore delle immagini dei ragazzi.

Struttura prodotta:
    classi/<CLASSE>/<Nome>-<Soprannome>.png     (soprannome facoltativo)
    classi/manifest.js                           (letto da index.html)

Uso:
  1) Importare immagini nuove da una cartella con un elenco CSV:
        python3 organizza.py importa CARTELLA_IMMAGINI --elenco elenco.csv

     elenco.csv (separatore ; oppure ,) con intestazione:
        file;classe;nome;soprannome;frase
        IMG_0012.png;3A;Mario Rossi;Il Bomber;Passami la palla!
        IMG_0013.png;3A;Giulia Bianchi;;

     Le frasi tipiche finiscono in classi/<CLASSE>/frasi.csv (file;frase),
     che si può modificare anche a mano (es. con Excel).

  2) Rigenerare solo il manifest dopo aver messo/rinominato file a mano:
        python3 organizza.py aggiorna
"""
import argparse
import csv
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parent
CLASSI = RADICE / "classi"
ESTENSIONI = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
LATO_MAX = 1600  # px: le immagini più grandi vengono ridimensionate (nitide anche nello zoom)


def pulisci(testo: str) -> str:
    """'Mario Rossi' -> 'Mario_Rossi' (niente accenti, niente caratteri strani)."""
    testo = unicodedata.normalize("NFKD", testo.strip())
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    testo = re.sub(r"[^A-Za-z0-9' ]+", " ", testo).replace("'", "")
    return re.sub(r"\s+", "_", testo.strip())


def nome_file(nome: str, soprannome: str, est: str) -> str:
    base = pulisci(nome)
    if soprannome and soprannome.strip():
        base += "-" + pulisci(soprannome)
    return base + est


def leggi_frasi(cartella: Path) -> dict:
    f = cartella / "frasi.csv"
    if not f.is_file():
        return {}
    testo = f.read_text(encoding="utf-8-sig")
    sep = ";" if testo.count(";") >= testo.count(",") else ","
    return {(r.get("file") or "").strip(): (r.get("frase") or "").strip()
            for r in csv.DictReader(testo.splitlines(), delimiter=sep)}


def scrivi_frasi(cartella: Path, frasi: dict) -> None:
    with open(cartella / "frasi.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["file", "frase"])
        for nome in sorted(frasi):
            w.writerow([nome, frasi[nome]])


def copia_immagine(sorgente: Path, destinazione: Path) -> None:
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    if sorgente.suffix.lower() == ".svg":
        shutil.copy2(sorgente, destinazione)
        return
    try:
        from PIL import Image
    except ImportError:
        shutil.copy2(sorgente, destinazione)
        return
    with Image.open(sorgente) as img:
        img.thumbnail((LATO_MAX, LATO_MAX))
        if destinazione.suffix.lower() in {".jpg", ".jpeg"}:
            img = img.convert("RGB")
        img.save(destinazione)


def importa(cartella: Path, elenco: Path) -> None:
    testo = elenco.read_text(encoding="utf-8-sig")
    sep = ";" if testo.count(";") >= testo.count(",") else ","
    righe = list(csv.DictReader(testo.splitlines(), delimiter=sep))
    if not righe:
        sys.exit("L'elenco è vuoto.")
    errori = 0
    for r in righe:
        r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
        src = cartella / r.get("file", "")
        if not src.is_file():
            print(f"  ! file non trovato: {src.name}")
            errori += 1
            continue
        classe = pulisci(r.get("classe", "")) or "senza_classe"
        nome = r.get("nome", "") or src.stem
        dest = CLASSI / classe / nome_file(nome, r.get("soprannome", ""), src.suffix.lower())
        copia_immagine(src, dest)
        if r.get("frase"):
            frasi = leggi_frasi(dest.parent)
            frasi[dest.name] = r["frase"]
            scrivi_frasi(dest.parent, frasi)
        print(f"  ✓ {src.name}  ->  {dest.relative_to(RADICE)}")
    aggiorna()
    if errori:
        print(f"\nAttenzione: {errori} file non trovati.")


def leggi_nome(file: Path) -> tuple[str, str]:
    nome, _, soprannome = file.stem.partition("-")
    return nome.replace("_", " "), soprannome.replace("_", " ")


def aggiorna() -> None:
    dati = {}
    if CLASSI.is_dir():
        for cartella in sorted(p for p in CLASSI.iterdir() if p.is_dir()):
            ragazzi = []
            frasi = leggi_frasi(cartella)
            for f in sorted(cartella.iterdir()):
                if f.suffix.lower() not in ESTENSIONI:
                    continue
                nome, soprannome = leggi_nome(f)
                ragazzi.append({
                    "nome": nome,
                    "soprannome": soprannome,
                    "frase": frasi.get(f.name, ""),
                    "img": f"classi/{cartella.name}/{f.name}",
                })
            if ragazzi:
                dati[cartella.name.replace("_", " ")] = ragazzi
    js = ("// File generato da organizza.py - non modificare a mano.\n"
          "window.CLASSI = " + json.dumps(dati, ensure_ascii=False, indent=2) + ";\n")
    (CLASSI / "manifest.js").write_text(js, encoding="utf-8")
    totale = sum(len(v) for v in dati.values())
    print(f"Manifest aggiornato: {len(dati)} classi, {totale} ragazzi.")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    imp = sub.add_parser("importa", help="importa immagini da una cartella usando un elenco CSV")
    imp.add_argument("cartella", type=Path)
    imp.add_argument("--elenco", type=Path, required=True)
    sub.add_parser("aggiorna", help="rigenera classi/manifest.js")
    a = p.parse_args()
    if a.cmd == "importa":
        importa(a.cartella, a.elenco)
    else:
        aggiorna()


if __name__ == "__main__":
    main()
