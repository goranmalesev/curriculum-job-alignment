# Pipeline: kurikulum ↔ oglasi za posao

Kod prati metodologiju iz `Istrazivacki_dnevnik.md`. Svaki korak je poseban fajl.

## Arhitektura pipeline-a

Dijagram prikazuje kako podaci prolaze kroz kod: od ulaznih fajlova, kroz pet koraka engine-a, do rezultata (dataset) i aplikacije. Istraživački deo ne pravi poseban sistem, nego isti pipeline pokreće više puta sa drugim podešavanjima i meri rezultat na zlatnim skupovima.

```mermaid
flowchart TB
    subgraph ULAZ["Ulazni podaci (data/)"]
        P["predmeti_ra.json<br/>naziv, opis, ishodi,<br/>sadržaj, materijali"]
        O["oglasi.csv<br/>ceo tekst oglasa,<br/>firma, izvor, datum"]
        E["ESCO skills_en.csv<br/>v1.2.1, 13.960 veština"]
    end

    CFG["config.yaml / config_soa.yaml<br/>nivo V0–V3, put A/B,<br/>tehnika, model, pragovi"]
    RUN["pokreni.py → engine/pipeline.py"]

    subgraph ENGINE["engine/ — softverski deo"]
        K1["1. ucitavanje.py<br/>tekst predmeta po nivou V0–V3<br/>tekst oglasa (± opis firme)"]
        K2["2. ekstrakcija.py<br/>rečnik ILI LLM (llm.py)<br/>→ veština + citat"]
        K3["3. esco.py + embedding.py<br/>tačan naziv → ako nema:<br/>top-k kandidata → izbor"]
        K4["4. poredjenje.py<br/>Put A: isti ESCO ID<br/>Put B: sličnost ≥ prag"]
        K5["5. poredjenje.py + dataset.py<br/>poklapanje u oba smera,<br/>jaz, zastareo sadržaj"]
    end

    subgraph IZLAZ["rezultati/naziv_pokretanja/ — dataset"]
        D["oglasi, predmeti,<br/>vestine_oglasa, vestine_predmeta,<br/>poklapanja, jaz, zastareo, config"]
    end

    APP["aplikacija.py (Streamlit)<br/>Smer → oglasi · Oglas → smer · Za fakultet"]

    subgraph ISTR["istrazivanje/ — istraživački deo"]
        Z["Zlatni skupovi (Ivanin format)<br/>izdvajanje.csv + uparivanje.csv<br/>Ivanin (test) · zlatni_skup_SOA (razvoj)"]
        EV["evaluacija_zlatni.py<br/>odziv i preciznost po ESCO URI-ju,<br/>tabela uparivanja (4 odnosa)"]
        EX["eksperimenti.py<br/>V0–V3 × Put A/B"]
    end

    P --> K1
    O --> K1
    CFG --> RUN --> K1
    K1 --> K2 --> K3 --> K4 --> K5
    E --> K2
    E --> K3
    K5 --> D --> APP
    EX -. "pokreće pipeline<br/>sa drugim podešavanjima" .-> RUN
    D --> EV
    Z --> EV
```

### Šta ulazi i izlazi iz svakog koraka

| Korak | Ulaz | Izlaz |
|---|---|---|
| 1. `ucitavanje.py` | `predmeti_ra.json`, `oglasi.csv`, nivo iz `config.yaml` | čist tekst svakog predmeta i oglasa |
| 2. `ekstrakcija.py` | tekst | lista veština, uz citat iz teksta za svaku |
| 3. `esco.py` | lista veština, ESCO | ESCO naziv i ID za svaku veštinu (ili „nema u ESCO-u“) |
| 4. `poredjenje.py` | ESCO veštine oglasa i predmeta | za svaku veštinu iz oglasa: pokrivena ili ne, kojim predmetom |
| 5. `poredjenje.py`, `dataset.py` | tabela iz koraka 4 | mera poklapanja po oglasu (oba smera), jaz, zastareo sadržaj, dataset u CSV-u |
| aplikacija | dataset iz `rezultati/` | prikaz za studenta i fakultet |
| evaluacija | dataset + zlatni skup | odziv i preciznost izdvajanja, tabela uparivanja |
| eksperimenti | `config.yaml` + lista nivoa i puteva | tabela rezultata za sve kombinacije |

