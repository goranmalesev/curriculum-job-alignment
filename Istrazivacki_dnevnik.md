# Istraživački dnevnik

**Projekat 11 — Procena relevantnosti kurikuluma analizom oglasa za posao**
(*Curriculum Relevance Assessment by Analyzing Job Ads*)

Autor: Goran Malešev (E2 162) · Mentor: Goran Savić 

---

## Pregled (za brzo čitanje)

**Šta radim:** poredim šta se uči na predmetima smera Računarstvo i automatika (FTN) sa onim što traže pravi oglasi za posao, i merim koji podaci o predmetu (opis, ishodi, sadržaj, nastavni materijali) najviše pomažu da to poređenje bude tačno.

**Šta je urađeno:**

| Deo | Stanje | Gde |
|---|---|---|
| Pregled literature | urađeno (12 izvora, 5 detaljno) | `Projekat11.docx` |
| Program (pipeline) od tekstova do rezultata | radi na pravim podacima | `engine/`, `pokreni.py` |
| Pravi podaci: 5 predmeta RA (svi sa nastavnim materijalima), 35 oglasa, ESCO | prikupljeno | `data/` (nije javno) |
| Izvlačenje veština | rečnik (osnovna linija) i LLM (`gpt-oss-120b`, Groq) | `engine/ekstrakcija.py`, `engine/llm.py` |
| Prevođenje na ESCO | glavna varijanta E1: embedding predlaže 5 kandidata, LLM bira | `engine/esco.py` |
| Predfilter opštih zahteva iz oglasa | urađeno | `engine/predfilter.py` |
| Ručno označen test skup za predmet SOA (20 oglasa) | urađeno, razmenjen sa koleginicom Ivanom | `zlatni_skup_SOA/` |
| Merenje tačnosti, eksperiment V0–V3, analiza grešaka | urađeno za SOA | `istrazivanje/`, `rezultati_objavljeni/` |
| Merenje na Ivaninom skupu (ESI128) | urađeno, jednom, sa unapred izabranom E1 | `rezultati/sumarizacija.md` |
| RDF graf i SPARQL upiti | urađeno | `semanticki_veb/graf.py` |
| Aplikacija u pregledaču | radi, sa prikazom za korisnika i za administratora | `aplikacija.py` |
| E1 na svih 5 predmeta i 35 oglasa | u toku (181 od 298 delova teksta) | `config_ra5.yaml` |
| Tekst rada (~10 strana) | plan napravljen, pisanje nije počelo | `SEMINARSKI_PLAN.md` |

**Glavni nalazi do sada:**

1. **Nastavni materijali su izvor koji najviše pomaže.** Za SOA, iz nastavnog lista (V0–V2) sistem ne vidi nijedno poklapanje sa oglasima, ni sa rečnikom ni sa LLM-om; tek sa materijalima (V3) predmet počinje da se poklapa.
2. **Usko grlo je prevođenje na ESCO, a ne izvlačenje.** LLM izvuče skoro sve veštine iz oglasa, ali 45% njih ne dobije ESCO pojam. Kada LLM bira ESCO pojam između 5 kandidata (varijanta E1), F1 uparivanja na test delu raste sa 0,12 na 0,40.
3. **Izbor E1 drži i na skupu koji sistem nije video.** Na Ivaninom skupu (drugi predmet, drugi izvor oglasa) E1 je takođe najbolja varijanta (F1 0,43).
4. **Procena pokrivenosti zavisi od metode.** Isti oglasi i isti predmet daju prosečnu pokrivenost od 9% do 44%, samo zbog načina prevođenja na ESCO. Zato uz svaki broj navodim metodu.
5. **ESCO pojmovi su ponekad preširoki.** Kada oglas i predmet padnu u isti široki pojam (npr. Git i go mod), sistem kaže „pokriveno“ iako se uče različite stvari. Zato uz F1 radim i kvalitativni pregled.
6. Na svih 35 oglasa i 5 predmeta (rečnik) smer u proseku pokriva **51%** veština koje oglas traži; najtraženije veštine koje nijedan predmet ne uči su communication, TypeScript, troubleshoot i JavaScript. Isto pokretanje sa varijantom E1 je u toku.

**Kako se čita ovaj dokument:** odeljak 2 objašnjava kako sistem radi i odakle dolazi svaki broj; odeljak 3 daje rezultate; odeljak 6 je dnevnik rada po nedeljama.

---

## 1. Projekat ukratko

1. Iz predmeta smera i iz oglasa za posao izvlačim **listu veština**.
2. Obe liste prevodim na **iste standardne pojmove** iz ESCO-a (evropski katalog veština), da bih mogao da ih uporedim.
3. Iz oglasa izbacujem **opšte zahteve** (motivacija, timski duh, strani jezik), jer nisu kompetencija studijskog programa.
4. Za svaki oglas računam **poklapanje u oba smera**: koliko traženih veština smer pokriva (oglas → smer) i koliko od onoga što smer uči oglas traži (smer → oglas).
5. Iz toga dobijam **jaz** (šta se traži, a ne uči) i **kandidate za zastareo sadržaj** (šta se uči, a ne traži).
6. Sve čuvam kao **dataset** (oglasi, predmeti, veštine, poklapanja) i kao **RDF graf**, nad kojim se analize rade SPARQL upitima.

**Istraživačko pitanje:** da li poređenje postaje tačnije kada predmetu dodam još izvora (ishode, sadržaj, materijale), i koji izvor najviše pomaže?

**Šta je novo u odnosu na najbliži rad (Turaev i sar., 2026):** oni koriste samo ishode učenja i 30 oglasa. Ja merim koliko svaki dodatni izvor o predmetu menja rezultat, na dva ručno označena skupa.

### 1.1 Kako projekat pokriva zadatak

| Zahtev iz zadatka | Gde se rešava | Stanje |
|---|---|---|
| Izdvojiti kompetencije iz kurikuluma i oglasa | 2.3 (izvlačenje veština) | urađeno |
| Uporediti ih | 2.4 i 2.6 (ESCO, poređenje) | urađeno |
| Šta kurikulum dobro pokriva | 2.6 (pokrivenost oglasa) | urađeno |
| Nedostaci | 2.7 (jaz), 2.8 (SPARQL upit za jaz) | urađeno |
| Zastareli sadržaji | 2.7 (uči se, a ne traži se) | urađeno |
| Obogatiti tekst predmeta (programi, ishodi, materijali) | 2.2 (nivoi V0–V3) | urađeno |
| Obogatiti oglase informacijama o firmama i industriji | 2.2 (`oglas_sa_opisom_firme`) | podržano u programu, **nije izmereno** |
| Standardna taksonomija (ESCO) | 2.4 | urađeno |
| Koji izvori najviše doprinose i kako ih kombinovati | 2.9, 3.3, 3.4 | urađeno za predmet; za oglas fali |
| Prototip za jedan domen | aplikacija (2.7), domen: FTN, smer Računarstvo i automatika | urađeno |
| Dataset kao rezultat (smernica profesora) | `rezultati/<naziv_pokretanja>/` (2.7) | urađeno |
| Predfilter oglasa, jedna mera F1, studija slučaja na dve baze (smernice profesora) | 2.5, 2.9, 3.4, 3.5 | urađeno |
| Studija slučaja na svim predmetima smera (smernica profesora) | `config_ra5.yaml` | u toku |
| Tekst od oko 10 strana, sa snimcima ekrana | `SEMINARSKI_PLAN.md` | plan napravljen |

### 1.2 Šta preuzimam od drugih radova, a šta radim drugačije

| | Turaev i sar. (2026) | Moj projekat |
|---|---|---|
| Program | Računarstvo, UAE University, 85 predmeta | FTN, Računarstvo i automatika, 5 predmeta |
| Šta čitaju iz predmeta | samo ishode učenja | opis, ishode, sadržaj, materijale (poredim šta pomaže) |
| Oglasi | 30, isečeni na rečenice-zahteve (483) | 35 sa HelloWorld.rs, ceo tekst oglasa; opšti zahtevi se izbacuju predfilterom |
| Izvlačenje veština | dva LLM-a | LLM (`gpt-oss-120b`) sa citatom; rečnik ESCO naziva kao osnovna linija |
| Standardizacija | ESCO, SBERT, prag 0,50 | ESCO: tačan naziv, inače višejezički embedding predloži 5 kandidata, a LLM bira (E1); poredim i put bez ESCO-a |
| Provera | uzorak od 50 zapisa, Cohenov κ = 0,79 | dva ručno označena skupa: moj (SOA, 20 oglasa) i Ivanin (ESI128, 20 oglasa); F1 uparivanja po ESCO URI-ju |
| Rezultat | jaz po oblastima | jaz + lista poslova za studenta + RDF graf sa SPARQL upitima |

- **Andonovikj i Boškoski (2024)** uparuju tekst sa ESCO veštinama samo embeddingom i kosinusnom sličnošću. Tu ideju koristim u **Putu B** (2.6) i u varijanti E0 (2.4).
- **Pelucchi i sar. (2026)** uparuju u dva koraka: embedding nađe nekoliko kandidata, LLM izabere tačan. Isti postupak koristim u glavnoj varijanti E1 (2.4).

---

## 2. Kako sistem radi i odakle dolaze rezultati

