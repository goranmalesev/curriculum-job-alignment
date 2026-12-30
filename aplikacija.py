"""Aplikacija: prikazuje rezultate pipeline-a korak po korak, onim redom kojim sistem radi.

Pokretanje:
    streamlit run aplikacija.py

Dve uloge (prekidač „Admin režim“ na vrhu bočnog menija):
  Korisnik (student)   Pretraga po veštini, Predmeti, Nov oglas; prikazuje se glavna varijanta sistema,
                       bez tehničkih detalja (ESCO pojmovi, pragovi, nivoi V0–V3)
  Admin (fakultet)     sve kartice ispod, izbor pokretanja i podešavanja
Prekidač nije zaštita pristupa (nema lozinke): služi da se prikaz prilagodi osobi koja ga koristi.

Kartice (admin) prate tok sistema:
  1. Ulaz         predmeti (tekst na izabranom nivou V0–V3) i oglasi
  2. Izvlačenje   veštine iz svakog teksta, sa citatom
  3. ESCO         koji ESCO pojam je dobila svaka veština
  4. Poređenje    koliko smer pokriva svaki oglas (oba smera mere)
  5. Za fakultet  jaz i kandidati za zastareo sadržaj
i još:
  Pretraga        upišeš veštinu: koji oglasi je traže i da li je predmet pokriva
  Predmeti        izabereš predmet: koje veštine razvija i kojim oglasima najviše pomaže
  Nov oglas       nalepiš tekst oglasa i sistem ga odmah obradi (ceo tok 1–4)
  Ocena sistema   rezultati merenja na zlatnom skupu
  Graf            isti rezultati kao RDF graf povezan sa ESCO-om (Semantički veb)
"""

import os
from pathlib import Path

import pandas as pd
import streamlit as st
import yaml

st.set_page_config(page_title="Kurikulum i oglasi", page_icon="🎓", layout="wide")

# Boje koraka toka (iste na traci toka i u naslovima kartica).
BOJE = ["#6366F1", "#0EA5E9", "#14B8A6", "#F59E0B", "#EC4899"]