## Koji fajl je koji korak

| Korak iz dnevnika | Fajl | Šta radi |
|---|---|---|
| 1. Prikupljanje | `engine/ucitavanje.py`, `engine/krouler.py` | učitava predmete (JSON) i oglase (CSV); određuje nivo teksta V0–V3; osnova za krouler |
| 2. Izvlačenje veština | `engine/ekstrakcija.py` | dve tehnike: `recnik` (ESCO nazivi u tekstu) i `llm` (LLM + citat) |
| 3. Prevođenje na ESCO | `engine/esco.py`, `engine/embedding.py` | prvo tačan naziv; ako ga nema: embedding → top-k kandidata → izbor (LLM ili prag) |
| 4. Poređenje | `engine/poredjenje.py` | pokrivenost svake veštine; mera poklapanja za svaki oglas u **oba smera** |
| 5. Rezultat | `engine/poredjenje.py`, `engine/dataset.py`, `aplikacija.py` | jaz, zastareo sadržaj, dataset, aplikacija |
| 6. Provera | `istrazivanje/evaluacija_zlatni.py` | merenje na zlatnom skupu po ESCO URI-ju (Ivanin format) |
| 6. Provera (stara verzija) | `istrazivanje/evaluacija.py` | preciznost i odziv na test skupu u formatu `oglas_id, vestina, pokriveno (da/ne)` |
| 6. Priprema zlatnog skupa | `istrazivanje/pripremi_zlatni_skup.py` | bira oglase za označavanje i pravi ulaz za pipeline (`data/zlatni_soa/`) |
| 7–8. Eksperimenti | `istrazivanje/eksperimenti_zlatni.py` | sve kombinacije V0–V3 × Put A/B, merenje na test delu zlatnog skupa |
| 7–8. Eksperimenti (stara verzija) | `istrazivanje/eksperimenti.py` | isto, ali na izmišljenom test skupu (`primer_podaci/`) |
| ceo tok | `engine/pipeline.py`, `pokreni.py` | povezuje korake 1–5 |

Sva podešavanja su u `config.yaml` (generički engine: smer, predmeti, izvori, model i pragovi se menjaju tamo, ne u kodu). `config_soa.yaml` je isto, samo sa predmetom SOA i 20 oglasa iz zlatnog skupa.

## Pokretanje

```bash
pip install -r requirements.txt

python pokreni.py                         # ceo pipeline, rezultati u rezultati/helloworld35/
python pokreni.py --nivo V1 --put B       # druga podešavanja
streamlit run aplikacija.py               # aplikacija u pregledaču (http://localhost:8501)

# merenje na mom zlatnom skupu (SOA + 20 oglasa)
python -m istrazivanje.pripremi_zlatni_skup --podaci   # jednom: pravi data/zlatni_soa/
python -m istrazivanje.evaluacija_zlatni               # pipeline sa config_soa.yaml + merenje
python -m istrazivanje.eksperimenti_zlatni             # V0–V3 × Put A/B, oko 2 minuta
```

`python -m istrazivanje.eksperimenti` je stara verzija na izmišljenom test skupu (`primer_podaci/test_skup.csv`) i služi samo kao primer.

## Šta se dobija (dataset)

U `rezultati/<naziv_pokretanja>/`:

| Fajl | Sadržaj |
|---|---|
| `oglasi.csv` | ceo tekst oglasa, izvor, link, datum |
| `predmeti.csv` | tekst predmeta na izabranom nivou |
| `vestine_oglasa.csv` | veština, citat, ESCO naziv i ID, pokrivena ili ne, kojim predmetom |
| `vestine_predmeta.csv` | veština, citat, ESCO naziv i ID, predmet |
| `poklapanja.csv` | za svaki oglas: `oglas_smer` i `smer_oglas` |
| `jaz.csv` | tražene veštine koje smer ne pokriva, po učestalosti |
| `zastareo.csv` | veštine koje se uče, a ne traže (kandidati za proveru) |
| `config.yaml` | podešavanja pokretanja, da bi moglo da se ponovi |
| `evaluacija_uparivanje.csv` | samo kod merenja na zlatnom skupu: za svaki red zlatnog skupa šta je sistem rekao |

Trenutna pokretanja:

| Pokretanje | Podaci |
|---|---|
| `helloworld35` | 5 predmeta RA, 35 oglasa sa HelloWorld.rs (04.12.2026) |
| `soa_zlatni` | predmet SOA (E2E40N), 20 oglasa iz zlatnog skupa |

Stara pokretanja na izmišljenim podacima su u `rezultati_arhiva/`.

## Zlatni skupovi (provera)

Format je preuzet od Ivane, da bi oba skupa mogla da se razmene. Jedan skup ima dva fajla:

| Fajl | Sadržaj |
|---|---|
| `izdvajanje.csv` | `doc_id, naziv, tip, esco_uri, veza, esco_prihvatljivi, dokaz, izvor_fajl, napomena`: kompetencije iz nastavnog lista, materijala i oglasa |
| `uparivanje.csv` | `doc_id, naziv, tip, esco_uri, veza, dokaz, predmet, dio, odnos, kompetencije_predmeta, anotator, napomena`: odnos svake kompetencije iz oglasa prema predmetu |

- `odnos`: `pokriveno`, `djelimicno`, `preduslov` ili `nije_pokriveno` (kodne vrednosti ostaju kao u Ivaninom formatu).
- `dio`: `razvoj` (za podešavanje sistema) ili `test` (meri se jednom, na kraju).
- Poređenje ide po ESCO URI-ju: kompetencija je pronađena ako sistem u istom dokumentu ima isti ESCO pojam ili jedan od `esco_prihvatljivi`.

| Skup | Predmet | Oglasi | Uloga za moj sistem |
|---|---|---|---|
| Ivanin | ESI128 (Uvod u baze podataka) | 20 sa Infostuda | test (neviđen) |
| `zlatni_skup_SOA/` | E2E40N (Service Oriented Architectures) | 20 sa HelloWorld.rs | razvoj; Ivani služi kao test |

## Rezultat na pravim podacima

**`helloworld35`** (rečnik, TF-IDF, Put A, V3): 79 veština iz predmeta, 357 iz oglasa, prosečno poklapanje oglas → smer 48%, jaz 103 veštine, 33 kandidata za zastareo sadržaj.

**Merenje na mom zlatnom skupu** (`soa_zlatni`, ista podešavanja):

| | Odziv | Preciznost |
|---|---|---|
| Predmet SOA | 62% | 14% |
| Oglasi, razvoj | 38% | 35% |
| Oglasi, test | 30% | 42% |

Od 19 kompetencija u test delu koje SOA pokriva, sistem je 17 propustio već u izdvajanju. Detalji i zaključci: dnevnik, Unos 8.

**Eksperiment V0–V3 na test delu zlatnog skupa** (`eksperimenti_zlatni`, rečnik, TF-IDF; tabela u `rezultati_objavljeni/`):

| Nivo predmeta | Predmet: odziv / preciznost | Tačno pokriveno / lažno pokriveno / propušteno |
|---|---|---|
| V0 (naziv + opis) | 23% / 50% | 0 / 0 / 55 |
| V1 (+ ishodi) | 23% / 50% | 0 / 0 / 55 |
| V2 (+ sadržaj) | 23% / 33% | 0 / 0 / 55 |
| V3 (+ materijali) | 62% / 14% | Put A 8 / 16 / 47, Put B 10 / 16 / 45 |

Samo iz nastavnog lista sistem ne vidi nijedno poklapanje; tek materijali ga daju, uz cenu preciznosti. Detalji: dnevnik, Unos 10.