Ovaj odeljak opisuje sistem **onakav kakav danas radi**, sa pravim podacima i podešavanjima iz `config_soa.yaml`, `config_esi128.yaml` i `config_ra5.yaml`. Svaki korak je jedan fajl u `engine/`.

### 2.0 Ko šta radi

Sve korake radi **moj program u Python-u, automatski**, kada pokrenem `python pokreni.py`. LLM se koristi na tri mesta, i to samo ako je uključen u podešavanjima: za izvlačenje veština, za izbor ESCO pojma i za predfilter oglasa.

| Korak | Ko to radi | Kako, jednom rečenicom |
|---|---|---|
| Izvlačenje veština iz teksta | `engine/ekstrakcija.py` | LLM vrati listu veština sa citatom, a program proveri da citat postoji u tekstu (ili, u metodi rečnik, program traži ESCO nazive u tekstu) |
| Prevođenje na ESCO | `engine/esco.py` | tačan ESCO naziv ako postoji; inače embedding nađe 5 najsličnijih ESCO pojmova, a LLM bira pojam istog značenja ili nijedan |
| Predfilter oglasa | `engine/predfilter.py` | LLM za svaku veštinu iz oglasa kaže da li je stručna ili opšta; opšte ne ulaze u poređenje |
| Poređenje oglasa sa smerom | `engine/poredjenje.py` | za svaku veštinu iz oglasa proverava da li isti ESCO pojam postoji u nekom predmetu, pa broji |
| Rezultati i dataset | `engine/dataset.py` | sve tabele snima u `rezultati/<naziv_pokretanja>/` |
| RDF graf i SPARQL | `semanticki_veb/graf.py` | rezultat pretvara u RDF graf i nad njim pokreće SPARQL upite |
| Merenje tačnosti | `istrazivanje/evaluacija_zlatni.py` | rezultat programa poredi sa ručno označenim tačnim odgovorima |

**Da li je sve povezano preko ESCO-a?** Da (Put A, koji se podrazumevano koristi). I predmet i oglas idu kroz ESCO, a poređenje se radi tek između ESCO pojmova. Program ne pravi nove URI-je: svaka veština dobija URI postojećeg ESCO pojma. Veština za koju LLM ne nađe ESCO pojam ostaje samo kao tekst.

```
Oglas   → izvučene veštine → ESCO pojmovi → bez opštih zahteva ─┐
                                                                ├─ isti ESCO pojam = veština je pokrivena
Predmet → izvučene veštine → ESCO pojmovi ──────────────────────┘
```

Iz istog poređenja se računa u oba smera: **oglas → smer** (koliko od onoga što oglas traži smer pokriva) i **smer → oglas** (koliko od onoga što smer uči oglas traži). Kod Puta B se poslednji korak radi bez ESCO pojmova, poređenjem sličnosti naziva (2.6).

### 2.1 Tok podataka

```mermaid
flowchart TB
    subgraph ULAZ["Ulazni podaci (data/, nije javno)"]
        P["Predmeti RA (5)<br/>FTN stranice predmeta<br/>+ nastavni materijali (PDF → tekst)"]
        O["Oglasi (35)<br/>HelloWorld.rs, 04.12.2026"]
        E["ESCO v1.2.1<br/>13.960 veština + sinonimi"]
    end

    S1["1. Učitavanje<br/>tekst predmeta po nivou V0–V3"]
    S2["2. Izvlačenje veština<br/>LLM sa citatom (ili rečnik)"]
    S3["3. ESCO<br/>tačan naziv ili 5 kandidata embeddinga<br/>→ LLM bira (E1)"]
    S3b["3b. Predfilter<br/>opšti zahtevi iz oglasa van poređenja"]
    S4["4. Poređenje<br/>Put A: isti URI · Put B: sličnost ≥ 0,7"]
    S5["5. Rezultati<br/>rezultati/naziv_pokretanja/*.csv"]

    A["Aplikacija"]
    G["RDF graf + SPARQL"]
    M["Merenje tačnosti<br/>zlatni skupovi SOA i ESI128"]

    P --> S1
    O --> S1
    S1 --> S2 --> S3 --> S3b --> S4 --> S5
    E --> S3
    S5 --> A
    S5 --> G
    S5 --> M
```

### 2.2 Ulazni podaci: odakle su i šta sadrže

**Predmeti** (`data/predmeti_ra.json`). Za svaki predmet: naziv, opis (cilj), ishodi, sadržaj, literatura i nastavni materijali. Opis, ishodi i sadržaj su doslovno sa engleske stranice predmeta na ftn.uns.ac.rs. Materijali su samo predavanja i vežbe, bez ispita, skripti i tuđih projekata.

| Predmet | Godina, semestar | Nastavni materijali (znakova teksta) |
|---|---|---|
| System Modelling and Simulation (E232) | 2, zimski | ~524.000 |
| Databases 1 (RI43A) | 3, zimski (izborni) | ~455.000 |
| Service Oriented Architectures (E2E40N) | 4, letnji | ~313.000 |
| Basics of Parallel Programming and Software Tools (E23A2N) | 3, letnji (proveriti) | ~146.000 (delimično) |
| Algebra (E213A) | 1, zimski | ~90.000 |

Predmeti bez materijala (E214, E223A, E225) zamenjeni su 13.12.2026 (dnevnik, nedelja 08.–15.12.).

**Koliko teksta o predmetu sistem vidi** određuje podešavanje `nivo_predmeta` (to je osnova istraživačkog pitanja):

| Nivo | Polja koja se spajaju u tekst predmeta |
|---|---|
| V0 | naziv + opis |
| V1 | + ishodi |
| V2 | + sadržaj |
| V3 | + nastavni materijali |

**Oglasi** (`data/oglasi.csv`). 35 aktivnih oglasa sa HelloWorld.rs, preuzeto 04.12.2026: ceo tekst oglasa, naziv, firma, link, rok prijave, opis firme. Lični podaci (imejlovi, telefoni) su uklonjeni. Po izboru se tekstu oglasa dodaje opis firme (`oglas_sa_opisom_firme`); to još nije izmereno.

**ESCO** (`data/esco/skills_en.csv`). Evropski katalog veština, verzija 1.2.1, engleski, preuzet sa portala Evropske komisije. Za svaku veštinu koristim: URI (jedinstvena adresa), zvanični naziv, sinonime i opis. Ukupno 13.960 veština i 99.623 naziva sa sinonimima. Srpska verzija ESCO-a ne postoji.

### 2.3 Korak 2: izvlačenje veština iz teksta (`engine/ekstrakcija.py`)

Postoje dve metode; bira se u `config` fajlu (`ekstrakcija: llm` ili `recnik`).

**LLM (glavna metoda).** Model `gpt-oss-120b` preko besplatnog Groq API-ja, temperatura 0.
- Tekst se deli na delove do 6.000 znakova; za svaki deo LLM vraća listu veština i doslovni citat iz teksta.
- Veština čiji citat ne postoji u tekstu se odbacuje, da LLM ne bi izmišljao.
- Svi odgovori se čuvaju na disku (`.llm_kes/`), pa ponovno pokretanje daje iste rezultate i ne troši kvotu.
- Namerno nije Claude, jer je nacrt zlatnog skupa napravio Claude.

**Rečnik (osnovna linija za poređenje).** Program u tekstu traži sve ESCO nazive i sinonime.
- Tekst se pretvori u mala slova i latinicu, pa se prolazi jednom.
- Pogodak se računa samo na granici reči; duži naziv ima prednost („SQL Server“ pobeđuje „SQL“).
- Nazivi kraći od 4 znaka se ne traže, osim spiska pravih tehnologija (`c#`, `sql`, `git`, `php`…).
- Preskače se kratka lista običnih reči koje u ESCO-u znače nešto drugo („lead“, „plan“, „call“…). Na listu sme samo reč viđena kao greška van test dela zlatnog skupa.

### 2.4 Korak 3: prevođenje na ESCO (`engine/esco.py`)

Svaka izvučena veština dobija URI postojećeg ESCO pojma:

1. Ako je veština napisana isto kao neki ESCO naziv ili sinonim, uzima se taj pojam.
2. Ako nije, višejezički embedding (`paraphrase-multilingual-mpnet-base-v2`) nađe 5 najsličnijih ESCO pojmova (kandidati), a onda bira jedna od varijanti:

| Oznaka | Ko bira ESCO pojam među 5 kandidata |
|---|---|
| E0 | embedding: uzima najsličnijeg kandidata ako mu je sličnost bar 0,75, inače nijednog |
| **E1 (glavna)** | LLM (`gemini-3.5-flash-lite`): bira kandidata **istog značenja**, ili nijednog |
| E2 | isto kao E1, ali sme da izabere i **širi** pojam (npr. *Spring Boot* → *Java*) |
| E4 / E5 | kombinacija: gde je embedding siguran (≥ 0,75) važi njegov izbor, ostalo bira LLM kao u E1 / E2 |

- E1 odgovara smernici profesora: u ESCO prostoru su samo ESCO veštine, embedding samo predlaže kandidate, a o pojmu odlučuje LLM. Ostale varijante ostaju na bekendu, samo za poređenje.
- Embedding vektori svih 13.960 ESCO veština računaju se jednom i čuvaju na disku (`.embedding_kes/`).
- Prag 0,75 je podešen samo na delu razvoj (`istrazivanje/podesi_prag.py`); stari prag 0,5 bio je podešen za TF-IDF.
- Gemini dobija samo nazive veština i ESCO kandidate (50 veština po upitu), ne i nastavne materijale.

