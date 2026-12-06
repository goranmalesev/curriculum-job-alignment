"""Priprema radnih fajlova za ručno označavanje (zlatni skup za Ivanu).

Predmet: Service Oriented Architectures (E2E40N). Oglasi: 20 od 35 sa HelloWorld.rs.

Oglasi se NE biraju po rezultatima sistema (to bi namestilo test sistemu), nego kao kod Ivane:
srazmerno po vrsti posla, slučajno, sa semenom 0. Podela razvoj/test: 6 / 14.

Pokretanje (iz foldera pipeline/):
    python -m istrazivanje.pripremi_zlatni_skup
"""

import json
import random
import re
from pathlib import Path

import pandas as pd

SEME = 0
BROJ_OGLASA = 20
BROJ_RAZVOJ = 6
PREDMET = "E2E40N"
IZLAZ = Path("zlatni_skup_SOA")

# Vrsta posla, određena ručno po nazivu oglasa (ne po izlazu sistema).
VRSTA_POSLA = {
    "razvoj softvera": ["O001", "O006", "O007", "O009", "O010", "O011", "O012", "O014", "O015",
                        "O016", "O017", "O019", "O020", "O021", "O025"],
    "podaci": ["O005", "O008", "O013", "O035"],
    "infrastruktura, devops, bezbednost": ["O004", "O018", "O027", "O028", "O029", "O030", "O031", "O032"],
    "testiranje (QA)": ["O003", "O022", "O023", "O024", "O026"],
    "ostalo": ["O002", "O033", "O034"],
}


def srazmerno(grupe: dict, ukupno: int) -> dict:
    """Koliko oglasa iz svake grupe (metoda najvećeg ostatka)."""
    n = sum(len(v) for v in grupe.values())
    tacno = {g: len(v) * ukupno / n for g, v in grupe.items()}
    broj = {g: int(x) for g, x in tacno.items()}
    for g in sorted(tacno, key=lambda g: tacno[g] - broj[g], reverse=True)[: ukupno - sum(broj.values())]:
        broj[g] += 1
    return broj


def izaberi_oglase() -> pd.DataFrame:
    rng = random.Random(SEME)
    redovi = []
    for grupa, k in srazmerno(VRSTA_POSLA, BROJ_OGLASA).items():
        for oid in sorted(rng.sample(VRSTA_POSLA[grupa], k)):
            redovi.append({"oglas_id": oid, "vrsta_posla": grupa})
    izbor = pd.DataFrame(redovi)
    razvoj = set(rng.sample(list(izbor["oglas_id"]), BROJ_RAZVOJ))
    izbor["dio"] = ["razvoj" if o in razvoj else "test" for o in izbor["oglas_id"]]
    return izbor


def doc_id_oglasa(link: str) -> str:
    return "helloworld_oglasi:" + re.search(r"/(\d+)/?$", link).group(1)