## Rezultat na primeru (izmišljeni podaci)

Prva provera da eksperiment radi (`primer_podaci/`, Unos 7):

| Nivo | Put A: F1 | Put B: F1 |
|---|---|---|
| V0 (naziv + opis) | 0,00 | 0,00 |
| V1 (+ ishodi) | 0,57 | 0,57 |
| V2 (+ sadržaj) | 0,67 | 0,57 |
| V3 (+ materijali) | 1,00 | 0,95 |

Ovi brojevi **ne znače ništa o pravim predmetima**, jer su primeri napravljeni tako da se vidi efekat.

## Pravi ESCO

1. Preuzeti sa https://esco.ec.europa.eu/en/use-esco/download: Version v1.2.1, Content classification, Language en, File type csv.
2. Iz arhive uzeti `skills_en.csv` i staviti ga u `data/esco/skills_en.csv` (folder `data/` ne ide na git).
3. U `config.yaml` je već podešeno `esco: data/esco/skills_en.csv`.

Ova publikacija koristi ESCO klasifikaciju Evropske komisije.

## Šta ne ide na git

- `data/`: pravi oglasi, predmeti, ESCO i `data/zlatni_soa/`.
- `rezultati/` i `rezultati_arhiva/`: izlaz pokretanja. Na git ide samo `rezultati_objavljeni/` (agregatne tabele, bez tekstova).
- `zlatni_skup_SOA/3_tekstovi/`: tuđi tekstovi (materijali predmeta i oglasi), služe samo za merenje. Oznake (`1_zlatni_skup/`) i `PROCITAJ_ME.md` mogu na git.
- API ključevi: samo u promenljivoj okruženja, nikad u kodu.

## Šta još treba uraditi

1. **Bolje izdvajanje bez LLM-a:** dopunski rečnik tehnologija kojih nema u ESCO-u (Go, Docker, Kubernetes, REST...) i srpskih izraza, povezanih sa ESCO pojmovima; prag pojavljivanja za materijale, da se usputno pominjanje ne računa kao gradivo. Meriti samo na delu `razvoj`.
2. **Embedding model:** u `config.yaml` umesto `tfidf` staviti višejezički model (npr. `paraphrase-multilingual-mpnet-base-v2` ili `BAAI/bge-m3`). `tfidf` služi samo za probu: ne zna da su „baze podataka“ i „databases“ isto.
3. **Eksperimenti:** urađeno za SOA (`eksperimenti_zlatni.py`, Unos 10); ponoviti posle boljeg izdvajanja.
4. **LLM (za sada se ne koristi):** po potrebi podesiti `llm.provider` i `llm.model`, ključ u promenljivu okruženja.
5. **Krouler:** funkciju `izvuci_oglas` u `engine/krouler.py` napisati za izabrani portal.
6. **Na kraju, Ivanin skup:** uvesti njen predmet (ESI128) i 20 oglasa kao ulaz i izmeriti sistem jednom, sa unapred izabranim podešavanjima (neviđeni test).

## Poznata ograničenja

- Tehnika `recnik` nalazi samo veštine napisane istim rečima kao u ESCO-u. Pošto ESCO nema srpski, na srpskim tekstovima propušta mnogo (npr. Operating Systems dobija samo 1 veštinu).
- Veštine kojih nema u ESCO-u (Go, Docker, Kubernetes, React...) tehnika `recnik` uopšte ne vidi.
- Rečnik ne traži nazive kraće od 4 znaka (osim spiska pravih tehnologija kao `c#`, `sql`, `git`) i preskače zabranjene obične reči („lead“, „plan“...), jer su davali lažne pogotke. I dalje greši kod reči sa više značenja (npr. „invocation“ → *prayer*).
- Usputno pominjanje u materijalima (npr. Python u primeru koda) računa se kao da predmet to uči.
- Poređenje računa samo tačno poklapanje: ako predmet uči SQL, a oglas traži PostgreSQL, to se ne računa kao pokriveno.