Važno za tumačenje grešaka: sinonim može da pripada pojmu neočekivanog naziva. Na primer, reč „design“ je u ESCO-u sinonim pojma *think creatively*.

### 2.5 Korak 3b: predfilter oglasa (`engine/predfilter.py`)

Oglasi pored stručnih veština traže i opšte stvari: motivaciju, timski duh, strani jezik, rad na daljinu. To nije kompetencija studijskog programa, pa takve zahteve izbacujem pre poređenja (smernica profesora).

- Posle ESCO koraka LLM dobija spisak različitih veština iz oglasa (50 po upitu) i za svaku kaže **S** (stručna: Python, Git, baze podataka, REST API, Docker, Scrum) ili **O** (opšta: motivacija, komunikativnost, timski duh, samostalnost, strani jezik, uslovi rada). Primeri u upitu su primeri sa konsultacija.
- Kada LLM ne odgovori za neku veštinu, ona ostaje (računa se kao stručna).
- Ako LLM nije uključen, rezervna pravila koriste ESCO oznaku *transversal* (prenosive veštine). Ta pravila prave greške (npr. *React* → *react to physical changes*), pa je glavni predfilter LLM.
- **Izvlačenje se meri pre filtera, a uparivanje posle.** Opšti zahtevi ne ulaze ni u poređenje ni u graf, ali se čuvaju u `vestine_oglasa_sve.csv`, sa oznakom `opsta`.
- Granične slučajeve (npr. sertifikati CKA/CKS, pair programming) nisam naknadno ispravljao, da sistem ne bude podešen prema rezultatu.
- Uključuje se u podešavanjima: `predfilter_oglasa: true`.

### 2.6 Korak 4: poređenje oglasa sa smerom (`engine/poredjenje.py`)

Veštine svih predmeta se spoje u jednu listu (to je „smer“), pa se za svaku stručnu veštinu iz oglasa odlučuje da li je pokrivena. Dva načina:

| | Put A: preko ESCO-a (podrazumevano) | Put B: bez ESCO-a |
|---|---|---|
| Kada je veština pokrivena | neki predmet ima **isti ESCO URI** | neki predmet ima veštinu čiji je naziv dovoljno **sličan** (sličnost ≥ 0,7) |
| Prednost | jasno i proverljivo | hvata i ono čega nema u ESCO-u |
| Mana | promaši ako je veština pogrešno mapirana | prag mora da se podesi (0,7 je još iz vremena TF-IDF-a) |

Za svaki oglas se računaju dve mere:

| Mera | Pitanje | Formula |
|---|---|---|
| **oglas → smer** | Koliko smer pokriva ovaj oglas? | pokrivene veštine oglasa / sve veštine oglasa |
| **smer → oglas** | Koliko od onoga što smer uči ovaj oglas traži? | veštine smera koje oglas traži / sve veštine smera |

**Primer: oglas O012 „Node.js Developer“ (WorkaNova)**, iz prvog pokretanja (`helloworld35`, metoda rečnik, stari spisak predmeta, bez predfiltera).

| Veština nađena u oglasu | ESCO pojam | Pokrivena? | Kojim predmetom |
|---|---|---|---|
| postgresql | PostgreSQL | da | Service Oriented Architectures |
| english | English | da | Service Oriented Architectures |
| design | think creatively | da (greška izvlačenja) | Programming Languages…, SOA |
| typescript | TypeScript | ne | — |
| communication | communication | ne | — |

Oglas → smer = 3/5 = **60%**; smer → oglas = 4,6% (smer uči mnogo više nego što ovaj oglas traži). Primer pokazuje i slabost rečnika: oglas traži i Node.js, REST API i transakcije, ali ih rečnik ne nalazi. Danas bi predfilter izbacio *english* i *communication*, jer su opšti zahtevi.

### 2.7 Korak 5: rezultati, dataset i aplikacija

Svako pokretanje (`python pokreni.py --config <fajl>`) snima rezultate u `rezultati/<naziv_pokretanja>/`. Ovo je i **dataset** projekta:

| Fajl | Šta sadrži |
|---|---|
| `oglasi.csv`, `predmeti.csv` | ulazni tekstovi (predmet na izabranom nivou V0–V3) |
| `vestine_oglasa.csv` | svaka stručna veština iz svakog oglasa: citat, ESCO pojam, da li je pokrivena i kojim predmetom |
| `vestine_oglasa_sve.csv` | sve veštine iz oglasa, i opšte, sa oznakom koju je dao predfilter |
| `vestine_predmeta.csv` | svaka veština iz svakog predmeta: citat, ESCO pojam |
| `poklapanja.csv` | za svaki oglas: broj veština, pokriveno, oglas → smer, smer → oglas, šta nedostaje |
| `jaz.csv` | veštine koje oglasi traže, a smer ne pokriva, poređane po broju oglasa |
| `zastareo.csv` | veštine koje predmeti uče, a nijedan oglas ne traži (kandidati, ne dokaz) |
| `config.yaml` | tačna podešavanja kojima su rezultati dobijeni |

**Aplikacija** (`streamlit run aplikacija.py`) samo čita ove fajlove i prikazuje ih; ništa ne računa iznova. Po smernici profesora ima dva prikaza, a prelazi se prekidačem u bočnom meniju, bez prijave.

| Prikaz | Kartice | Šta prikazuje |
|---|---|---|
| Korisnik (student) | Pretraga, Predmeti, Nov oglas | samo glavnu varijantu E1: koliko oglasa traži neku veštinu i u kom predmetu se uči; koje veštine predmet razvija i kojim oglasima pomaže; nalepljen nov oglas i šta student već uči |
| Administrator | sve korisničke, plus 1 Ulaz, 2 Izvlačenje, 3 ESCO, 4 Poređenje, 5 Za fakultet, Ocena sistema, Graf | svaki korak i svaku varijantu, listu opštih zahteva koje je predfilter izbacio, jaz i zastareo sadržaj, F1 svih varijanti na obe baze, RDF graf i SPARQL upite; može da izabere bilo koje pokretanje |

Kada se završi pokretanje na 5 predmeta (`ra5_E1_llm_isto`), korisnički prikaz sam prelazi na sve predmete smera.

### 2.8 RDF graf i SPARQL (`semanticki_veb/graf.py`)

Rezultat pokretanja se pretvara u RDF graf (biblioteka rdflib) i izvozi kao Turtle (`.ttl`), pa može da se otvori i u GraphDB-u, Protégé-u ili Apache Jena Fuseki-ju.

```
Predmet —ka:uci→ esco:Skill ←ka:trazi— Oglas —ka:firma→ Firma
Predmet —ka:pripadaSmeru→ Smer
```

- Sopstvena ontologija je mala (prostor imena `ka:`): klase Smer, Predmet, Oglas, Firma; svojstva `uci`, `trazi`, `firma`, `pripadaSmeru`.
- Veštine se ne izmišljaju: to su ESCO pojmovi sa svojim URI-jem (`http://data.europa.eu/esco/skill/...`) i nazivom `skos:prefLabel`. Zato se predmet i oglas „sreću“ u istom čvoru kada uče, odnosno traže isti pojam.
- Predfilter deluje i na graf: u njemu su samo stručne kompetencije.
- Četiri SPARQL upita (u aplikaciji, administrator → Graf): jaz (veštine koje traže bar 3 oglasa, a nijedan predmet ih ne uči); veštine koje se i uče i traže; pokrivenost oglasa izračunata u SPARQL-u; predmet koji pokriva najviše traženih veština.
- Pokreće se i iz terminala: `python -m semanticki_veb.graf --rezultati rezultati/esco_E1_llm_isto`.

### 2.9 Merenje tačnosti (`istrazivanje/`)

Da bih znao koliko sistem greši, poredim ga sa **ručno označenim (zlatnim) skupom**: za predmet i 20 oglasa zapisano je koje veštine stvarno postoje i da li ih predmet pokriva. Imam dva takva skupa:

| Skup | Predmet | Oglasi | Uloga |
|---|---|---|---|
| Moj (SOA) | Service Oriented Architectures | 20 sa HelloWorld.rs | na delu razvoj biram varijantu, na delu test merim |
| Ivanin (ESI128) | Uvod u baze podataka | 20 sa Infostuda | neviđen test: ništa ne biram niti podešavam |

- Oglasi su izabrani nasumično, srazmerno po vrsti posla (seme 0). Podela: 6 oglasa **razvoj** (smem da podešavam sistem), 14 oglasa **test** (samo merim).
- Poređenje ide po ESCO URI-ju. Odnos predmeta prema veštini ima 4 vrednosti (`pokriveno`, `djelimicno`, `preduslov`, `nije_pokriveno`), u formatu koji smo dogovorili Ivana i ja.
- **Glavna mera je jedna (smernica profesora): F1 uparivanja**, tj. da li sistem tačno kaže da predmet pokriva veštinu iz oglasa. Uz nju idu brojevi tačno pokriveno, lažno pokriveno i propušteno.
- Ostale mere su samo provera i po njima se ništa ne bira: F1 izvlačenja (samo korak 2) i F1 po tekstu (povezuje po citatu i sličnosti naziva, bez ESCO-a; pošteno prema Putu B, ali koristi isti embedding kao Put B, pa mu ide naruku).
- Programi: `evaluacija_zlatni.py` meri jedno pokretanje; `eksperimenti_zlatni.py` pokreće sistem 8 puta (V0–V3 × Put A/B); `eksperiment_esco.py` pokreće sve varijante E0–E5 i Put B; `sumarizacija.py` pravi zbirnu tabelu za oba skupa; `podesi_prag.py` bira prag na delu razvoj; `analiza_gresaka.py` za svaku zlatnu veštinu kaže gde se izgubila; `kvalitativno.py` za izabrane veštine kaže zašto su pokrivene ili nisu.
- Nacrt mog skupa je napravio LLM (Claude), a ja sam ga pregledao. Ivanin skup je označila Ivana; izmerio sam ga jednom, sa podešavanjima izabranim unapred na SOA (nedelja 16.–22.12.).

