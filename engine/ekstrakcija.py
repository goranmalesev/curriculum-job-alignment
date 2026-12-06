"""Korak 2 — izvlačenje veština iz teksta.

Dve tehnike (profesor je tražio da se tehnika izvlačenja preispita, pa ih poredimo):

1. recnik — traži ESCO nazive i sinonime direktno u tekstu.
   + jednostavno, besplatno, ne izmišlja
   − nalazi samo ono što je napisano istim rečima kao u ESCO-u (ESCO nema srpski!)

2. llm — LLM pročita tekst i vrati listu veština, uz citat iz teksta za svaku.
   + razume parafraze i srpski tekst
   − košta, može da izmisli (zato proveravamo citat)

Obe tehnike vraćaju isti oblik: lista rečnika {"vestina": ..., "citat": ...}.
"""

import pandas as pd

from .llm import LLM
from .tekst import normalizuj

import bisect

NAJKRACI_NAZIV = 4   # kraći nazivi („it“, „re“, „pr“, „rt“…) daju previše lažnih pogodaka u običnom tekstu

# Kratki nazivi koji su prave tehnologije: njih rečnik ipak traži.
DOZVOLJENI_KRATKI = {
    "c#", "c++", "css", "sql", "git", "ios", "php", "sap", "uml", "ux", "nlp", "etl", "crm", "gis",
    "ide", "iot", "ict", "dns", "lua", "gcc", "tls", "ssl", "db2", "awk", "tcl", "apl",
}

# Obične engleske reči koje su u ESCO-u nazivi veština, a u oglasima skoro nikad ne znače tu veštinu.
# Pravilo: reč sme da bude na ovoj listi samo ako je lažni pogodak viđen VAN test dela zlatnog skupa
# (u oglasima dela „razvoj“, u oglasima koji nisu u zlatnom skupu ili u predmetima koji nisu SOA).
# Reči „absorb“, „crafting“ i „purchase“ su izbačene 06.12.2026: javljale su se samo u test oglasima,
# pa bi njihovo filtriranje značilo podešavanje sistema na test skupu.
ZABRANJENI = {
    "lead", "call", "source", "plan", "clean", "be responsible", "detect", "securities", "turing",
}


def _rec_znak(z: str) -> bool:
    """Isto što i \\w u regularnim izrazima."""
    return z.isalnum() or z == "_"


def _recenica_oko(tekst: str, pocetak: int, kraj: int) -> str:
    """Rečenica ili red teksta u kom se nalazi pogodak (služi kao citat)."""
    levo = max(tekst.rfind(z, 0, pocetak) for z in ".\n;") + 1
    desni = [tekst.find(z, kraj) for z in ".\n;"]
    desno = min([d for d in desni if d != -1], default=len(tekst))
    return tekst[levo:desno].strip()


class RecnikEkstraktor:
    def __init__(self, esco: pd.DataFrame):
        # Svi nazivi (zvanični + sinonimi), duži imaju prednost, da „SQL Server“ pobedi „SQL“.
        nazivi = set()
        for _, red in esco.iterrows():
            for naziv in [red["preferredLabel"], *red["altLabels"].split("\n")]:
                naziv = normalizuj(naziv)
                if naziv in ZABRANJENI:
                    continue
                if len(naziv) >= NAJKRACI_NAZIV or naziv in DOZVOLJENI_KRATKI:
                    nazivi.add(naziv)
        self.nazivi = nazivi
        self.najduzi = max(map(len, nazivi))

    def izvuci(self, tekst: str) -> list[dict]:
        norm = normalizuj(tekst)
        n = len(norm)
        # Tekst se prolazi samo jednom: svaki deo koji počinje i završava se na granici reči
        # (isto kao (?<!\w)…(?!\w)) proverava se u skupu naziva.
        pocetci = [i for i in range(n) if i == 0 or not _rec_znak(norm[i - 1])]
        krajevi = [j for j in range(1, n + 1) if j == n or not _rec_znak(norm[j])]
        pogoci = {}                            # naziv -> lista (početak, kraj), redom kako se javljaju
        for i in pocetci:
            k = bisect.bisect_right(krajevi, i)
            while k < len(krajevi) and krajevi[k] - i <= self.najduzi:
                j = krajevi[k]
                if norm[i:j] in self.nazivi:
                    pogoci.setdefault(norm[i:j], []).append((i, j))
                k += 1

        zauzeto = [False] * n                  # da se isti deo teksta ne broji dvaput
        rezultat = []
        for naziv in sorted(pogoci, key=len, reverse=True):
            for pocetak, kraj in pogoci[naziv]:
                if any(zauzeto[pocetak:kraj]):
                    continue
                zauzeto[pocetak:kraj] = [True] * (kraj - pocetak)
                rezultat.append({"vestina": naziv, "citat": _recenica_oko(norm, pocetak, kraj)})
                break                          # dovoljan je jedan pogodak po nazivu
        return rezultat


PROMPT_LLM = """Iz sledećeg teksta izvuci sve veštine i znanja (tehnička znanja, alate, jezike, meke veštine).
Za svaku veštinu navedi i deo teksta iz kog si je izvukao, doslovno prepisan.
Ne dodaji veštine kojih nema u tekstu.

Odgovori samo JSON listom u obliku:
[{{"vestina": "...", "citat": "..."}}]

Tekst:
\"\"\"
{tekst}
\"\"\""""


def podeli_tekst(tekst: str, najvise: int = 6000) -> list[str]:
    """Deli tekst na delove do `najvise` karaktera, po redovima (da se rečenica ne preseče)."""
    delovi, trenutni = [], ""
    for red in tekst.split("\n"):
        if trenutni and len(trenutni) + len(red) + 1 > najvise:
            delovi.append(trenutni)
            trenutni = ""
        trenutni += red + "\n"
    if trenutni.strip():
        delovi.append(trenutni)
    return delovi


class LlmEkstraktor:
    def __init__(self, llm: LLM):
        if not llm.ukljucen:
            raise ValueError("Za ekstrakciju 'llm' treba podesiti llm.provider u config.yaml.")
        self.llm = llm
        self.odbaceno = 0                      # koliko veština je odbačeno jer citat nije iz teksta

    def izvuci(self, tekst: str) -> list[dict]:
        # Materijali predmeta imaju i preko 300.000 karaktera, pa se tekst šalje LLM-u u delovima.
        odgovor = []
        for deo in podeli_tekst(tekst):
            odgovor.extend(self.llm.pitaj_json(PROMPT_LLM.format(tekst=deo)))
        norm = normalizuj(tekst)
        rezultat = []
        for stavka in odgovor:
            citat = normalizuj(stavka.get("citat", ""))
            # Provera da LLM nije izmislio: citat mora stvarno da postoji u tekstu.
            if citat and citat in norm:
                rezultat.append({"vestina": stavka["vestina"].strip(), "citat": stavka["citat"]})
            else:
                self.odbaceno += 1
        return rezultat


def napravi_ekstraktor(tehnika: str, esco: pd.DataFrame, llm: LLM):
    if tehnika == "recnik":
        return RecnikEkstraktor(esco)
    if tehnika == "llm":
        return LlmEkstraktor(llm)
    raise ValueError(f"Nepoznata tehnika izvlačenja: {tehnika}")
