"""Merenje sistema na zlatnom skupu u Ivaninom formatu (izdvajanje.csv + uparivanje.csv).

Poređenje ide po ESCO URI-ju (kao što format traži), ne po nazivu:
- red zlatnog skupa je „pronađen“ ako sistem u istom dokumentu ima veštinu čiji je URI
  glavni URI tog reda ili jedan od `esco_prihvatljivi`;
- redovi bez ESCO pojma se ne mogu porediti po URI-ju, pa se samo prebroje.

Uparivanje se NE svodi na da/ne: prikazuje se tabela „odnos u zlatnom skupu“ ×
„šta je sistem rekao“ (pokriveno / nije pokriveno / nije ni izvukao veštinu).

Pokretanje (iz foldera pipeline/):
    python -m istrazivanje.pripremi_zlatni_skup --podaci     # jednom: data/zlatni_soa/
    python -m istrazivanje.evaluacija_zlatni --config config_soa.yaml
"""

import argparse
from pathlib import Path

import pandas as pd
import yaml

from engine.pipeline import pokreni

ODNOSI = ["pokriveno", "djelimicno", "preduslov", "nije_pokriveno"]


def ucitaj_zlatni(folder: str) -> dict:
    f = Path(folder) / "1_zlatni_skup"
    citaj = lambda ime: pd.read_csv(f / ime, dtype=str).fillna("")
    return {"izdvajanje": citaj("izdvajanje.csv"), "uparivanje": citaj("uparivanje.csv"),
            "izbor": citaj("oglasi_izbor.csv")}


def _prihvatljivi(red) -> set:
    uri = {red["esco_uri"]} if red["esco_uri"] else set()
    return uri | {u.strip() for u in red.get("esco_prihvatljivi", "").split(";") if u.strip()}


def izdvajanje(zlatni: pd.DataFrame, sistem_uri: dict) -> dict:
    """Odziv i preciznost izdvajanja po URI-ju. sistem_uri: doc_id -> skup URI-ja sistema."""
    sa_uri = zlatni[zlatni["esco_uri"] != ""]
    pronadjeno, svi_prihv = [], {}
    for _, r in sa_uri.iterrows():
        prihv = _prihvatljivi(r)
        svi_prihv.setdefault(r["doc_id"], set()).update(prihv)
        pronadjeno.append(bool(prihv & sistem_uri.get(r["doc_id"], set())))
    docs = set(zlatni["doc_id"])
    sistem_ukupno = sum(len(sistem_uri.get(d, set())) for d in docs)
    sistem_tacno = sum(len(sistem_uri.get(d, set()) & svi_prihv.get(d, set())) for d in docs)
    return {
        "zlatnih_redova": len(zlatni),
        "bez_esco_pojma": int((zlatni["esco_uri"] == "").sum()),
        "odziv": round(sum(pronadjeno) / len(pronadjeno), 3) if pronadjeno else 0.0,
        "preciznost": round(sistem_tacno / sistem_ukupno, 3) if sistem_ukupno else 0.0,
        "sistem_uri": sistem_ukupno,
        "_pronadjeno": pronadjeno,
    }


def uparivanje(upar: pd.DataFrame, sistem: pd.DataFrame) -> pd.DataFrame:
    """Za svaki red zlatnog uparivanja (sa URI-jem): šta je sistem rekao."""
    redovi = []
    for _, r in upar[upar["esco_uri"] != ""].iterrows():
        s = sistem[(sistem["doc_id"] == r["doc_id"]) & (sistem["esco_uri"].isin(_prihvatljivi(r)))]
        if s.empty:
            kaze = "nije izvukao"
        else:
            kaze = "pokriveno" if s["pokriveno"].any() else "nije pokriveno"
        redovi.append({"doc_id": r["doc_id"], "naziv": r["naziv"], "dio": r["dio"],
                       "odnos": r["odnos"], "sistem": kaze})
    return pd.DataFrame(redovi)


def proceni(tabele: dict, z: dict) -> dict:
    mapa = dict(zip(z["izbor"]["oglas_id"], z["izbor"]["doc_id"]))
    vo = tabele["vestine_oglasa"].assign(doc_id=lambda d: d["oglas_id"].map(mapa))
    vo = vo[vo["doc_id"].notna() & (vo["esco_uri"].fillna("") != "")]
    vp = tabele["vestine_predmeta"]
    vp = vp[vp["esco_uri"].fillna("") != ""]

    sistem_uri = {d: set(g["esco_uri"]) for d, g in vo.groupby("doc_id")}
    predmet = z["izdvajanje"][~z["izdvajanje"]["doc_id"].str.contains("_oglasi:")]
    uri_predmeta = set(vp["esco_uri"])
    # Sistem ne razdvaja nastavni list i materijale, pa se predmet meri kao celina.
    predmet = predmet.assign(doc_id="predmet")
    rez = {"predmet": izdvajanje(predmet, {"predmet": uri_predmeta})}

    izd_oglasi = z["izdvajanje"][z["izdvajanje"]["doc_id"].str.contains("_oglasi:")]
    dio = dict(zip(z["izbor"]["doc_id"], z["izbor"]["dio"]))
    for deo in ["razvoj", "test"]:
        rez[f"oglasi_{deo}"] = izdvajanje(izd_oglasi[izd_oglasi["doc_id"].map(dio) == deo], sistem_uri)
    rez["uparivanje"] = uparivanje(z["uparivanje"], vo)
    return rez


def ispisi(rez: dict):
    print("\n=== Izdvajanje (po ESCO URI-ju) ===")
    for ime in ["predmet", "oglasi_razvoj", "oglasi_test"]:
        m = rez[ime]
        print(f"{ime:14s} odziv {m['odziv']:.0%}  preciznost {m['preciznost']:.0%}   "
              f"(zlatnih redova {m['zlatnih_redova']}, od toga bez ESCO pojma {m['bez_esco_pojma']}; "
              f"sistem dao {m['sistem_uri']} URI-ja)")
    u = rez["uparivanje"]
    for deo in ["razvoj", "test"]:
        t = pd.crosstab(u[u["dio"] == deo]["odnos"], u[u["dio"] == deo]["sistem"])
        t = t.reindex(index=ODNOSI, columns=["pokriveno", "nije pokriveno", "nije izvukao"], fill_value=0)
        print(f"\n=== Uparivanje, deo '{deo}': odnos u zlatnom skupu (redovi) × šta je sistem rekao (kolone) ===")
        print(t.to_string())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config_soa.yaml")
    p.add_argument("--zlatni", default="zlatni_skup_SOA")
    a = p.parse_args()
    with open(a.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    tabele = pokreni(cfg)
    rez = proceni(tabele, ucitaj_zlatni(a.zlatni))
    ispisi(rez)
    izlaz = Path("rezultati") / cfg["naziv_pokretanja"] / "evaluacija_uparivanje.csv"
    rez["uparivanje"].to_csv(izlaz, index=False, encoding="utf-8")
    print(f"\nDetalji po redovima: {izlaz}")


if __name__ == "__main__":
    main()