### 2.10 Odakle dolazi koji broj

| Broj u dnevniku | Fajl | Kako je dobijen |
|---|---|---|
| 51% prosečna pokrivenost (5 predmeta, rečnik) | `rezultati/helloworld35_5mat_mpnet/poklapanja.csv` | prosek kolone `oglas_smer` |
| 93 veštine u jazu | `rezultati/helloworld35_5mat_mpnet/jaz.csv` | broj redova |
| communication u 15 oglasa | `rezultati/helloworld35_5mat_mpnet/jaz.csv` | kolona `broj_oglasa` |
| prag 0,75 | `rezultati/podesavanje_praga.csv` | `podesi_prag.py`, deo razvoj |
| odziv i preciznost, V0–V3 (rečnik) | `rezultati_objavljeni/eksperimenti_zlatni_2026-12-06.csv` | `eksperimenti_zlatni.py`, test deo |
| odziv i preciznost, V0–V3 (LLM) | `rezultati/eksperimenti_zlatni.csv` | `eksperimenti_zlatni.py`, test deo |
| analiza grešaka | `analiza_gresaka.py` | iz sačuvanih odgovora, bez novih upita |
| F1 uparivanja E0–E5 i Put B, oba skupa | `rezultati/eksperiment_esco.csv`, `rezultati/eksperiment_esco_esi128.csv`, zbirno `rezultati/sumarizacija.md` | `eksperiment_esco.py`, pa `sumarizacija.py` |
| broj opštih zahteva koje je izbacio predfilter | `rezultati/esco_E1_llm_isto/vestine_oglasa_sve.csv`, `rezultati/esco_esi128_E1_llm_isto/vestine_oglasa_sve.csv` | kolona `opsta` |
| graf: broj trojki, veština, jaz po SPARQL-u | `semanticki_veb/graf.py` | `--rezultati rezultati/esco_E1_llm_isto` |
| kvalitativni nalazi | `rezultati/<naziv_pokretanja>/kvalitativno.md` | `kvalitativno.py` |

### 2.11 Šta je pripremljeno, a još se ne koristi ili nije izmereno

| Deo | Stanje |
|---|---|
| Opis firme uz oglas (`oglas_sa_opisom_firme`) | radi u programu, nije izmereno |
| E1 na svih 5 predmeta i 35 oglasa | u toku: 298 delova teksta, do 23.12. obrađen 181; besplatna kvota Groq-a, još oko 2–3 dana |
| Prag za Put B (`prag_b`) | nije podešen; Put B je sada samo za poređenje |
| Drugi višejezički embedding modeli (bge-m3, multilingual-e5) | nisu probani |
| Krouler za oglase | oglasi su preuzeti jednokratno; krouler ima samo osnovu (robots.txt, pauza) |

---

## 3. Rezultati do sada

### 3.1 Svi predmeti i svi oglasi (rečnik)

**Kako je dobijeno:** jednim pokretanjem `python pokreni.py`. Program je iz 5 predmeta i 35 oglasa izvukao veštine (metoda rečnik), preveo ih na ESCO i uporedio (Put A, nivo V3, bez predfiltera). Ovo **nije provera tačnosti**: pokazuje šta program kaže, ne da li je u pravu.

| Mera | `helloworld35` (06.12, 2 predmeta sa materijalima) | `helloworld35_5mat_mpnet` (13.12, svih 5 sa materijalima) |
|---|---|---|
| Veštine iz predmeta / iz oglasa | 79 / 360 | 144 / 360 |
| Prosečna pokrivenost oglasa (oglas → smer) | 46% | 51% |
| Veštine u jazu | 106 | 93 |
| Kandidati za zastareo sadržaj | 33 | 61 |

Najtraženije veštine koje nijedan predmet ne uči: communication (15 oglasa), TypeScript (9), troubleshoot (7), JavaScript (6). Deo rasta 46% → 51% je šum: rečnik u srpskim materijalima nalazi reči koje se samo pominju (PHP, German, Russian), a ključne teme (paralelno programiranje, kompajleri) ne prepoznaje. Isto pokretanje sa glavnom varijantom E1 i predfilterom je u toku (2.11).

### 3.2 Merenje na zlatnom skupu SOA (test deo, 14 oglasa, nivo V3)

**Kako je dobijeno:** za predmet SOA i 20 oglasa unapred su zapisani tačni odgovori (zlatni skup). Program je obradio iste tekstove, pa sam njegov odgovor uporedio sa tačnim, kao kad se test pregleda pomoću rešenja. Merim samo na 14 test oglasa, na kojima program nisam podešavao. Ovo je mera izvlačenja, pa se meri pre predfiltera.

- **Odziv:** od veština koje stvarno postoje, koliko ih je program našao. Odziv 30% znači da je od 10 stvarnih veština našao 3.
- **Preciznost:** od onoga što je program našao, koliko je zaista tačno. Preciznost 41% znači da je od 10 nađenih veština 4 tačno.

| Izvlačenje | Predmet: odziv / preciznost | Oglasi: odziv / preciznost |
|---|---|---|
| Rečnik | 62% / 14% | 30% / 41% |
| LLM, ESCO preko praga 0,75 (E0) | 64% / 21% | 30% / 49% |

### 3.3 Eksperiment V0–V3: koji izvor o predmetu pomaže (test deo)

**Kako je dobijeno:** isti program sam pokrenuo 8 puta (`python -m istrazivanje.eksperimenti_zlatni`), menjajući samo koliko teksta o predmetu SOA vidi (V0–V3) i način poređenja (Put A ili B). Eksperiment je rađen pre uvođenja predfiltera. Kolone: **tačno pokriveno** (zlatni skup i program kažu da SOA pokriva veštinu), **lažno pokriveno** (program kaže da pokriva, a ne pokriva), **propušteno** (SOA pokriva, a program to ne kaže ili veštinu nije ni našao). Ukupno ima 55 veština koje SOA bar delimično pokriva.

| Nivo | Rečnik: predmet odziv / preciznost | Rečnik: tačno / lažno / propušteno | LLM (E0): predmet odziv / preciznost | LLM (E0): tačno / lažno / propušteno |
|---|---|---|---|---|
| V0 (naziv + opis) | 23% / 50% | 0 / 0 / 55 | 0% / 0% | 0 / 0 / 55 |
| V1 (+ ishodi) | 23% / 50% | 0 / 0 / 55 | 23% / 100% | 0 / 0 / 55 |
| V2 (+ sadržaj) | 23% / 33% | 0 / 0 / 55 | 23% / 100% | 0 / 0 / 55 |
| V3 (+ materijali) | 62% / 14% | A: 8 / 16 / 47 · B: 10 / 16 / 45 | 64% / 21% | A: 4 / 9 / 51 · B: 10 / 20 / 45 |

**Tumačenje:** nastavni list SOA opisuje XML/SOAP, a materijali pokazuju Go, Docker i mikroservise, pa tek materijali daju poklapanje sa oglasima, sa obe metode izvlačenja. Cena je preciznost: usputna pominjanja u materijalima računaju se kao gradivo.

### 3.4 Izbor ESCO pojma: glavni rezultat za uparivanje (skup SOA, nivo V3, sa predfilterom)

Izvlačenje je u svim redovima isto (LLM); razlikuje se samo izbor ESCO pojma (2.4). Varijanta se bira po F1 uparivanja na delu razvoj, a na testu se samo meri.

| Varijanta | Razvoj (6 oglasa): tačno / lažno / propušteno | Razvoj F1 | Test (14 oglasa): tačno / lažno / propušteno | Test F1 |
|---|---|---|---|---|
| E0 (Put A, embedding) | 3 / 5 / 19 | 0,20 | 4 / 9 / 51 | 0,12 |
| Put B (bez ESCO-a) | 5 / 7 / 17 | 0,29 | 10 / 17 / 45 | 0,24 |
| **E1 (LLM, isto značenje)** | 13 / 15 / 9 | **0,52** | 20 / 24 / 35 | **0,40** |
| E2 (LLM, isto ili širi) | 14 / 19 / 8 | 0,51 | 24 / 31 / 31 | 0,44 |
| E4 (kombinacija, kao E1) | 13 / 18 / 9 | 0,49 | 22 / 22 / 33 | 0,44 |
| E5 (kombinacija, kao E2) | 14 / 21 / 8 | 0,49 | 26 / 30 / 29 | 0,47 |