st.markdown("""
<style>
/* zaglavlje */
.zaglavlje {background: linear-gradient(120deg, #4F46E5 0%, #0EA5E9 55%, #14B8A6 100%);
  color: white; padding: 22px 28px; border-radius: 16px; margin-bottom: 18px;
  box-shadow: 0 6px 20px rgba(79,70,229,.25);}
.zaglavlje h1 {color: white; margin: 0; font-size: 1.9rem; padding: 0;}
.zaglavlje p {margin: 4px 0 0 0; opacity: .92; font-size: 1rem;}
/* traka toka */
.tok {display: flex; align-items: stretch; gap: 8px; margin-bottom: 14px;}
.korak {flex: 1; background: white; border-radius: 14px; padding: 12px 14px;
  border-top: 5px solid var(--boja); box-shadow: 0 2px 10px rgba(15,23,42,.07);}
.korak .br {display: inline-block; width: 24px; height: 24px; line-height: 24px; text-align: center;
  border-radius: 50%; background: var(--boja); color: white; font-weight: 700; font-size: .8rem; margin-right: 6px;}
.korak .ime {font-weight: 600; color: #334155; font-size: .95rem;}
.korak .vr {font-size: 1.45rem; font-weight: 700; color: var(--boja); margin-top: 6px;}
.korak .opis {font-size: .8rem; color: #64748B;}
.strelica {align-self: center; font-size: 1.4rem; color: #94A3B8;}
/* mere (st.metric) kao bele kartice */
[data-testid="stMetric"] {background: white; border: 1px solid #E2E8F0; border-radius: 14px;
  padding: 12px 16px; box-shadow: 0 2px 8px rgba(15,23,42,.05);}
[data-testid="stMetricValue"] {color: #4F46E5;}
/* kartice (tabs) */
.stTabs [data-baseweb="tab-list"] {gap: 4px; background: white; padding: 6px; border-radius: 12px;
  box-shadow: 0 2px 8px rgba(15,23,42,.05);}
.stTabs [data-baseweb="tab"] {border-radius: 8px; padding: 6px 14px; font-weight: 600;}
.stTabs [aria-selected="true"] {background: #EEF2FF;}
/* bočni meni */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #EEF2FF 0%, #F0FDFA 100%);}
/* naslovi unutar kartica */
h3 {color: #312E81;}
/* tabele */
[data-testid="stDataFrame"] {border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(15,23,42,.05);}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- uloga
admin = st.sidebar.toggle("🛠️ Admin režim", key="admin",
                          help="Uključeno: prikaz za fakultet i autora sistema (svi koraci, jaz, ocena sistema, graf). "
                               "Isključeno: prikaz za studente (pretraga veština, predmeti, nov oglas).")
st.sidebar.caption("Uloga: **admin** (fakultet)" if admin else "Uloga: **korisnik** (student)")
st.sidebar.divider()

podnaslov = ("Koliko predmeti smera Računarstvo i automatika (FTN) pokrivaju veštine koje traže oglasi za posao"
             if admin else "Pronađi koje veštine traže poslodavci i u kojim predmetima ih učiš")
st.markdown('<div class="zaglavlje"><h1>🎓 Kurikulum ↔ oglasi za posao</h1>'
            f'<p>{podnaslov}</p></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- izbor pokretanja
sva_pokretanja = sorted(p.name for p in Path("rezultati").glob("*") if (p / "poklapanja.csv").exists())
if not sva_pokretanja:
    st.warning("Nema rezultata. Prvo pokreni: python pokreni.py")
    st.stop()

# Podrazumevano se prikazuje glavna varijanta iz merenja; ako je nema, pokretanje iz config.yaml.
# Glavna je E1 (konsultacije, tačka 1): embedding samo predlaže ESCO kandidate, odlučuje LLM;
# ima i najbolji F1 uparivanja na delu razvoj (0,50). Put B ostaje u admin delu kao poređenje.
GLAVNA_VARIJANTA = "esco_E1_llm_isto"
# Ista varijanta na svih 15 predmeta i 35 oglasa (config_ra5.yaml); kad postoji, nju vidi korisnik.
GLAVNA_SVI_PREDMETI = "ra15_E1_llm_isto"
# Rezervni plan (istrazivanje/presek.py): ista varijanta, samo predmeti čije je izvlačenje završeno.
GLAVNA_PRESEK = "ra_presek_E1_llm_isto"
try:
    with open("config.yaml", encoding="utf-8") as f:
        podrazumevano = yaml.safe_load(f)["naziv_pokretanja"]
except Exception:
    podrazumevano = None
for glavna in (GLAVNA_VARIJANTA, GLAVNA_PRESEK, GLAVNA_SVI_PREDMETI):   # poslednja koja postoji ima prednost
    if glavna in sva_pokretanja:
        podrazumevano = glavna
# U meniju su samo pokretanja potrebna za prikaz, sa razumljivim nazivima; ostala (eksperimenti,
# stare verzije) su iza prekidača „Prikaži sva pokretanja“.
ZA_PRIKAZ = {
    GLAVNA_SVI_PREDMETI: "⭐ Glavni rezultat · 15 predmeta RA, 35 oglasa",
    GLAVNA_VARIJANTA: "📏 Merenje · zlatni skup SOA (20 oglasa)",
    "esco_esi128_E1_llm_isto": "📏 Merenje · Ivanin skup ESI128 (neviđen test)",
    "esco_PB_put_b": "⚖️ Poređenje · Put B, bez ESCO-a (SOA)",
}
if GLAVNA_SVI_PREDMETI not in sva_pokretanja and GLAVNA_PRESEK in sva_pokretanja:
    try:
        _n = pd.read_csv(Path("rezultati") / GLAVNA_PRESEK / "vestine_predmeta.csv")["predmet_id"].nunique()
    except Exception:
        _n = "?"
    ZA_PRIKAZ = {GLAVNA_PRESEK: f"⭐ Glavni rezultat · {_n} od 15 predmeta RA, 35 oglasa", **ZA_PRIKAZ}
elif GLAVNA_SVI_PREDMETI not in sva_pokretanja:   # dok se glavno pokretanje ne završi
    ZA_PRIKAZ["helloworld35_5mat_mpnet"] = "⏳ Privremeno · 5 predmeta (starija verzija sistema)"
sva = admin and st.sidebar.toggle("Prikaži sva pokretanja (eksperimenti)", value=False)
pokretanja = sva_pokretanja if sva else [k for k in ZA_PRIKAZ if k in sva_pokretanja] or sva_pokretanja
indeks = pokretanja.index(podrazumevano) if podrazumevano in pokretanja else 0
# Korisnik uvek vidi glavnu varijantu; samo admin bira drugo pokretanje.
izbor = (st.sidebar.selectbox("Pokretanje", pokretanja, index=indeks, format_func=lambda k: ZA_PRIKAZ.get(k, k))
         if admin else pokretanja[indeks])
folder = Path("rezultati") / izbor

with open(folder / "config.yaml", encoding="utf-8") as f:
    cfg = yaml.safe_load(f)


def opis_esco_izbora(c: dict) -> str:
    if c.get("put") == "B":
        return "ne koristi se (Put B poredi nazive direktno)"
    l = c.get("llm_esco") or c["llm"]
    if not c.get("llm_za_esco", True) or l.get("provider", "none") == "none":
        return f"embedding, prag {c.get('prag_esco')}"
    nacin = "isto ili širi pojam" if c.get("esco_siri_pojam") else "isto značenje"
    kombinacija = ", embedding ima prednost iznad praga" if c.get("esco_hibrid") else ""
    return f"LLM ({l['model']}), {nacin}{kombinacija}"


def opis_izvlacenja(c: dict) -> str:
    if c["ekstrakcija"] == "recnik":
        return "rečnik (ESCO nazivi i sinonimi u tekstu)"
    return f"LLM ({c['llm']['model']}), sa proverom citata"


if admin:
    st.sidebar.markdown(
        f"**Podešavanja ovog pokretanja**\n\n"
        f"- Nivo teksta predmeta: **{cfg['nivo_predmeta']}**\n"
        f"- Izvlačenje: {opis_izvlacenja(cfg)}\n"
        f"- Izbor ESCO pojma: {opis_esco_izbora(cfg)}\n"
        f"- Poređenje: **Put {cfg['put']}**"
        + (" (isti ESCO pojam)" if cfg["put"] == "A" else f" (sličnost naziva ≥ {cfg.get('prag_b')})")
        + ("\n- Predfilter: " + ("samo tvrde kompetencije" if cfg.get("predfilter_definicija", "opste") == "tvrde"
                                 else "izbačeni opšti zahtevi (prva verzija)") if cfg.get("predfilter_oglasa") else "")
    )
    st.sidebar.caption("V0 = naziv + opis · V1 = + ishodi · V2 = + sadržaj · V3 = + nastavni materijali")
else:
    st.sidebar.markdown("**Kako da koristiš**\n\n"
                        "- 🔎 **Pretraga**: upiši veštinu (npr. *Docker*) i vidi koliko je oglasa traži i "
                        "u kom predmetu se uči.\n"
                        "- 📚 **Predmeti**: izaberi predmet i vidi koje veštine razvija i kojim oglasima pomaže.\n"
                        "- ➕ **Nov oglas**: nalepi oglas koji te zanima i vidi šta od traženog već učiš.")
    st.sidebar.caption("Rezultate daje automatski sistem i on ponekad greši: proveri citat uz svaku veštinu.")

# ---------------------------------------------------------------- podaci pokretanja
citaj = lambda ime: pd.read_csv(folder / ime, dtype={"oglas_id": str}).fillna("")
predmeti = citaj("predmeti.csv")
oglasi = pd.read_csv(folder / "oglasi.csv", dtype=str).fillna("")
vestine_p = citaj("vestine_predmeta.csv")
vestine_o = citaj("vestine_oglasa.csv")
poklapanja = citaj("poklapanja.csv")
jaz = citaj("jaz.csv")
zastareo = citaj("zastareo.csv")
for df in (vestine_p, vestine_o):
    df["pokriveno"] = df["pokriveno"].astype(str).eq("True") if "pokriveno" in df else False
oglasi["oznaka"] = oglasi["naziv"] + " — " + oglasi["firma"]
oznaka_oglasa = dict(zip(oglasi["id"], oglasi["oznaka"]))

# ---------------------------------------------------------------- traka toka
sa_esco_o = (vestine_o["esco_uri"] != "").mean() if len(vestine_o) else 0
koraci = [
    ("Ulaz", f"{len(predmeti)} · {len(oglasi)}", "predmeta · oglasa"),
    ("Izvlačenje", f"{len(vestine_p) + len(vestine_o)}", f"veština ({len(vestine_p)} iz predmeta)"),
    ("ESCO", f"{sa_esco_o:.0%}", "veština iz oglasa dobilo pojam"),
    ("Poređenje", f"{poklapanja['oglas_smer'].astype(float).mean():.0%}", "prosečna pokrivenost oglasa"),
    ("Rezultat", f"{len(jaz)} · {len(zastareo)}", "jaz · kandidati za zastareo"),
]
kartice = []
for i, (ime, vrednost, opis) in enumerate(koraci):
    kartice.append(f'<div class="korak" style="--boja:{BOJE[i]}"><span class="br">{i + 1}</span>'
                   f'<span class="ime">{ime}</span><div class="vr">{vrednost}</div>'
                   f'<div class="opis">{opis}</div></div>')
if admin:
    st.markdown('<div class="tok">' + '<div class="strelica">→</div>'.join(kartice) + '</div>',
                unsafe_allow_html=True)
else:
    m1, m2, m3 = st.columns(3)
    m1.metric("Predmeta", len(predmeti))
    m2.metric("Oglasa za posao", len(oglasi))
    m3.metric("Različitih veština u oglasima", vestine_o["vestina"].str.lower().nunique())

# Kartice po ulozi: korisnik vidi samo pretragu, predmete i nov oglas; admin vidi sve.
KARTICE = {"ulaz": "1 · Ulaz", "izv": "2 · Izvlačenje", "esco": "3 · ESCO", "por": "4 · Poređenje",
           "fak": "5 · Za fakultet", "pretraga": "🔎 Pretraga", "predmeti": "📚 Predmeti", "nov": "➕ Nov oglas",
           "ocena": "📊 Ocena sistema", "graf": "🕸️ Graf"}
ZA_KORISNIKA = ["pretraga", "predmeti", "nov"]
vidljive = list(KARTICE) if admin else ZA_KORISNIKA
T = dict(zip(vidljive, st.tabs([KARTICE[k] for k in vidljive])))

# ---------------------------------------------------------------- 1. ulaz
if admin:
    with T["ulaz"]:
        st.caption("Šta sistem dobija na ulazu. Tekst predmeta zavisi od nivoa (V0–V3), koji se bira u podešavanjima.")
        st.subheader("Predmeti")
        p = predmeti.assign(znakova=predmeti["tekst"].str.len())
        st.dataframe(p[["predmet_id", "naziv", "nivo", "znakova"]], hide_index=True, width="stretch")
        pred = st.selectbox("Pogledaj tekst predmeta", list(predmeti["naziv"]), key="ulaz_predmet")
        with st.expander("Tekst predmeta koji sistem vidi"):
            st.text(predmeti.loc[predmeti["naziv"] == pred, "tekst"].iloc[0][:20000])
        st.subheader("Oglasi")
        st.dataframe(oglasi[[k for k in ["id", "naziv", "firma", "lokacija", "nivo", "datum"] if k in oglasi]],
                     hide_index=True, width="stretch")

# ---------------------------------------------------------------- 2. izvlačenje
if admin:
    with T["izv"]:
        st.caption(f"Iz svakog teksta sistem izvlači listu veština. Metoda: {opis_izvlacenja(cfg)}. "
                   "Uz svaku veštinu čuva se citat iz teksta, da bi se moglo proveriti.")
        vrsta = st.radio("Tekst", ["Predmet", "Oglas"], horizontal=True)
        if vrsta == "Predmet":
            pred = st.selectbox("Predmet", list(predmeti["naziv"]), key="izv_predmet")
            v = vestine_p[vestine_p["predmet_naziv"] == pred]
        else:
            og = st.selectbox("Oglas", list(oglasi["oznaka"]), key="izv_oglas")
            oid = oglasi.loc[oglasi["oznaka"] == og, "id"].iloc[0]
            v = vestine_o[vestine_o["oglas_id"] == oid]
            with st.expander("Tekst oglasa"):
                st.text(oglasi.loc[oglasi["id"] == oid, "tekst"].iloc[0])
        st.write(f"**{len(v)}** veština")
        st.dataframe(v[["vestina", "citat"]], hide_index=True, width="stretch")

        # Predfilter (konsultacije, tačka 4): opšti zahtevi iz oglasa ne ulaze u poređenje.
        st.subheader("Predfilter: izbačeno iz oglasa (nije tvrda kompetencija)")
        if (folder / "vestine_oglasa_sve.csv").exists() and cfg.get("predfilter_oglasa"):
            sve_o = citaj("vestine_oglasa_sve.csv")
            opste = sve_o[sve_o["opsta"].astype(str).eq("True")]
            st.caption(f"U poređenje ulaze samo tvrde kompetencije (ono što se može naučiti na predmetu). Meke veštine, "
                       f"lične osobine, strani jezik i slično se ne porede sa predmetima. Izbačeno {len(opste)} od "
                       f"{len(sve_o)} veština iz oglasa; odlučuje LLM.")
            brojevi = (opste.groupby("vestina")["oglas_id"].nunique().sort_values(ascending=False)
                       .rename("oglasa").reset_index())
            st.dataframe(brojevi, hide_index=True, width="stretch", height=300)
            if "esco_odbacen" in sve_o and sve_o["esco_odbacen"].astype(str).eq("True").any():
                odb = (sve_o[sve_o["esco_odbacen"].astype(str).eq("True")]
                       .drop_duplicates("vestina")[["vestina", "esco_naziv"]]
                       .rename(columns={"vestina": "veština iz oglasa", "esco_naziv": "pogrešan ESCO pojam (odbačen)"}))
                st.markdown(f"**Tvrde kompetencije sa pogrešnim ESCO pojmom ({len(odb)})**: ostaju u poređenju, "
                            "ali se porede po nazivu, bez pogrešnog pojma.")
                st.dataframe(odb, hide_index=True, width="stretch", height=250)
        else:
            st.caption("Ovo pokretanje je urađeno bez predfiltera (predfilter_oglasa: false).")

# ---------------------------------------------------------------- 3. ESCO
if admin:
    with T["esco"]:
        st.caption(f"Svaka izvučena veština se prevodi na ESCO pojam, da bi predmet i oglas mogli da se porede "
                   f"istim nazivima. Način: {opis_esco_izbora(cfg)}. Veština bez ESCO pojma se poredi po svom nazivu.")
        sve = pd.concat([vestine_o[["vestina", "esco_naziv", "esco_slicnost"]].assign(izvor="oglas"),
                         vestine_p[["vestina", "esco_naziv", "esco_slicnost"]].assign(izvor="predmet")])
        sve = sve.drop_duplicates(["vestina", "izvor"])
        a, b, c = st.columns(3)
        a.metric("Različitih veština", len(sve))
        b.metric("Dobilo ESCO pojam", f"{(sve['esco_naziv'] != '').mean():.0%}")
        c.metric("Bez ESCO pojma", int((sve["esco_naziv"] == "").sum()))
        filt = st.radio("Prikaži", ["Sve", "Samo sa ESCO pojmom", "Samo bez ESCO pojma"], horizontal=True)
        if filt == "Samo sa ESCO pojmom":
            sve = sve[sve["esco_naziv"] != ""]
        elif filt == "Samo bez ESCO pojma":
            sve = sve[sve["esco_naziv"] == ""]
        if sve.empty and filt == "Samo bez ESCO pojma" and cfg["ekstrakcija"] == "recnik":
            st.info("Ovo pokretanje izvlači veštine rečnikom: rečnik u tekstu traži upravo ESCO nazive, pa svaka "
                    "nađena veština već jeste ESCO pojam. Veštine bez ESCO pojma postoje samo kod LLM izvlačenja "
                    f"(npr. pokretanje „{GLAVNA_VARIJANTA}“ u meniju levo).")
        else:
            st.dataframe(sve.rename(columns={"esco_naziv": "ESCO pojam", "esco_slicnost": "sličnost"}),
                         hide_index=True, width="stretch")

# ---------------------------------------------------------------- 4. poređenje
if admin:
    with T["por"]:
        st.caption("oglas → smer = koliki deo veština iz oglasa smer pokriva; "
                   "smer → oglas = koliki deo onoga što smer uči oglas traži.")
        st.subheader("Svi oglasi, poređani po pokrivenosti")
        st.dataframe(poklapanja.sort_values("oglas_smer", ascending=False)
                     [["naziv", "firma", "broj_vestina_oglasa", "pokriveno", "oglas_smer", "smer_oglas", "nedostaje"]],
                     hide_index=True, width="stretch",
                     column_config={"oglas_smer": st.column_config.ProgressColumn("oglas → smer", format="percent",
                                                                                  min_value=0, max_value=1),
                                    "smer_oglas": st.column_config.NumberColumn("smer → oglas", format="percent")})
        st.subheader("Jedan oglas: šta je pokriveno, a šta nedostaje")
        og = st.selectbox("Oglas", list(oglasi["oznaka"]), key="por_oglas")
        oid = oglasi.loc[oglasi["oznaka"] == og, "id"].iloc[0]
        red = poklapanja[poklapanja["oglas_id"] == oid]
        if len(red):
            st.metric("Pokrivenost oglasa (oglas → smer)", f"{float(red.iloc[0]['oglas_smer']):.0%}")
        v = vestine_o[vestine_o["oglas_id"] == oid]
        st.dataframe(v[["vestina", "esco_naziv", "pokriveno", "predmet", "citat"]].sort_values("pokriveno", ascending=False),
                     hide_index=True, width="stretch",
                     column_config={"pokriveno": st.column_config.CheckboxColumn("pokriveno ✔")})

# ---------------------------------------------------------------- 5. za fakultet
if admin:
    with T["fak"]:
        # Pregled na nivou celog kurikuluma, po ESCO kategorijama (semantički deo: ESCO hijerarhija u RDF grafu).
        @st.cache_data(show_spinner="Gradim graf sa ESCO hijerarhijom...")
        def kurikulum_po_kategorijama(folder_str: str):
            from semanticki_veb.graf import PREFIKSI as PRF, UPITI_HIJERARHIJA as UH, dodaj_hijerarhiju, napravi_graf, skrati
            gh = napravi_graf(Path(folder_str), "Računarstvo i automatika")
            dodaj_hijerarhiju(gh, Path("data/esco"))
            def df(upit):
                r = gh.query(PRF + upit)
                return pd.DataFrame([[skrati(str(x)) if x is not None else "" for x in red] for red in r],
                                    columns=[str(v) for v in r.vars])
            kljuc = lambda pocetak: next(k for k in UH if k.startswith(pocetak))
            return df(UH[kljuc("8.")]), df(UH[kljuc("5.")].replace("LIMIT 15", "LIMIT 12")), df(UH[kljuc("7.")])

        try:
            sazetak, kategorije, srodno = kurikulum_po_kategorijama(str(folder))
        except Exception as e:   # nema rdflib ili ESCO hijerarhije
            st.info(f"Pregled po ESCO kategorijama nije dostupan ({e}).")
        else:
            st.subheader("🎯 Kurikulum i tržište rada")
            st.caption("Jedinica poređenja je ceo kurikulum (svi predmeti zajedno), a veštine su grupisane po ESCO "
                       "hijerarhiji, pa se vidi KOJE OBLASTI kurikulumu fale, ne samo pojedinačne veštine.")
            if len(sazetak):
                z = sazetak.iloc[0].astype(int)
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Veština traže oglasi", z["trazeno_ukupno"])
                k2.metric("Kurikulum uči", z["kurikulum_uci"],
                          f"{z['kurikulum_uci'] / max(z['trazeno_ukupno'], 1):.0%} traženog", delta_color="off")
                k3.metric("Fali u kurikulumu", z["nepokriveno"])
                k4.metric("Od toga ima srodnu veštinu", z["od_toga_srodno_pokriveno"],
                          help="Kurikulum ne uči baš tu veštinu, ali uči drugu ispod istog šireg ESCO pojma "
                               "(npr. traži se TypeScript, a uče se drugi programski jezici).")
            if len(kategorije):
                import altair as alt
                kat = kategorije.assign(**{c: kategorije[c].astype(int) for c in ["kurikulum_uci", "jaz", "oglasa"]})
                dugo = kat.melt(id_vars=["kategorija", "oglasa"], value_vars=["kurikulum_uci", "jaz"],
                                var_name="stanje", value_name="vestina")
                dugo["stanje"] = dugo["stanje"].map({"kurikulum_uci": "kurikulum uči", "jaz": "fali"})
                grafikon = alt.Chart(dugo).mark_bar(cornerRadius=4).encode(
                    x=alt.X("vestina:Q", title="broj traženih veština"),
                    y=alt.Y("kategorija:N", sort=list(kat["kategorija"]), title=None),
                    color=alt.Color("stanje:N", scale=alt.Scale(domain=["kurikulum uči", "fali"],
                                                               range=["#14B8A6", "#EC4899"]), title=None,
                                    legend=alt.Legend(orient="top")),
                    order=alt.Order("stanje:N", sort="descending"),
                    tooltip=["kategorija", "stanje", "vestina", alt.Tooltip("oglasa:Q", title="oglasa traži")],
                ).properties(height=34 * len(kat) + 40)
                st.altair_chart(grafikon, width="stretch")
            if len(srodno):
                with st.expander("Srodna pokrivenost: šta se traži, a kurikulum uči nešto blisko"):
                    st.dataframe(srodno, hide_index=True, width="stretch")
            st.divider()

        # Od oglasa ka kurikulumu, sa ručnom kvalitativnom ocenom jaza (konsultacije 30.12; istrazivanje/analiza_oglasa.py).
        if (folder / "analiza_jaza.csv").exists():
            st.subheader("📋 Od oglasa ka kurikulumu: svi oglasi, sa ocenom zašto nešto fali")
            st.caption("Za svaku veštinu koju oglas traži, a sistem kaže da je kurikulum ne uči, ručno je ocenjeno: "
                       "**J** pravi jaz (u fokusu smera, ne uči se) · **F** van fokusa smera · "
                       "**N** nije tvrda kompetencija / preopšte · **G** greška sistema (ipak se uči). "
                       "Pokrivenost u fokusu smera = (uči se + G) / (traži − F − N).")
            aj = pd.read_csv(folder / "analiza_jaza.csv").fillna("")
            fokus = aj["pokrivenost u fokusu smera"].str.rstrip("%").astype(float) / 100
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Oglasa", len(aj))
            k2.metric("Pokrivenost po sistemu", f"{(aj['sistem: uči se'] / aj['traži']).mean():.0%}")
            k3.metric("Pokrivenost u fokusu smera", f"{fokus.mean():.0%}")
            k4.metric("Oglasa bez pravog jaza", int((aj["J"] == 0).sum()))
            st.dataframe(aj.assign(**{"pokrivenost u fokusu smera": fokus}), hide_index=True, width="stretch",
                         column_config={"pokrivenost u fokusu smera": st.column_config.ProgressColumn(
                             "u fokusu smera", format="percent", min_value=0, max_value=1)})
            if (folder / "analiza_jaza_kategorije.csv").exists():
                kat = pd.read_csv(folder / "analiza_jaza_kategorije.csv").set_index("vestina")["kategorija"]
                opis_kat = {"J": "J · pravi jaz", "F": "F · van fokusa", "N": "N · nije tvrda", "G": "G · ipak se uči"}
                og = st.selectbox("Jedan oglas, veština po veština", list(oglasi["oznaka"]), key="fak_oglas")
                v = vestine_o[vestine_o["oglas_id"] == oglasi.loc[oglasi["oznaka"] == og, "id"].iloc[0]].copy()
                v["veština"] = v["esco_naziv"].where(v["esco_naziv"] != "", v["vestina"])
                v = v.drop_duplicates("veština")
                st.dataframe(pd.DataFrame({
                    "veština iz oglasa": v["veština"],
                    "uči se na predmetu": v["predmet"].where(v["pokriveno"], "— FALI —"),
                    "zašto fali": v["veština"].map(kat).map(opis_kat).where(~v["pokriveno"], ""),
                }).sort_values(["zašto fali", "uči se na predmetu"]), hide_index=True, width="stretch")
            st.divider()

        udeo = {"udeo_oglasa": st.column_config.ProgressColumn("udeo oglasa", format="percent", min_value=0, max_value=1),
                "pokriveno": None, "kljuc": None}
        st.subheader("🚩 Jaz: traži se, a smer ne pokriva (automatski, bez ručne ocene)")
        st.dataframe(jaz, hide_index=True, width="stretch", column_config=udeo)
        with st.expander("🕰️ Uči se, a oglasi (skoro) ne traže: nije nalaz rada"):
            st.caption("Poređenje ide od oglasa ka kurikulumu. Ono što kurikulum uči, a oglasi ne traže, nije mana "
                       "fakulteta: teorija i osnove se retko pišu u oglasima. Ostavljeno samo radi uvida.")
            st.dataframe(zastareo, hide_index=True, width="stretch", column_config=udeo)

# ---------------------------------------------------------------- pretraga
with T["pretraga"]:
    upit = st.text_input("Veština (npr. Python, SQL, Docker, REST)", key="pretraga")
    if upit:
        q = upit.strip().lower()
        nadji = lambda df: df[df["vestina"].str.lower().str.contains(q, regex=False)
                              | df["esco_naziv"].str.lower().str.contains(q, regex=False)]
        o = nadji(vestine_o)
        p = nadji(vestine_p)
        a, b, c = st.columns(3)
        a.metric("Oglasa koji je traže", o["oglas_id"].nunique(), help=f"od ukupno {len(oglasi)}")
        b.metric("Od toga se uči na smeru" if not admin else "Od toga pokriveno",
                 o.loc[o["pokriveno"], "oglas_id"].nunique())
        c.metric("Predmeta koji je pominju", p["predmet_naziv"].nunique())
        st.subheader("U oglasima")
        if len(o):
            o = o.assign(oglas=o["oglas_id"].map(oznaka_oglasa))
            if admin:
                st.dataframe(o[["oglas", "vestina", "esco_naziv", "pokriveno", "predmet", "citat"]],
                             hide_index=True, width="stretch")
            else:
                st.dataframe(o[["oglas", "vestina", "pokriveno", "predmet", "citat"]]
                             .rename(columns={"vestina": "veština", "pokriveno": "uči se",
                                              "predmet": "u predmetu", "citat": "iz teksta oglasa"}),
                             hide_index=True, width="stretch",
                             column_config={"uči se": st.column_config.CheckboxColumn("uči se ✔")})
        else:
            st.write("Nijedan oglas.")
        st.subheader("U predmetima")
        if len(p):
            kolone = ["predmet_naziv", "vestina", "esco_naziv", "citat"] if admin else ["predmet_naziv", "vestina", "citat"]
            st.dataframe(p[kolone].rename(columns={} if admin else {"predmet_naziv": "predmet", "vestina": "veština",
                                                                     "citat": "iz materijala predmeta"}),
                         hide_index=True, width="stretch")
        else:
            st.write("Nijedan predmet.")


# ---------------------------------------------------------------- predmeti
with T["predmeti"]:
    st.caption("Izaberi predmet: koje veštine razvija, koje od njih traže poslodavci i kojim oglasima najviše pomaže.")
    pred = st.selectbox("Predmet", sorted(predmeti["naziv"]), key="predmeti_predmet")
    vp = vestine_p[vestine_p["predmet_naziv"] == pred]
    # veštine iz oglasa koje sistem pripisuje ovom predmetu (kolona `predmet` može imati više predmeta, odvojenih zarezom)
    vo_pred = vestine_o[vestine_o["pokriveno"] & vestine_o["predmet"].str.contains(pred, regex=False)]
    a, b, c = st.columns(3)
    a.metric("Veština koje predmet razvija", vp["vestina"].str.lower().nunique())
    b.metric("Oglasa kojima pomaže", vo_pred["oglas_id"].nunique(), help=f"od ukupno {len(oglasi)}")
    c.metric("Traženih veština koje pokriva", vo_pred["vestina"].str.lower().nunique())

    st.subheader("Koje veštine ovog predmeta traže oglasi")
    if len(vo_pred):
        trazene = (vo_pred.assign(v=vo_pred["vestina"].str.lower())
                   .groupby("v").agg(vestina=("vestina", "first"), broj_oglasa=("oglas_id", "nunique"))
                   .sort_values("broj_oglasa", ascending=False))
        st.dataframe(trazene[["vestina", "broj_oglasa"]].rename(columns={"vestina": "veština", "broj_oglasa": "oglasa"}),
                     hide_index=True, width="stretch")
    else:
        st.write("Sistem nije našao nijednu veštinu ovog predmeta u oglasima.")

    st.subheader("Oglasi kojima ovaj predmet najviše pomaže")
    if len(vo_pred):
        ukupno = vestine_o.groupby("oglas_id")["vestina"].nunique()
        po_oglasu = vo_pred.groupby("oglas_id").agg(pokriva=("vestina", "nunique"),
                                                     vestine=("vestina", lambda s: ", ".join(sorted(set(s)))))
        po_oglasu["oglas"] = po_oglasu.index.map(oznaka_oglasa)
        po_oglasu["udeo"] = po_oglasu["pokriva"] / po_oglasu.index.map(ukupno)
        st.dataframe(po_oglasu.sort_values("udeo", ascending=False)[["oglas", "udeo", "pokriva", "vestine"]]
                     .rename(columns={"pokriva": "veština iz predmeta", "vestine": "koje"}),
                     hide_index=True, width="stretch",
                     column_config={"udeo": st.column_config.ProgressColumn(
                         "deo oglasa koji predmet pokriva", format="percent", min_value=0, max_value=1)})

    with st.expander(f"Sve veštine koje sistem nalazi u predmetu ({vp['vestina'].str.lower().nunique()})"):
        st.dataframe(vp.drop_duplicates("vestina")[["vestina", "citat"] + (["esco_naziv"] if admin else [])]
                     .rename(columns={"vestina": "veština", "citat": "iz materijala predmeta"}),
                     hide_index=True, width="stretch")


# ---------------------------------------------------------------- nov oglas
@st.cache_resource(show_spinner="Učitavam ESCO i embedding model (prvi put traje oko minut)...")
def alati(esco_putanja: str, model: str, top_k: int, prag: float):
    from engine.embedding import Embedder
    from engine.esco import EscoMaper, tekst_za_embedding, ucitaj_esco
    from engine.llm import LLM
    esco = ucitaj_esco(esco_putanja)
    embedder = Embedder(model, tekstovi_za_ucenje=[tekst_za_embedding(r) for _, r in esco.iterrows()])
    maper = EscoMaper(esco, embedder, LLM("none", ""), top_k, prag)
    return esco, embedder, maper


@st.cache_resource(show_spinner="Pripremam rečnik ESCO naziva...")
def recnik(esco_putanja: str):
    from engine.ekstrakcija import RecnikEkstraktor
    from engine.esco import ucitaj_esco
    return RecnikEkstraktor(ucitaj_esco(esco_putanja))


with T["nov"]:
    if admin:
        st.caption("Nalepi tekst oglasa koji nije u bazi. Sistem prolazi ceo tok (izvlačenje → ESCO → poređenje) "
                   f"i poredi oglas sa predmetima iz pokretanja „{izbor}“.")
    else:
        st.caption("Nalepi tekst oglasa koji te zanima. Sistem izdvoji tražene veštine i pokaže koje od njih "
                   "već učiš na smeru i u kom predmetu.")
    tekst = st.text_area("Tekst oglasa", height=220, key="nov_tekst")
    ima_kljuc = bool(os.environ.get("GROQ_API_KEY"))
    metoda = st.radio("Izvlačenje veština",
                      ["Rečnik (besplatno, bez interneta)", "LLM (Groq, troši besplatnu kvotu)"],
                      horizontal=True, disabled=not ima_kljuc,
                      help=None if ima_kljuc else "Za LLM pokreni aplikaciju posle: export GROQ_API_KEY=\"...\"")
    if st.button("Analiziraj", type="primary", disabled=not tekst.strip()):
        from engine.poredjenje import oznaci_pokrivenost
        esco, embedder, maper = alati(cfg["podaci"]["esco"], cfg["embedding_model"],
                                      int(cfg["top_k"]), float(cfg["prag_esco"]))
        with st.spinner("Izvlačim veštine..."):
            if metoda.startswith("LLM"):
                from engine.ekstrakcija import LlmEkstraktor
                from engine.llm import LLM
                l = cfg["llm"] if cfg["llm"]["provider"] != "none" else {"provider": "groq",
                                                                         "model": "openai/gpt-oss-120b"}
                vestine = LlmEkstraktor(LLM(l["provider"], l["model"], l.get("temperatura", 0))).izvuci(tekst)
            else:
                vestine = recnik(cfg["podaci"]["esco"]).izvuci(tekst)
        if not vestine:
            st.warning("Sistem nije našao nijednu veštinu u tekstu.")
        else:
            nov = pd.DataFrame(vestine)[["vestina", "citat"]].drop_duplicates("vestina")
            mapa = maper.mapiraj_sve(list(nov["vestina"]))
            nov["esco_uri"] = [mapa[v]["esco_uri"] for v in nov["vestina"]]
            nov["esco_naziv"] = [mapa[v]["esco_naziv"] for v in nov["vestina"]]
            nov["oglas_id"] = "nov"
            oznacene = oznaci_pokrivenost(nov, vestine_p, cfg["put"], embedder, float(cfg.get("prag_b", 0.7)))
            pokriveno = oznacene.drop_duplicates("kljuc")["pokriveno"]
            a, b = st.columns(2)
            a.metric("Veština u oglasu", len(oznacene))
            b.metric("Smer pokriva" if admin else "Već učiš na smeru", f"{pokriveno.mean():.0%}")
            if admin:
                st.dataframe(oznacene[["vestina", "esco_naziv", "pokriveno", "predmet", "citat"]]
                             .sort_values("pokriveno", ascending=False), hide_index=True, width="stretch")
                st.caption("ESCO pojam za nov oglas bira embedding (bez LLM-a), pa rezultat može malo da se "
                           "razlikuje od pokretanja u kom je ESCO pojam birao LLM.")
            else:
                st.dataframe(oznacene[["vestina", "pokriveno", "predmet", "citat"]]
                             .sort_values("pokriveno", ascending=False)
                             .rename(columns={"vestina": "veština", "pokriveno": "uči se", "predmet": "u predmetu",
                                              "citat": "iz teksta oglasa"}),
                             hide_index=True, width="stretch",
                             column_config={"uči se": st.column_config.CheckboxColumn("uči se ✔")})

# ---------------------------------------------------------------- ocena sistema
if admin:
    with T["ocena"]:
        st.caption("Koliko sistem greši, mereno na ručno označenom (zlatnom) skupu za predmet SOA: 20 oglasa, "
                   "6 za podešavanje (razvoj) i 14 samo za merenje (test).")
        put_esco = Path("rezultati/eksperiment_esco.csv")
        if put_esco.exists():
            e = pd.read_csv(put_esco)
            imena = {"E0": "Put A, embedding bira ESCO", "E1": "Put A, LLM bira ESCO (isto značenje)",
                     "E2": "Put A, LLM bira ESCO (i širi pojam)", "E3": "kao E2, veštine na engleskom",
                     "E4": "kombinacija embedding + LLM (kao E1)", "E5": "kombinacija embedding + LLM (kao E2)",
                     "PB": "Put B, bez ESCO-a"}
            e["varijanta_opis"] = e["varijanta"].map(imena).fillna(e["ime"])
            st.subheader("Uparivanje: da li sistem ispravno kaže da predmet pokriva veštinu iz oglasa")
            st.caption("tačno = predmet je pokriva i sistem kaže da pokriva; lažno = sistem kaže da pokriva, a ne pokriva; "
                       "propušteno = pokriva, a sistem to ne vidi. F1 spaja oba tipa greške (veće je bolje).")
            # Jedna glavna mera (konsultacije, tačka 3): F1 uparivanja, povezivanje po ESCO URI-ju.
            # Mera po tekstu (bez ESCO-a) je samo provera, u tabeli ispod grafikona.
            mera = "upar"
            st.caption("Glavna mera je F1. Zlatni skup i sistem se povezuju po ESCO pojmu. Kolone „tekst“ u tabeli "
                       "su provera bez ESCO-a (po citatu i sličnosti naziva), jedino poštene prema Putu B.")
            if f"{mera}_test_f1" in e:
                kratko = {"E0": "E0 embedding", "E1": "E1 LLM isto", "E2": "E2 LLM širi", "E3": "E3 LLM engl.",
                          "E4": "E4 komb. isto", "E5": "E5 komb. širi", "PB": "PB Put B"}
                e["kratko"] = e["varijanta"].map(kratko).fillna(e["varijanta"])
                st.bar_chart(e.set_index("kratko")[[f"{mera}_razvoj_f1", f"{mera}_test_f1"]]
                             .rename(columns={f"{mera}_razvoj_f1": "razvoj", f"{mera}_test_f1": "test"}),
                             stack=False, horizontal=True, color=["#6366F1", "#14B8A6"])
                kol = {"varijanta": "varijanta", "varijanta_opis": "opis"}
                for m, ime in [("upar", "URI"), ("uptx", "tekst")]:
                    if f"{m}_test_f1" in e:
                        kol |= {f"{m}_razvoj_f1": f"razvoj F1 ({ime})", f"{m}_test_tp": f"test tačno ({ime})",
                                f"{m}_test_fp": f"test lažno ({ime})", f"{m}_test_fn": f"test propušteno ({ime})",
                                f"{m}_test_f1": f"test F1 ({ime})"}
                st.dataframe(e[list(kol)].rename(columns=kol), hide_index=True, width="stretch")
                najbolja = e.loc[e[f"{mera}_razvoj_f1"].idxmax()]
                st.success(f"Izabrana varijanta (najbolji F1 uparivanja na delu razvoj): **{najbolja['varijanta']} — "
                           f"{najbolja['varijanta_opis']}**. Na testu: F1 {najbolja[f'{mera}_test_f1']:.2f}. "
                           "Deo razvoj ima samo 6 oglasa, pa razlike od nekoliko stotih ne treba tumačiti.")

            put_sum = Path("rezultati/sumarizacija.csv")
            if put_sum.exists():
                st.subheader("Oba zlatna skupa: moj (SOA) i Ivanin (ESI128)")
                st.caption("Test deo (14 oglasa) u oba skupa. Ivanin skup je neviđen test: na njemu se ništa ne "
                           "bira. Tabelu pravi: python -m istrazivanje.sumarizacija")
                st.dataframe(pd.read_csv(put_sum), hide_index=True, width="stretch")
            st.subheader("Izvlačenje veština iz oglasa (po ESCO pojmu)")
            st.caption("odziv = koliko stvarnih veština je sistem našao; preciznost = koliko od nađenog je tačno.")
            st.dataframe(e[["varijanta", "varijanta_opis", "razvoj_odziv", "razvoj_preciznost", "razvoj_f1",
                            "test_odziv", "test_preciznost", "test_f1"]].rename(columns={"varijanta_opis": "opis"}),
                         hide_index=True, width="stretch")
        else:
            st.info("Nema rezultata merenja. Pokreni: python -m istrazivanje.eksperiment_esco")

        put_nivoi = Path("rezultati/eksperimenti_zlatni.csv")
        if put_nivoi.exists():
            st.subheader("Koji izvor o predmetu pomaže (nivoi V0–V3)")
            st.caption("Uparivanje na test delu za svaki nivo teksta predmeta. Na V0–V2 sistem ne nalazi nijedno "
                       "pokrivanje; tek nastavni materijali (V3) daju poklapanje sa oglasima.")
            n = pd.read_csv(put_nivoi)
            st.dataframe(n[["nivo", "put", "predmet_odziv", "predmet_preciznost", "tacno_pokriveno",
                            "lazno_pokriveno", "propusteno"]], hide_index=True, width="stretch")

# ---------------------------------------------------------------- graf
if admin:
    with T["graf"]:
        try:
            import streamlit.components.v1 as components
            from semanticki_veb.graf import PREFIKSI, UPITI, UPITI_HIJERARHIJA, dodaj_hijerarhiju, napravi_graf, skrati
            from semanticki_veb.skica import html_skice
        except ImportError:
            st.warning("Za ovaj tab treba biblioteka rdflib: pip install rdflib")
        else:
            @st.cache_resource
            def ucitaj_graf(folder_str: str):
                return napravi_graf(Path(folder_str), "Računarstvo i automatika")

            @st.cache_resource
            def ucitaj_graf_sa_hijerarhijom(folder_str: str):
                # Za upite: isti graf + ESCO hijerarhija (skos:broader); skica ostaje bez nje, da bude čitljiva.
                gh = napravi_graf(Path(folder_str), "Računarstvo i automatika")
                if (Path("data/esco") / "broaderRelationsSkillPillar_en.csv").exists():
                    dodaj_hijerarhiju(gh, Path("data/esco"))
                    return gh, True
                return gh, False

            g = ucitaj_graf(str(folder))
            st.caption(f"RDF graf: {len(g)} trojki. Predmeti, oglasi i firme povezani su preko ESCO URI-ja veština.")

            prikaz = st.radio("Šta prikazati", ["Jedan oglas", "Samo zajedničke veštine", "Ceo graf"], horizontal=True)
            if prikaz == "Jedan oglas":
                og = st.selectbox("Oglas", list(oglasi["oznaka"]), key="graf_oglas")
                dodatno = st.slider("Koliko veština koje predmet uči, a ovaj oglas ne traži (svetloplavo)", 0, 60, 15,
                                    help="Prvo se prikazuju one koje traži najviše drugih oglasa.")
                html, _, _ = html_skice(g, oglas_id=oglasi.loc[oglasi["oznaka"] == og, "id"].iloc[0],
                                        dodatno_uci=dodatno)
            else:
                html, _, _ = html_skice(g, samo_zajednicke=(prikaz == "Samo zajedničke veštine"))
            components.html(html, height=670, scrolling=False)
            if prikaz == "Jedan oglas":
                # Isto kao graf, ali tabelarno: šta oglas traži, na kom predmetu se uči, šta fali.
                v = vestine_o[vestine_o["oglas_id"] == oglasi.loc[oglasi["oznaka"] == og, "id"].iloc[0]].copy()
                v["veština"] = v["esco_naziv"].where(v["esco_naziv"] != "", v["vestina"])
                v = v.drop_duplicates("veština")
                st.markdown(f"**Tabelarno:** oglas traži {len(v)} stručnih veština; kurikulum uči "
                            f"{int(v['pokriveno'].sum())}, fali {int((~v['pokriveno']).sum())}.")
                st.dataframe(pd.DataFrame({"veština iz oglasa": v["veština"],
                                           "uči se na predmetu": v["predmet"].where(v["pokriveno"], "— FALI —")})
                             .sort_values("uči se na predmetu"), hide_index=True, width="stretch")

            st.subheader("SPARQL upiti nad grafom")
            gh, ima_hijerarhiju = ucitaj_graf_sa_hijerarhijom(str(folder))
            svi_upiti = {**UPITI, **(UPITI_HIJERARHIJA if ima_hijerarhiju else {})}
            st.caption("Upiti 5–8 koriste ESCO hijerarhiju (skos:broader) i gledaju ceo kurikulum, ne pojedinačni predmet.")
            naslov_upita = st.selectbox("Upit", list(svi_upiti))
            upit_sparql = PREFIKSI + svi_upiti[naslov_upita]
            with st.expander("Prikaži SPARQL"):
                st.code(upit_sparql, language="sparql")
            rez = gh.query(upit_sparql)
            st.dataframe(pd.DataFrame([[skrati(str(x)) if x is not None else "" for x in red] for red in rez],
                                      columns=[str(v) for v in rez.vars]), hide_index=True, width="stretch")

            st.download_button("Preuzmi graf (Turtle, .ttl)", g.serialize(format="turtle"),
                               file_name=f"graf_{izbor}.ttl", mime="text/turtle")
