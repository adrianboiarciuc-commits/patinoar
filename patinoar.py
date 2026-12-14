"""Anunta pe telefon cand apar sesiuni noi la Berceni Arena."""
import json
import os
import random
import re
import time
import urllib.request
from pathlib import Path

# SCHIMBA cu un nume greu de ghicit, acelasi ca in aplicatia ntfy
CANAL = os.environ.get("CANAL") or "patinoar-schimba-acest-nume-4821"
O_DATA = os.environ.get("O_DATA") == "1"  # pe GitHub: o singura verificare

PAGINA = "https://berceniarena.ro/rezervari-sesiuni-agrement/"
MEMORIE = Path(__file__).with_name("sesiuni_vazute.json")
TIPAR = re.compile(r"https://berceniarena\.ro/etn/rezervare-sesiune[^\"'\s<>#?]*")


def sesiuni():
    cerere = urllib.request.Request(
        f"{PAGINA}?t={int(time.time())}",  # evita o copie veche din cache
        headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(cerere, timeout=30) as raspuns:
        return set(TIPAR.findall(raspuns.read().decode("utf-8", "replace")))


def anunta(mesaj, link=PAGINA):
    cerere = urllib.request.Request(
        f"https://ntfy.sh/{CANAL}",
        data=mesaj.encode("utf-8"),
        headers={"Title": "Patinoar Berceni", "Priority": "urgent", "Click": link},
    )
    urllib.request.urlopen(cerere, timeout=30).close()


def nume(link):
    return link.rstrip("/").split("/")[-1].replace("-", " ")


def main():
    vazute = set(json.loads(MEMORIE.read_text())) if MEMORIE.exists() else None
    if not O_DATA or vazute is None:
        anunta("Monitorizarea a pornit. Daca vezi asta, notificarile merg.")
    while True:
        try:
            gasite = sesiuni()
            if vazute is None:  # prima rulare: doar retine ce exista
                vazute = set(gasite)
                print("Sesiuni existente:", len(gasite))
            for link in sorted(gasite - vazute):
                anunta(f"Sesiune noua: {nume(link)}", link)
                vazute.add(link)
                print("NOU:", link)
            MEMORIE.write_text(json.dumps(sorted(vazute)))
            print(time.strftime("%H:%M:%S"), "verificat,", len(gasite), "sesiuni pe pagina")
        except Exception as eroare:
            print(time.strftime("%H:%M:%S"), "eroare, incerc din nou:", eroare)
            if O_DATA:
                raise
        if O_DATA:
            return
        time.sleep(random.randint(100, 140))  # aproximativ la 2 minute


if __name__ == "__main__":
    main()