Izabrana je **E1**. Na testu je više od tri puta bolja od E0 (F1 0,40 prema 0,12). Razlike između E1, E2, E4 i E5 su nekoliko redova i ne treba ih tumačiti; detalji i ograde su u dnevniku, nedelje 08.–15.12. i 16.–22.12. Pre predfiltera E1 je na testu imala 20 / 30 / 35 i F1 0,38.

### 3.5 Neviđeni test: Ivanin skup (ESI128, nivo V3, sa predfilterom)

**Kako je dobijeno:** isti program, sa istim podešavanjima za svaku varijantu, pokrenut na Ivaninom skupu (predmet Uvod u baze podataka, 20 oglasa sa Infostuda). Na ovom skupu ništa nisam birao niti podešavao.

| Varijanta | SOA: F1 razvoj (izbor) | SOA: F1 test | ESI128 test: tačno / lažno / propušteno | ESI128: F1 test |
|---|---|---|---|---|
| E0 (embedding, prag 0,75) | 0,20 | 0,12 | 5 / 0 / 26 | 0,28 |
| **E1 (LLM, isto značenje)** | **0,52** | **0,40** | 10 / 6 / 21 | **0,43** |
| E2 (LLM, isto ili širi) | 0,51 | 0,44 | 10 / 12 / 21 | 0,38 |
| E4 (kombinacija, kao E1) | 0,49 | 0,44 | 8 / 6 / 23 | 0,35 |
| E5 (kombinacija, kao E2) | 0,49 | 0,47 | 8 / 13 / 23 | 0,31 |
| Put B (bez ESCO-a) | 0,29 | 0,24 | 8 / 3 / 23 | 0,38 |

- E1 je izabrana na SOA i **najbolja je i na Ivaninom skupu** (0,43). Izbor napravljen na jednom predmetu i jednom izvoru oglasa drži i na drugom.
- Varijante koje smeju da biraju i širi pojam nisu stabilne: E5 je najbolja na SOA testu (0,47), a na ESI128 je pretposlednja (0,31). E1 je stabilna na oba skupa (0,40 i 0,43).
- Put B je po glavnoj meri slabiji na oba skupa. Po meri po tekstu je bolji (SOA 0,55, ESI128 0,33), ali ta mera koristi isti embedding kao Put B, pa je samo provera.
- Ivanin deo razvoj ima samo 6 pozitivnih redova, pa tu sve varijante daju skoro isto (0,25–0,29); na njemu se ništa i ne bira.

### 3.6 Predfilter oglasa

| | SOA (moj skup) | ESI128 (Ivanin skup) |
|---|---|---|
| Izbačeno opštih zahteva | 105 od 680 (15%) | 139 od 509 (27%) |
| E1 na testu: lažno pokriveno | 30 → 24 (tačno pokriveno ostaje 20) | 6 |
| E1 na testu: F1 uparivanja | 0,38 → 0,40 | 0,43 |

Izbačeni su npr. engleski jezik, komunikacija, timski rad, proaktivnost, radoznalost, samostalan rad, rad na daljinu i dežurstva. Granični slučajevi su sertifikati CKA/CKS, pair programming, učešće u design review-u i *solve technical problems*. Predfilter malo popravlja preciznost, a ne gubi tačna pokrivanja.

### 3.7 Kvalitativni nalazi i graf: šta F1 ne pokazuje

**Kako je dobijeno:** `python -m istrazivanje.kvalitativno --rezultati rezultati/<naziv_pokretanja>` za praćene veštine (Git, Python, Java, TypeScript, JavaScript, SQL, Docker, REST, Linux, testiranje) kaže zašto su pokrivene ili nisu.

| Vrsta | Primer | Šta se dešava |
|---|---|---|
| Lažno pokriveno preko preširokog ESCO pojma | Git (SOA) | Git dobija pojam *tools for software configuration management*; predmet pominje go mod, koji dobija isti pojam, pa je Git „pokriven“ iako ga predmet ne uči |
| | Linux (ESI128) | Linux dobija pojam *operating systems*; predmet o bazama pominje datotečni sistem |
| | TypeScript, JavaScript (SOA) | predmet pominje JSON, koji je takođe preslikan na JavaScript |
| Propušteno: postoji u predmetu, nije izvučeno | Python (SOA) | reč postoji u materijalima, ali je izvlačenje ne izdvaja kao veštinu |
| Pravi jaz | ESI128 | Python (6 oglasa), cloud (5), AI (5), Git, TypeScript, Docker, AWS |

**Graf za SOA (E1):** 1.499 trojki, 1 predmet, 20 oglasa, 18 firmi, 356 ESCO veština. SPARQL upit za jaz daje: conduct ICT code review (8 oglasa), principles of artificial intelligence (7), Python (6), debug software (4), PHP, green computing, web application security threats (po 3). Engleski i komunikacija više nisu u jazu, jer ih je predfilter izbacio.

**Zaključak.** ESCO pojmovi su ponekad preširoki. To je glavno ograničenje poređenja preko ESCO-a i razlog zašto je kvalitativni pregled potreban pored F1. Da li jaz za ESI128 uči neki drugi predmet smera, pokazaće pokretanje na 5 predmeta.

---

## 4. Ograničenja i otvorena pitanja

- **Zlatni skup:** nacrt mog skupa napravio je LLM (Claude), a predmet SOA nisam slušao. Zato sistem koristi druge modele (`gpt-oss-120b`, Gemini), ali prednost LLM sistema na ovom skupu nije isključena. Ivanin skup, koji je označila Ivana, potvrđuje izbor E1 (F1 0,43).
- **Jedan anotator:** svaki zlatni skup je označila jedna osoba, pa saglasnost anotatora nije merena.
- **Mali uzorak:** deo razvoj ima 6 oglasa, test 14 oglasa i 55 redova uparivanja (SOA), odnosno 31 (ESI128). Razlike od nekoliko redova nisu pouzdane.
- **Postupak:** analizu grešaka i promenu kriterijuma (izvlačenje → uparivanje) uradio sam posle uvida u test rezultate (dnevnik, nedelja 08.–15.12.). Predfilter je uveden po smernici profesora i nije podešavan prema rezultatima.
- **Predfilter:** odlučuje LLM; granični slučajevi nisu ručno ispravljani.
- **Prevođenje na ESCO:** tehnologije kojih nema u ESCO-u (Docker, Spring Boot, Go) dobijaju samo širi pojam ili nijedan; višeznačne reči daju besmislene parove (*Playwright* → *work with playwrights*); preširoki pojmovi daju lažna pokrivanja (Git i go mod, 3.7).
- **Mera:** F1 po ESCO URI-ju ne vidi veštine bez ESCO pojma; mera po tekstu ide naruku Putu B.
- **Srpski tekst:** ESCO nema srpski. Rečnik na srpskim materijalima pravi šum; LLM i višejezički model to delimično rešavaju.
- **Besplatni API-ji:** dnevne kvote (Groq, Gemini). Zbog njih je za izbor ESCO pojma korišćen manji model (`gemini-3.5-flash-lite`), koji pravi više grešaka, a pokretanje na 5 predmeta traje više dana.
- **Pokrivenost zavisi od metode:** na istim podacima od 9% do 44%. Zaključci o relevantnosti kurikuluma moraju da navedu metodu.
- **Oglasi:** 35 umesto ciljanih ~200; uslove korišćenja HelloWorld.rs treba zapisati; LinkedIn zabranjuje automatsko prikupljanje.
- **Materijali** su dobijeni od kolega; ne objavljuju se i ne šalju se servisima koji ih mogu koristiti za treniranje.

**Rešeno:** ESCO nema srpsku verziju (28 jezika, hrvatski postoji) · Docker i Spring Boot ne postoje u ESCO v1.2.1 · predmeti: 5 predmeta RA, svi sa materijalima · oglasi: HelloWorld.rs (35, 04.12.2026) · Ivanin skup: ESI128 i 20 oglasa sa Infostuda, izmeren jednom · glavna varijanta: E1 · glavna mera: F1 uparivanja.

**Van opsega (dalji rad):** proširivanje ESCO-a pojmovima koje nađe LLM, a kojih u ESCO-u nema.

---

## 5. Sledeći koraci

| # | Šta radim | Status |
|---|---|---|
| 1 | E1 na svih 5 predmeta i 35 oglasa i jedan zaključak za ceo kurikulum | u toku, još oko 2–3 dana |
| 2 | Kvalitativni pregled za ceo smer i snimci ekrana aplikacije (3–4) | posle 1 |
| 3 | Tekst rada (~10 strana): uvod, podaci, metod, izbor E1, rezultati na dve baze, studija slučaja, zaključak | plan postoji; delovi koji ne zavise od 1 pišu se odmah |
| 4 | Izmeriti da li opis firme u oglasu pomaže (`oglas_sa_opisom_firme`) | nije urađeno; ako ostane vremena |
| 5 | Intervali poverenja (bootstrap po oglasima) za 3.4 i 3.5 | nije urađeno; ako ostane vremena |
| 6 | Proširivanje ESCO-a (npr. Spring Boot → Java) i jači model za izbor ESCO pojma | van opsega, dalji rad |
| 7 | Merenje na Ivaninom skupu (ESI128) | **urađeno** (3.5) |

---

## 6. Dnevnik rada po nedeljama

### Nedelja 26.10.–01.11.2026: literatura i prve konsultacije

