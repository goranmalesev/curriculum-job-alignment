"""Analiza od oglasa ka kurikulumu, za svih 35 oglasa (preporuka sa konsultacija 30.12.2026).

Profesor: „Krećemo od oglasa i gledamo da li se to radi na smeru. [...] Identifikuješ, jedan po jedan,
kvalitativno, za sve oglase, koliko ima traženih veština koje bi kurikulum trebalo da pokrije, a nije.
A zašto? [...] ona fali, ali nije to fokus tog studijskog programa."

Koraci:
    python -m istrazivanje.analiza_oglasa tabele     # tabele po oglasu i po predmetu + obrazac za ocenu jaza
    (u analiza_jaza/ocena_jaza.md za svaku veštinu koja fali upisati kategoriju J / F / N / G)
    python -m istrazivanje.analiza_oglasa oceni      # zbirna tabela po oglasima i ukupno

Kategorije za veštinu koju oglas traži, a sistem kaže da je kurikulum ne pokriva:
    J  pravi jaz: stručna veština u fokusu smera (računarstvo, softversko inženjerstvo), a ne uči se
    F  van fokusa smera: drugo inženjersko ili domensko znanje (npr. elektromehanika, finansije, iGaming)
    N  nije tvrda kompetencija ili je preopšte da bi se ocenilo (npr. „Tooling“, „Backend development“)
    G  greška sistema: kurikulum to ipak uči (npr. strukture podataka), sistem nije prepoznao

Tekstovi oglasa i materijala ostaju lokalno; u fajlovima su samo nazivi veština i oznake oglasa.
"""

import argparse
from pathlib import Path

import pandas as pd

FOLDER = Path("analiza_jaza")
KATEGORIJE = {
    "J": "pravi jaz (u fokusu smera, ne uči se)",
    "F": "van fokusa smera",
    "N": "nije tvrda kompetencija / preopšte",
    "G": "greška sistema (ipak se uči)",
}


def _ucitaj(rezultati: Path):
    vo = pd.read_csv(rezultati / "vestine_oglasa.csv", dtype=str).fillna("")
    vo["pokriveno"] = vo["pokriveno"].str.lower().eq("true")
    vo["naziv"] = vo["esco_naziv"].where(vo["esco_naziv"] != "", vo["vestina"])
    og = pd.read_csv(rezultati / "oglasi.csv", dtype=str).fillna("")
    return vo, og.set_index("id")