def main():
    oglasi = pd.read_csv("data/oglasi.csv", dtype=str).fillna("")
    predmet = next(p for p in json.load(open("data/predmeti_ra.json", encoding="utf-8")) if p["id"] == PREDMET)

    izbor = izaberi_oglase().merge(oglasi, left_on="oglas_id", right_on="id")
    izbor["doc_id"] = izbor["link"].map(doc_id_oglasa)

    (IZLAZ / "1_zlatni_skup").mkdir(parents=True, exist_ok=True)
    (IZLAZ / "3_tekstovi" / "oglasi").mkdir(parents=True, exist_ok=True)
    (IZLAZ / "3_tekstovi" / "nastavni_list").mkdir(parents=True, exist_ok=True)
    (IZLAZ / "3_tekstovi" / "materijali").mkdir(parents=True, exist_ok=True)

    # Spisak izabranih oglasa sa podelom razvoj/test.
    izbor[["doc_id", "oglas_id", "naziv", "firma", "vrsta_posla", "dio", "link", "datum"]].to_csv(
        IZLAZ / "1_zlatni_skup" / "oglasi_izbor.csv", index=False, encoding="utf-8")

    # Tekstovi oglasa, u istom obliku kao kod Ivane.
    delovi = [f"# Oglasi za anotaciju ({len(izbor)})\n"]
    for _, r in izbor.iterrows():
        delovi.append(f"## {r['doc_id']}\n\n**{r['naziv']} - {r['firma']}**  \n{r['link']}  \n"
                      f"preuzeto: {r['datum']}\n\n{r['tekst'].strip()}\n")
    (IZLAZ / "3_tekstovi" / "oglasi" / "oglasi_tekstovi.md").write_text("\n".join(delovi), encoding="utf-8")

    # Nastavni list.
    ishodi = predmet["ishodi"] if isinstance(predmet["ishodi"], str) else "\n".join(predmet["ishodi"])
    (IZLAZ / "3_tekstovi" / "nastavni_list" / f"nastavni_list_{PREDMET}.txt").write_text(
        f"{predmet['naziv']} ({PREDMET})\nIzvor: {predmet['izvor']}\n\nOpis:\n{predmet['opis']}\n\n"
        f"Ishodi:\n{ishodi}\n\nSadržaj:\n{predmet['sadrzaj']}\n\nLiteratura:\n{predmet['literatura']}\n",
        encoding="utf-8")

    # Materijali: jedan fajl po predavanju/vežbi (oznake [vrsta: ime] u tekstu).
    komadi = re.split(r"^\[([^\]:]+): ([^\]]+)\]\n", predmet["materijali"], flags=re.M)
    for i, (vrsta, ime, tekst) in enumerate(zip(komadi[1::3], komadi[2::3], komadi[3::3]), start=1):
        (IZLAZ / "3_tekstovi" / "materijali" / f"{vrsta}__{i:02d}_{ime}.txt").write_text(tekst.strip() + "\n",
                                                                                        encoding="utf-8")

    # Radni fajl za izdvajanje: po jedan prazan red za svaki dokument, ostale redove dodaješ sam.
    kolone = ["doc_id", "naziv", "tip", "esco_uri", "veza", "esco_prihvatljivi", "dokaz", "izvor_fajl", "napomena"]
    docs = [f"ftn:{PREDMET}", f"materijali:{PREDMET}", *izbor["doc_id"]]
    pd.DataFrame([{k: (d if k == "doc_id" else "") for k in kolone} for d in docs]).to_csv(
        IZLAZ / "1_zlatni_skup" / "izdvajanje.csv", index=False, encoding="utf-8")

    print(izbor[["oglas_id", "doc_id", "naziv", "vrsta_posla", "dio"]].to_string(index=False))
    print(f"\nUpisano u {IZLAZ}/")


def pripremi_podatke():
    """Ulaz za pipeline samo sa SOA predmetom i izabranih 20 oglasa (data/zlatni_soa/)."""
    izbor = pd.read_csv(IZLAZ / "1_zlatni_skup" / "oglasi_izbor.csv", dtype=str)
    oglasi = pd.read_csv("data/oglasi.csv", dtype=str).fillna("")
    predmeti = [p for p in json.load(open("data/predmeti_ra.json", encoding="utf-8")) if p["id"] == PREDMET]
    folder = Path("data/zlatni_soa")
    folder.mkdir(parents=True, exist_ok=True)
    oglasi[oglasi["id"].isin(izbor["oglas_id"])].to_csv(folder / "oglasi.csv", index=False, encoding="utf-8")
    with open(folder / "predmeti.json", "w", encoding="utf-8") as f:
        json.dump(predmeti, f, ensure_ascii=False, indent=1)
    print(f"Upisano u {folder}/: {len(predmeti)} predmet, {oglasi['id'].isin(izbor['oglas_id']).sum()} oglasa")


if __name__ == "__main__":
    import sys
    if "--podaci" in sys.argv:
        pripremi_podatke()
    else:
        main()