- Pregledao sam 12 izvora, a 5 pročitao u celini (Andonovikj i Boškoski 2024; Senger i sar. 2024; Patterson 2026; Pelucchi i sar. 2026; Turaev i sar. 2026). Dokument: `Projekat11.docx`.
- Najbliži rad je Turaev i sar. (2026): veštine iz ishoda učenja, ESCO, 30 oglasa. Nisam našao rad koji meri koliko svaki dodatni izvor o predmetu pomaže; to je moj doprinos.
- Konsultacije (28.10.): osloniti se na Turaeva, ali sa više izvora; metodologiju opisati konkretno; veštine svesti na ESCO; višejezički embedding (srpski + engleski); razdvojiti softverski i istraživački deo; domen FTN Novi Sad. Repozitorijum je podeljen sa profesorom.

### Nedelja 02.–08.11.2026: metodologija

- Metodologiju sam prepisao kao niz koraka sa primerom, da bude jasno šta ulazi i šta izlazi iz svakog koraka.
- Izbacio sam ono što za sada ne koristim (složen indeks usklađenosti, mere za rangiranje).

### Nedelja 09.–15.11.2026: arhitektura

- Dodao sam arhitekturu sistema: delovi sistema i put podataka kroz njih.
- Proverio sam da ESCO nema srpsku verziju.
- Zapisao sam koje ideje uzimam iz drugih radova (Andonovikj i Boškoski za Put B, Pelucchi za izbor ESCO pojma u dva koraka).

### Nedelja 16.–22.11.2026: jedan dokument

- Dnevnik i arhitekturu sam spojio u jedan dokument.

### Nedelja 23.–29.11.2026: smernice i prva verzija programa

- Smernice sa časa (23.11.): 2–3 predmeta sa nastavnim materijalima; generički program; mera poklapanja za svaki oglas, u oba smera; dataset kao rezultat; Ivanin dataset kao test skup; preispitati tehniku izvlačenja; sledeći korak je implementacija.
- Napravio sam prvu verziju programa: ceo tok od tekstova do rezultata, sve podesivo u `config.yaml`, dve tehnike izvlačenja: rečnik (koristi se) i LLM (pripremljen, za sada isključen).
- Preuzeo sam pravi ESCO (v1.2.1, 13.960 veština).
- Prva zapažanja sa pravim ESCO-om: Docker i Spring Boot ne postoje u ESCO-u; rečnik pravi greške kod običnih reči („design“ → *think creatively*).
- Konsultacije (25.11.): uzeti predmete RA, fokus na jedan predmet, materijali od koleginice Sare, oglasi sa HelloWorld.rs.

### Nedelja 30.11.–07.12.2026: pravi podaci, test skup i prvo merenje

**Šta sam uradio.**
- **Pravi podaci:** 5 predmeta RA (Algebra i SOA sa materijalima) i 35 aktivnih oglasa sa HelloWorld.rs. Pokretanje na svim podacima je nazvano `helloworld35` (odeljak 3.1).
- **Popravke metode rečnik:** program je bio spor (15 minuta), sada radi za oko 18 sekundi; izbacio sam kratke reči koje su postajale lažne veštine („it“, „pr“, „rt“).
- **Pregledao sam Ivanin test skup** (predmet ESI128, 20 oglasa sa Infostuda) i preuzeo njen format.
- **Napravio sam svoj test skup** za predmet SOA i 20 oglasa (nacrt je napravio LLM, ja sam ga pregledao), podelio ga na 6 oglasa za podešavanje (razvoj) i 14 za merenje (test) i poslao ga Ivani.
- **Izmerio sam sistem** na test skupu i **pustio eksperiment V0–V3** (odeljci 3.2 i 3.3).
- **Preuredio sam dnevnik:** pregled na početku, opis sistema kakav danas radi, rezultati na jednom mestu, dnevnik po nedeljama.

**Jedna ispravka u merenju.** U programu postoji kratka lista reči koje rečnik preskače, jer u ESCO-u znače nešto drugo. Tri reči na toj listi (absorb, crafting, purchase) izabrao sam gledajući baš test oglase. To je kao da pogledam rešenja pre testa, pa sam ih izbacio i uveo pravilo: na listu sme samo reč koju sam video van test oglasa. Rezultat se skoro nije promenio (preciznost 42% → 41%).

**Šta sam naučio.**
- Za SOA tek nastavni materijali daju poklapanje sa oglasima; sam nastavni list ne daje nijedno.
- Rečnik ne nalazi većinu veština iz oglasa (129 od 184 u test delu).

**Odluka.** Fokusiram se na jedan predmet, SOA, jer za njega imam materijale i test skup. Ivanin test skup koristim tek na kraju, jednom, kada moj sistem bude gotov.

**Sledeće:** bolje izvlačenje veština i izbor višejezičkog embedding modela.

### Nedelja 08.–15.12.2026: materijali za sve predmete, LLM izvlačenje, analiza grešaka i izbor ESCO pojma

**Šta sam uradio.**
- **Svih 5 predmeta sada ima nastavne materijale.** Predmete bez materijala (E214, E223A, E225) zamenio sam predmetima RA za koje imam predavanja i vežbe: System Modelling and Simulation (E232), Databases 1 (RI43A) i Basics of Parallel Programming and Software Tools (E23A2N); Algebra i SOA su ostali. Nastavni listovi su doslovno sa sajta FTN-a. Pregledao sam i materijale za SIMS, ISA, Mobilne aplikacije i Poslovnu informatiku, ali su nepotpuni.
- **Zamenio sam TF-IDF višejezičkim embedding modelom** (`paraphrase-multilingual-mpnet-base-v2`). TF-IDF ne zna da su „baze podataka“ i „databases“ isto. Uz rečnik model ne menja rezultat (rečnik već nalazi tačne ESCO nazive), ali je potreban za LLM izvlačenje.
- **Uključio sam LLM izvlačenje veština.** Model je `gpt-oss-120b` preko besplatnog Groq API-ja, sa temperaturom 0. Za svaku veštinu LLM vraća i citat, a program proverava da citat zaista postoji u tekstu. Svi odgovori se čuvaju na disku (`.llm_kes/`), pa ponovno pokretanje daje iste rezultate i ne troši kvotu.
- **Podesio sam prag za ESCO** (`prag_esco`) samo na delu razvoj (6 oglasa). Najbolji F1 je na pragu 0,75 (program `podesi_prag.py`); stari prag 0,5 davao je mnogo lažnih parova (npr. *Microservices* → *microfinance*).
- **Ponovio sam eksperiment V0–V3 × Put A/B** sa LLM izvlačenjem.
- **Napravio sam analizu grešaka** (`analiza_gresaka.py`). Za svaku veštinu iz zlatnog skupa program kaže gde se izgubila: nije izvučena, izvučena je bez ESCO pojma ili je dobila pogrešan ESCO pojam.
- **Probao sam da LLM bira ESCO pojam** između 5 kandidata koje nađe embedding (ideja iz rada Pelucchi i sar.), u dve varijante: samo pojam istog značenja i pojam istog značenja ili najbliži širi.

**Rezultat 0: svi predmeti i svi oglasi (rečnik).** Sa materijalima za svih 5 predmeta prosečna pokrivenost oglasa je porasla sa 46% na 51%, a jaz se smanjio sa 106 na 93 veštine (odeljak 3.1). Ručna provera pokazuje da je deo rasta šum: rečnik u srpskim materijalima nalazi reči koje se samo pominju (PHP, German, Russian), a ključne teme (paralelno programiranje, kompajleri) ne prepoznaje.

**Kako je dobijeno (rezultati 1–5).** Sve je mereno na zlatnom skupu SOA, isto kao u 3.2 i 3.3: varijantu biram samo po delu razvoj (6 oglasa), a na delu test (14 oglasa) samo merim. Rezultati 1–4 su sa test dela. Oznake varijanti E0–E5 objašnjene su u odeljku 2.4. Sve je rađeno pre uvođenja predfiltera.

**Rezultat 1: LLM izvlačenje (test deo, nivo V3).**

| | Predmet: odziv / preciznost | Oglasi: odziv / preciznost |
|---|---|---|
| Rečnik (prošla nedelja) | 62% / 14% | 30% / 41% |
| LLM, prag 0,75 (E0) | 64% / 21% | 30% / 49% |

LLM je tačniji (preciznost iz oglasa 41% → 49%), ali ne nalazi više veština. To me je iznenadilo, pa sam napravio analizu grešaka.

**Rezultat 2: analiza grešaka (184 veštine iz test oglasa, varijanta E0).**

| Gde se veština izgubila | Broj | Udeo |
|---|---|---|
| pronađena, sa tačnim ESCO pojmom | 55 | 30% |
| izvučena, ali bez ESCO pojma (sličnost ispod praga) | 82 | 45% |
| izvučena, ali sa pogrešnim ESCO pojmom | 18 | 10% |
| uopšte nije izvučena | 29 | 16% |

Od 82 veštine bez ESCO pojma, njih 61 u zlatnom skupu ima vezu „šire“: u ESCO-u nema tačnog pojma, nego samo šireg (npr. *Spring Boot* → *Java*). Tačan pojam je među 5 kandidata embeddinga u 42 od 100 promašaja.

**Ovim ispravljam zaključak iz prošle nedelje.** Najveći problem nije izvlačenje nego **prevođenje na ESCO**. LLM izvuče skoro sve, ali embedding ne nađe ESCO pojam ili nađe pogrešan.