def _md(df: pd.DataFrame) -> str:
    kol = list(df.columns)
    redovi = ["| " + " | ".join(kol) + " |", "|" + "---|" * len(kol)]
    redovi += ["| " + " | ".join(str(v).replace("|", "/") for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(redovi)


def tabele(a):
    rez = Path(a.rezultati)
    vo, og = _ucitaj(rez)
    FOLDER.mkdir(exist_ok=True)

    # 1. Po oglasu: šta traži, šta se uči (na kom predmetu), šta fali.
    zbir, delovi = [], [f"# Od oglasa ka kurikulumu ({rez})\n",
                         "Za svaki oglas: stručne veštine koje traži (posle predfiltera), da li ih kurikulum uči i na kom predmetu.\n"]
    for oid, g in vo.groupby("oglas_id", sort=True):
        g = g.drop_duplicates("naziv")
        pokr, fali = g[g["pokriveno"]], g[~g["pokriveno"]]
        zbir.append({"oglas": oid, "naziv": og.loc[oid, "naziv"] if oid in og.index else "",
                     "firma": og.loc[oid, "firma"] if oid in og.index else "", "traži": len(g),
                     "uči se": len(pokr), "fali": len(fali), "pokrivenost": f"{len(pokr) / len(g):.0%}"})
        delovi += [f"## {oid}: {zbir[-1]['naziv']} ({zbir[-1]['firma']})\n",
                   f"Traži {len(g)} stručnih veština; kurikulum uči {len(pokr)}, fali {len(fali)}.\n",
                   _md(pd.DataFrame({"veština": g["naziv"],
                                     "uči se na predmetu": g["predmet"].where(g["pokriveno"], "**FALI**")})), ""]
    zbir = pd.DataFrame(zbir)
    delovi.insert(2, _md(zbir) + "\n")
    (FOLDER / "tabela_oglasa.md").write_text("\n".join(delovi), encoding="utf-8")
    zbir.to_csv(FOLDER / "tabela_oglasa.csv", index=False)

    # 2. Po predmetu: koje tražene veštine predmet pokriva i u koliko oglasa.
    delovi = [f"# Po predmetu: koje veštine iz oglasa pokriva ({rez})\n"]
    pokr = vo[vo["pokriveno"]].assign(predmet=lambda d: d["predmet"].str.split(", ")).explode("predmet")
    for pred, g in pokr.groupby("predmet"):
        t = (g.groupby("naziv")["oglas_id"].nunique().sort_values(ascending=False)
             .rename("oglasa").reset_index().rename(columns={"naziv": "veština"}))
        delovi += [f"## {pred}\n", f"Pokriva {len(t)} traženih veština, u {g['oglas_id'].nunique()} oglasa.\n", _md(t), ""]
    (FOLDER / "tabela_predmeta.md").write_text("\n".join(delovi), encoding="utf-8")

    # 2b. Oglasi za čitanje pri oceni: ceo tekst oglasa, a ispod njega šta sistem kaže da fali.
    #     Samo za lokalnu upotrebu (tuđi tekstovi), ne ide u rad.
    og_puni = pd.read_csv(Path(a.oglasi), dtype=str).fillna("")
    delovi = ["# Oglasi za čitanje (lokalno, ne objavljivati)\n"]
    for r in og_puni.itertuples():
        f = vo[(vo["oglas_id"] == r.id) & ~vo["pokriveno"]]["naziv"].drop_duplicates()
        delovi += [f"## {r.id}: {r.naziv} ({r.firma})\n", f"{r.link}\n",
                   "**Sistem kaže da fali:** " + (", ".join(f) if len(f) else "ništa") + "\n",
                   r.tekst, "\n---\n"]
    (FOLDER / "oglasi_za_citanje.md").write_text("\n".join(delovi), encoding="utf-8")

    # 3. Obrazac za kvalitativnu ocenu jaza: svaka veština koja fali, jednom, sa oglasima u kojima se traži.
    obrazac = FOLDER / "ocena_jaza.md"
    if obrazac.exists() and not a.prepisi:
        print(f"{obrazac} već postoji (možda je već ocenjen); za novi dodati --prepisi.")
    else:
        fali = (vo[~vo["pokriveno"]].groupby("naziv")["oglas_id"]
                .agg(lambda s: sorted(set(s))).reset_index())
        fali["n"] = fali["oglas_id"].str.len()
        fali = fali.sort_values(["n", "naziv"], ascending=[False, True])
        uvod = ["# Ocena jaza: zašto fali ono što fali\n",
                "Za svaku veštinu koju oglas traži, a sistem kaže da je kurikulum ne uči, zameni `?` jednim slovom:\n"]
        uvod += [f"- **{k}**: {v}" for k, v in KATEGORIJE.items()]
        uvod += ["", "Menjaj samo oznaku na početku reda. Kad završiš: `python -m istrazivanje.analiza_oglasa oceni`\n"]
        redovi = [f"- ? · {r.naziv}   ({r.n} oglasa: {', '.join(r.oglas_id)})" for r in fali.itertuples()]
        obrazac.write_text("\n".join(uvod + redovi) + "\n", encoding="utf-8")
        print(f"Obrazac: {obrazac} ({len(fali)} veština)")
    print(f"Tabele: {FOLDER / 'tabela_oglasa.md'}, {FOLDER / 'tabela_predmeta.md'}")


def _procitaj_ocene() -> dict:
    ocene = {}
    for red in (FOLDER / "ocena_jaza.md").read_text(encoding="utf-8").splitlines():
        if red.startswith("- ") and " · " in red:
            oznaka, ostatak = red[2:].split(" · ", 1)
            ocene[ostatak.rsplit("   (", 1)[0].strip()] = oznaka.strip().upper()
    return ocene


def oceni(a):
    rez = Path(a.rezultati)
    vo, og = _ucitaj(rez)
    ocene = _procitaj_ocene()
    neoc = [k for k, v in ocene.items() if v not in KATEGORIJE]
    fali = vo[~vo["pokriveno"]].drop_duplicates(["oglas_id", "naziv"]).copy()
    fali["kat"] = fali["naziv"].map(ocene).fillna("?")

    zbir = []
    for oid, g in vo.drop_duplicates(["oglas_id", "naziv"]).groupby("oglas_id"):
        f = fali[fali["oglas_id"] == oid]
        broj = f["kat"].value_counts()
        relevantno = len(g) - broj.get("F", 0) - broj.get("N", 0)   # ono što bi kurikulum trebalo da pokrije
        uci = int(g["pokriveno"].sum()) + broj.get("G", 0)
        zbir.append({"oglas": oid, "naziv": og.loc[oid, "naziv"] if oid in og.index else "",
                     "traži": len(g), "sistem: uči se": int(g["pokriveno"].sum()),
                     **{k: int(broj.get(k, 0)) for k in KATEGORIJE},
                     "pokrivenost u fokusu smera": f"{uci / relevantno:.0%}" if relevantno else "–",
                     "pravi jaz": ", ".join(sorted(f.loc[f["kat"] == "J", "naziv"]))})
    zbir = pd.DataFrame(zbir)
    zbir.to_csv(rez / "analiza_jaza.csv", index=False)
    # Za aplikaciju: kategorija svake veštine koja fali (samo naziv veštine i oznaka, bez teksta oglasa).
    pd.DataFrame({"vestina": list(ocene), "kategorija": list(ocene.values())}).to_csv(
        rez / "analiza_jaza_kategorije.csv", index=False)

    uk = fali.drop_duplicates("naziv")["kat"].value_counts()
    po_oglasima = fali["kat"].value_counts()
    tekst = ["# Analiza jaza: od oglasa ka kurikulumu\n",
             f"- oglasa: {len(zbir)}; neocenjenih veština: {len(neoc)}",
             f"- veština koje sistem vodi kao „fali“: {fali['naziv'].nunique()} različitih, {len(fali)} pojavljivanja u oglasima\n",
             "| kategorija | različitih veština | pojavljivanja u oglasima |", "|---|---|---|"]
    tekst += [f"| {v} ({k}) | {int(uk.get(k, 0))} | {int(po_oglasima.get(k, 0))} |" for k, v in KATEGORIJE.items()]
    tekst += ["", "Pravi jaz (J), po broju oglasa:\n"]
    j = fali[fali["kat"] == "J"].groupby("naziv")["oglas_id"].nunique().sort_values(ascending=False)
    tekst += [f"- {n} ({b})" for n, b in j.items()]
    tekst += ["", "## Po oglasu\n", _md(zbir), ""]
    (FOLDER / "ocena.md").write_text("\n".join(tekst), encoding="utf-8")
    print("\n".join(tekst[:12 + len(KATEGORIJE)]))
    print(f"\nCela tabela: {FOLDER / 'ocena.md'}; za aplikaciju: {rez / 'analiza_jaza.csv'}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("korak", choices=["tabele", "oceni"])
    p.add_argument("--rezultati", default="rezultati/ra15_E1_llm_isto")
    p.add_argument("--prepisi", action="store_true")
    p.add_argument("--oglasi", default="data/oglasi.csv")
    a = p.parse_args()
    {"tabele": tabele, "oceni": oceni}[a.korak](a)


if __name__ == "__main__":
    main()
