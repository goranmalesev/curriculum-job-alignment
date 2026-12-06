"""Istraživačko pitanje na zlatnom skupu: koji izvor obogaćivanja predmeta najviše pomaže?

Isti engine se pokreće za svaku kombinaciju
    nivo teksta o predmetu (V0 = naziv + opis, V1 = + ishodi, V2 = + sadržaj, V3 = + materijali)
    × put (A = preko ESCO-a, B = bez ESCO-a)
i meri na TEST delu zlatnog skupa (zlatni_skup_SOA/). Deo „razvoj“ se ne meri ovde:
on služi samo za podešavanje sistema.

Pokretanje (iz foldera pipeline/):
    python -m istrazivanje.eksperimenti_zlatni
    python -m istrazivanje.eksperimenti_zlatni --nivoi V2 V3 --putevi A

Rezultat: rezultati/eksperimenti_zlatni.csv (jedan red = jedno pokretanje).
"""

import argparse
import copy
from pathlib import Path

import pandas as pd
import yaml

from engine.pipeline import pokreni
from istrazivanje.evaluacija_zlatni import proceni, ucitaj_zlatni

IMA_VEZE = ["pokriveno", "djelimicno", "preduslov"]   # predmet bar delimično daje ovu kompetenciju


def mere_uparivanja(u: pd.DataFrame) -> dict:
    """Sažetak tabele uparivanja za test deo.

    tacno_pokriveno  = zlatni skup: predmet ima veze sa veštinom, sistem: pokriveno
    lazno_pokriveno  = zlatni skup: nije_pokriveno, sistem: pokriveno
    tacno_nije       = zlatni skup: nije_pokriveno, sistem: nije pokriveno
    propusteno       = zlatni skup: predmet ima veze, sistem: nije pokriveno ili nije ni izvukao
    """
    u = u[u["dio"] == "test"]
    ima = u["odnos"].isin(IMA_VEZE)
    pok = u["sistem"] == "pokriveno"
    return {
        "tacno_pokriveno": int((ima & pok).sum()),
        "lazno_pokriveno": int((~ima & pok).sum()),
        "tacno_nije": int((~ima & (u["sistem"] == "nije pokriveno")).sum()),
        "propusteno": int((ima & ~pok).sum()),
        "nije_izvukao": int((u["sistem"] == "nije izvukao").sum()),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config_soa.yaml")
    p.add_argument("--zlatni", default="zlatni_skup_SOA")
    p.add_argument("--nivoi", nargs="+", default=["V0", "V1", "V2", "V3"])
    p.add_argument("--putevi", nargs="+", default=["A", "B"])
    a = p.parse_args()

    with open(a.config, encoding="utf-8") as f:
        osnovni = yaml.safe_load(f)
    zlatni = ucitaj_zlatni(a.zlatni)

    redovi = []
    for put in a.putevi:
        for nivo in a.nivoi:
            cfg = copy.deepcopy(osnovni)
            cfg["nivo_predmeta"], cfg["put"] = nivo, put
            cfg["naziv_pokretanja"] = f"zlatni_{nivo}_put{put}"
            tabele = pokreni(cfg, snimi_rezultate=True, ispis=False)
            rez = proceni(tabele, zlatni)
            red = {
                "nivo": nivo, "put": put, "ekstrakcija": cfg["ekstrakcija"], "embedding": cfg["embedding_model"],
                "predmet_odziv": rez["predmet"]["odziv"], "predmet_preciznost": rez["predmet"]["preciznost"],
                "oglasi_test_odziv": rez["oglasi_test"]["odziv"],
                "oglasi_test_preciznost": rez["oglasi_test"]["preciznost"],
                **mere_uparivanja(rez["uparivanje"]),
            }
            redovi.append(red)
            print(f"{nivo} put {put}: predmet odziv {red['predmet_odziv']:.0%} / preciznost "
                  f"{red['predmet_preciznost']:.0%} | uparivanje (test): tačno pokriveno {red['tacno_pokriveno']}, "
                  f"lažno pokriveno {red['lazno_pokriveno']}, propušteno {red['propusteno']}")

    tabela = pd.DataFrame(redovi)
    Path("rezultati").mkdir(exist_ok=True)
    tabela.to_csv("rezultati/eksperimenti_zlatni.csv", index=False)
    print("\n" + tabela.to_string(index=False))
    print("\nTabela snimljena u rezultati/eksperimenti_zlatni.csv")


if __name__ == "__main__":
    main()