**Rezultat 3: ko bira ESCO pojam, mereno na izvlačenju (test deo, nivo V3, Put A).** Izvlačenje je u sva tri reda isto (LLM). ESCO pojam u E1 i E2 bira `gemini-3.5-flash-lite` (besplatni Google API, 50 veština po upitu; šalju se samo nazivi veština i ESCO kandidati, ne materijali).

| Varijanta | Ko bira ESCO pojam | Odziv | Preciznost | F1 | Prosečna pokrivenost oglasa |
|---|---|---|---|---|---|
| E0 | embedding, prag 0,75 | 30% | 49% | 0,37 | 9% |
| E1 | LLM, samo isto značenje | 52% | 31% | 0,39 | 36% |
| E2 | LLM, isto ili širi pojam | 51% | 29% | 0,37 | 44% |

Po F1 izvlačenja na delu razvoj najbolji je E0. LLM izbor nađe mnogo više veština, ali dodaje i mnogo pogrešnih. Neke greške su besmislene (*Playwright*, alat za testiranje → *work with playwrights*; *GCP* → *green computing*). Neke „greške“ su verovatno tačne, ali ih nema u zlatnom skupu (*proaktivnost* → *think proactively*).

**Rezultat 4: uparivanje sa predmetom (test deo, nivo V3).** Zlatni skup ima 55 veština iz oglasa koje SOA bar delimično pokriva (`pokriveno`, `djelimicno` ili `preduslov`).

| | Tačno pokriveno | Lažno pokriveno | Propušteno | Nađeno od 55 | Kad kaže „pokriveno“, tačno je |
|---|---|---|---|---|---|
| Put A (E0) | 4 | 9 | 51 | 7% | 31% |
| Put B (bez ESCO-a) | 10 | 20 | 45 | 18% | 33% |
| Put A + LLM izbor (E1) | 20 | 30 | 35 | 36% | 40% |
| Put A + LLM izbor, širi pojam (E2) | 24 | 36 | 31 | 44% | 40% |

Na nivoima V0–V2 sistem i dalje ne nalazi nijedno pokrivanje (0 / 0 / 55), isto kao sa rečnikom.

**Rezultat 5: izbor varijante po uparivanju i kombinacija embeddinga i LLM-a.** Pošto je cilj projekta uparivanje, a ne izvlačenje, uparivanje sam izmerio i na delu razvoj i izračunao F1 uparivanja. Probao sam i kombinaciju: kad je embedding siguran (sličnost ≥ 0,75), važi njegov izbor, a LLM bira samo ostale (E4, E5). Sve je izračunato iz sačuvanih odgovora, bez novih upita.

- Po F1 uparivanja na delu razvoj najbolja je **E1** (0,50). Na testu ima F1 0,38, **tri puta više** od E0 (0,12) i bolje od Puta B (0,24).
- Kombinacija (E4, E5) nije pomogla onako kako sam očekivao: na razvoju je malo slabija od E1. Kada je embedding siguran, LLM je uglavnom birao isto ili bolje, pa davanje prednosti embeddingu ne popravlja preciznost. Na testu su E4 i E5 nešto bolji, ali biram po razvoju, a razlike su u okviru nekoliko redova.

**Odluka.** Glavna varijanta je od sada **E1**: LLM izvlači veštine (`gpt-oss-120b`), embedding nađe 5 ESCO kandidata, a LLM (`gemini-3.5-flash-lite`) bira kandidata istog značenja.

**Važna napomena o postupku.** Dve stvari sam uradio posle uvida u test rezultate:
1. analizu grešaka (Rezultat 2) radio sam na test delu, a iz nje je nastala ideja za E1 i E2;
2. kriterijum izbora (izvlačenje → uparivanje) promenio sam posle uvida u test rezultate.

Sam izbor varijante napravljen je na delu razvoj, ali to treba imati u vidu. Zato je konačna provera Ivanin skup (ESI128), koji sistem nije video i koji je za drugi predmet.

**Šta sam naučio.**
- Usko grlo je ESCO mapiranje, a ne izvlačenje.
- Izbor po izvlačenju nije isto što i izbor po uparivanju: po izvlačenju je najbolji E0, a po uparivanju, što je glavni cilj projekta, E1. Brojevi su mali (55 veština), pa razliku od nekoliko redova ne treba tumačiti, ali razlika 4 → 20–24 tačno pokrivenih je velika.
- **Procena pokrivenosti zavisi od metode:** isti oglasi i isti predmet daju prosečnu pokrivenost od 9% do 44%. Zato u rezultatima uvek moram da navedem kojom metodom su dobijeni.
- Materijali (V3) ostaju jedini izvor posle kog predmet počinje da se poklapa sa oglasima.

**Ograničenja.**
- Nacrt zlatnog skupa napravio je LLM (Claude). Zato sam za sistem koristio druge modele (`gpt-oss-120b`, Gemini), ali prednost LLM sistema na ovom skupu i dalje nije isključena.
- Besplatni API-ji imaju dnevne kvote. `gemini-3.8-flash` je stao posle oko 10 upita, pa sam prešao na manji `gemini-3.5-flash-lite`, koji pravi više grešaka.
- Deo razvoj ima samo 6 oglasa, pa je izbor varijante nesiguran.

**Sledeće.**
1. Izmeriti da li opis firme u oglasu pomaže (`oglas_sa_opisom_firme`), sa varijantom E1.
2. Intervali poverenja (bootstrap po oglasima), da se vidi koje razlike između varijanti su stvarne.
3. Mala tabela za tehnologije kojih nema u ESCO-u (npr. Spring Boot → Java), napravljena samo na delu razvoj, i jači model za izbor ESCO pojma.
4. Početi tekst rada (pregled srodnih istraživanja).
5. Na kraju: test na Ivaninom skupu.

### Nedelja 16.–22.12.2026: smernice sa konsultacija, predfilter oglasa, test na Ivaninom skupu i RDF graf

**Smernice sa konsultacija (15.12.2026).**
1. Uloge treba razdvojiti. U ESCO prostoru su samo ESCO veštine. Embedding samo predlaže kandidate, a ako odgovarajućeg pojma nema, odlučuje LLM.
2. Glavni način treba pokazati kroz studiju slučaja na širem skupu, tj. na svim predmetima.
3. Glavna mera je jedna: F1.
4. Oglase treba predfiltrirati, jer opšti zahtevi (motivacija, timski duh, strani jezik) nisu kompetencija studijskog programa.
5. Na bekendu ostaju sve varijante, a na frontu samo izabrana. Treba razdvojiti prikaz za administratora i za korisnika, bez prijave.
6. Studija slučaja se radi na dve baze, mojoj i Ivaninoj.
7. Graf treba pogledati i kvalitativno (npr. Git je bitan, a ne vidi se).
8. Proširivanje ESCO-a pojmovima koje nađe LLM.
9. Seminarski rad od oko 10 strana, sa snimcima ekrana.

**Šta sam uradio.**
- **Glavna varijanta je E1 (smernica 1).** Embedding predlaže 5 ESCO kandidata, a LLM bira pojam istog značenja ili nijedan. U tom slučaju veština ostaje samo kao tekst. Put B ostaje samo za poređenje.
- **Jedna glavna mera (smernica 3):** F1 uparivanja, tj. da li predmet pokriva veštinu iz oglasa, poređeno po ESCO URI-ju. Ostale mere (F1 izvlačenja i F1 po tekstu) su samo provera i po njima se ništa ne bira. Zbirnu tabelu pravi `istrazivanje/sumarizacija.py` u `rezultati/sumarizacija.md`.
- **Predfilter oglasa (smernica 4, `engine/predfilter.py`, odeljak 2.5).** LLM za svaku veštinu iz oglasa kaže da li je stručna ili opšta. Opšte veštine ne ulaze u poređenje ni u graf. Granične slučajeve nisam naknadno ispravljao, da sistem ne bude podešen prema rezultatu.
- **Aplikacija (smernica 5, odeljak 2.7).** U bočnom meniju je prekidač korisnik/administrator, bez prijave. Korisnik vidi samo E1. Administrator vidi sve korake i varijante, merenja, listu opštih zahteva, graf i SPARQL.
- **Test na Ivaninom skupu (smernica 6, odeljak 3.5).** Ivanin skup (ESI128) izmerio sam istim protokolom, sa podešavanjima izabranim unapred na SOA. Na njemu ništa nisam birao niti podešavao.
- **RDF graf i SPARQL (odeljak 2.8).** Rezultat pokretanja se pretvara u RDF graf; predmet i oglas se „sreću“ u istom ESCO čvoru. Napravio sam 4 SPARQL upita (jaz, veštine koje se i uče i traže, pokrivenost oglasa, predmet koji pokriva najviše traženih veština).
- **Kvalitativni pregled (smernica 7, `istrazivanje/kvalitativno.py`, odeljak 3.7).** Za praćene veštine program kaže zašto su pokrivene ili nisu. Moguća su četiri razloga: pokrivena po nazivu, pokrivena preko istog šireg ESCO pojma, reč postoji u predmetu ali nije izvučena, ili pravi jaz.
- **Pokretanje E1 na svih 5 predmeta i 35 oglasa (smernica 2, `config_ra5.yaml`)** je u toku. Do 23.12. obrađeno je 181 od 298 delova teksta. Zbog besplatne dnevne kvote Groq-a završiće se za oko 2–3 dana. Model je isti kao u merenju (`gpt-oss-120b`), da rezultati budu uporedivi.
- **Plan seminarskog rada (smernica 9):** `SEMINARSKI_PLAN.md`, sa odeljcima i brojem strana.
- **Proširivanje ESCO-a (smernica 8)** je van opsega ovog projekta i navodi se kao dalji rad.

**Rezultat 1: predfilter (odeljak 3.6).** Izbačeno je 105 od 680 veština iz oglasa (SOA) i 139 od 509 (ESI128). Za E1 na SOA testu lažnih pokrivanja je manje (30 → 24), a tačna pokrivanja ostaju (20); F1 0,38 → 0,40.

**Rezultat 2: F1 uparivanja na obe baze (odeljak 3.5).**

| Varijanta | SOA: F1 razvoj (izbor) | SOA: F1 test | ESI128: F1 test |
|---|---|---|---|
| E0 (embedding, prag 0,75) | 0,20 | 0,12 | 0,28 |
| **E1 (LLM, isto značenje)** | **0,52** | **0,40** | **0,43** |
| E2 (LLM, isto ili širi) | 0,51 | 0,44 | 0,38 |
| E4 (kombinacija, kao E1) | 0,49 | 0,44 | 0,35 |
| E5 (kombinacija, kao E2) | 0,49 | 0,47 | 0,31 |
| Put B (bez ESCO-a) | 0,29 | 0,24 | 0,38 |

E1 ima najbolji F1 na razvoju SOA i zato je izabrana; na Ivaninom skupu je takođe najbolja. Varijante koje smeju da biraju širi pojam nisu stabilne (E5: najbolja na SOA, pretposlednja na ESI128).

**Rezultat 3: kvalitativni nalazi (odeljak 3.7).** Git je na SOA „pokriven“ samo zato što i Git i go mod dobijaju isti široki ESCO pojam. Linux na ESI128 je „pokriven“ preko pojma *operating systems*. Python postoji u materijalima SOA, ali nije izvučen. Pravi jaz na ESI128: Python, cloud, AI, Git, TypeScript, Docker, AWS.

**Šta sam naučio.**
- Izbor E1 je potvrđen na neviđenom skupu drugog predmeta, što je najjači rezultat do sada.
- ESCO pojmovi su ponekad preširoki. Kada oglas i predmet padnu u isti široki pojam, sistem kaže „pokriveno“ iako se uče različite stvari. Zato je kvalitativni pregled potreban pored F1.
- Predfilter malo popravlja preciznost (manje lažnih pokrivanja), a ne gubi tačna pokrivanja.

**Ograničenja.**
- Svaki zlatni skup je označila jedna osoba, pa saglasnost anotatora nije merena.
- Predfilter radi LLM (Gemini), a granični slučajevi nisu ručno ispravljani.
- Mera po ESCO URI-ju ne vidi veštine bez ESCO pojma. Mera po tekstu ide naruku Putu B, jer koristi isti embedding.
- Ivanin deo razvoj ima samo 6 pozitivnih redova, pa na njemu varijante ne mogu da se razlikuju.

**Sledeće.**
1. Završiti pokretanje na 5 predmeta, pa uraditi kvalitativni pregled za ceo smer i snimke ekrana aplikacije.
2. Pisati seminarski rad. Uvod, podaci, metod i rezultati na dve baze mogu odmah, jer su ti rezultati konačni.

<!--
Šablon za nove unose:

### Nedelja DD.MM.–DD.MM.GGGG: kratak naslov

- Šta sam uradio:
- Šta sam dobio (brojevi, fajlovi):
- Problem / šta nije radilo:
- Sledeći korak:
-->

---

## 7. Pojmovi

| Pojam | Šta znači u ovom projektu |
|---|---|
| **Veština** | jedna konkretna stvar koju neko zna ili ume: „SQL“, „Java“, „rad u timu“ |
| **Izvlačenje veština** | iz teksta dobijem listu veština, npr. iz „Iskustvo sa PostgreSQL-om“ dobijem `PostgreSQL` |
| **ESCO** | evropski katalog veština; svaka veština ima jedan zvaničan naziv, sinonime i URI |
| **URI** | jedinstvena adresa pojma, npr. jedne ESCO veštine; program ih ne pravi, nego uzima postojeće |
| **Rečnik (metoda)** | izvlačenje veština traženjem ESCO naziva i sinonima direktno u tekstu |
| **LLM** | veliki jezički model; ovde gotov model preko API-ja (ne treniram ga), koji izvlači veštine, bira ESCO pojam i radi predfilter |
| **Embedding** | tekst pretvoren u niz brojeva; tekstovi sličnog značenja dobijaju slične nizove |
| **Višejezički embedding** | embedding koji srpski i engleski tekst smešta u isti prostor, pa „baze podataka“ i „databases“ budu blizu |
| **Kosinusna sličnost** | broj od 0 do 1 koji kaže koliko su dva embeddinga slična |
| **Prag** | najmanja sličnost da bi se ESCO kandidat prihvatio (0,75) |
| **E0–E5** | varijante izbora ESCO pojma (odeljak 2.4); glavna je E1 |
| **V0–V3** | koliko teksta o predmetu sistem vidi: naziv i opis, + ishodi, + sadržaj, + materijali |
| **Put A / Put B** | poređenje preko istog ESCO URI-ja / po sličnosti naziva, bez ESCO-a |
| **Predfilter** | korak koji iz oglasa izbacuje opšte zahteve pre poređenja |
| **Opšti zahtev** | zahtev iz oglasa koji nije kompetencija studijskog programa: motivacija, timski duh, strani jezik, uslovi rada |
| **Oglas → smer** | koliki deo veština iz oglasa smer pokriva (npr. 3 od 5 = 60%) |
| **Smer → oglas** | koliki deo veština smera oglas traži |
| **Jaz** | veštine koje oglasi traže, a nijedan predmet ne pokriva |
| **Zastareo sadržaj (kandidat)** | veštine koje predmeti uče, a oglasi ne traže; treba ih pogledati, nisu automatski loše |
| **Zlatni skup** | ručno označeni tačni odgovori (kao rešenja testa) sa kojima poredim sistem |
| **Razvoj / test** | deo zlatnog skupa na kom smem da podešavam sistem / deo na kom samo merim |
| **Odziv / preciznost** | koliko tačnih veština je sistem našao / koliko je od nađenog tačno |
| **F1** | jedan broj koji spaja odziv i preciznost; visok je samo kad su oba visoka |
| **F1 uparivanja** | glavna mera: koliko tačno sistem kaže da predmet pokriva veštinu iz oglasa |
| **RDF graf** | podaci zapisani kao trojke subjekat – svojstvo – objekat (npr. Predmet – uci – Python) |
| **SPARQL** | jezik upita nad RDF grafom, kao SQL za grafove |

---

## 8. Struktura repozitorijuma

```
curriculum-job-alignment/
├── README.md, Istrazivacki_dnevnik.md, PIPELINE.md, SEMINARSKI_PLAN.md, Projekat11.docx   dokumentacija
├── config.yaml            podrazumevana podešavanja
├── config_soa.yaml        moj zlatni skup (SOA)
├── config_esi128.yaml     Ivanin zlatni skup (ESI128)
├── config_ra5.yaml        studija slučaja: svih 5 predmeta i 35 oglasa, varijanta E1
├── pokreni.py             pokretanje celog programa
├── aplikacija.py          aplikacija u pregledaču (Streamlit), prikaz za korisnika i za administratora
├── engine/                program, koraci 1–5 (učitavanje, izvlačenje, LLM, embedding, ESCO, predfilter, poređenje, dataset)
├── semanticki_veb/        RDF graf, ontologija i SPARQL upiti
├── istrazivanje/          merenje tačnosti, eksperimenti, zbirna tabela, podešavanje praga, analiza grešaka, kvalitativni pregled
├── zlatni_skup_SOA/       ručno označen skup za SOA (oznake; tekstovi materijala i oglasa NE)
├── zlatni_skup_ESI128/    Ivanin skup, preveden u isti format
├── rezultati_objavljeni/  tabele sa brojevima iz eksperimenata
├── primer_podaci/         mali izmišljeni primer za probu
├── data/                  NE ide na git: oglasi, predmeti, ESCO
├── rezultati/             NE ide na git: rezultati pokretanja (dataset)
└── .llm_kes/, .embedding_kes/   NE idu na git: sačuvani odgovori LLM-a i ESCO vektori
```

Koji fajl radi koji korak i kako se pokreće: `PIPELINE.md`.

---

## 9. Glavna literatura

- Turaev, S., John, M., Awad, M., Zaki, N., & Shuaib, K. (2026). *An NLP-driven framework for curriculum-labor market alignment.* arXiv:2606.01982 (preprint).
- Pelucchi, M. i sar. (2026). *Bridging skills demand and vocational qualifications* (konferencijska prezentacija, Lightcast).
- Patterson, A. (2026). *UpSkill-Scanner.* Issues in Information Systems, 27(2), 79–94.
- Senger, E. i sar. (2024). *Deep learning-based computational job market analysis.* NLP4HR 2024.
- Andonovikj, V., & Boškoski, P. (2024). *Extracting competencies from job adverts and academic syllabi.* ERK 2024.

Pun spisak: `Projekat11.docx`, odeljak 6.
