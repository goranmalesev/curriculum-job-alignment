# Istraživački dnevnik

**Projekat 11 — Procena relevantnosti kurikuluma analizom oglasa za posao**
(*Curriculum Relevance Assessment by Analyzing Job Ads*)

Autor: Goran Malešev (E2 162) · Mentor: Goran Savić · Stanje: 30.12.2026.

---

## Pregled (za brzo čitanje)

**Šta radim:** poredim šta se uči na predmetima smera Računarstvo i automatika (FTN) sa onim što traže pravi oglasi za posao, i merim koji podaci o predmetu (opis, ishodi, sadržaj, nastavni materijali) najviše pomažu da to poređenje bude tačno.

**Šta je urađeno:**

| Deo | Stanje | Gde |
|---|---|---|
| Pregled literature | urađeno (12 izvora, 5 detaljno) | `Projekat11.docx` |
| Program (pipeline) od tekstova do rezultata | radi na pravim podacima | `engine/`, `pokreni.py` |
| Pravi podaci: 15 predmeta RA (svi sa nastavnim materijalima), 35 oglasa, ESCO | prikupljeno | `data/` (nije javno) |
| Izvlačenje veština | rečnik (osnovna linija) i LLM (`gpt-oss-120b`, Groq) | `engine/ekstrakcija.py`, `engine/llm.py` |
| Prevođenje na ESCO | glavna varijanta E1: embedding predlaže 5 kandidata, LLM bira | `engine/esco.py` |
| Predfilter: u poređenje ulaze samo tvrde (stručne) kompetencije | urađeno (druga verzija, posle konsultacija 23.12.) | `engine/predfilter.py` |
| Ručno označen test skup za predmet SOA (20 oglasa) | urađeno, razmenjen sa koleginicom Ivanom | `zlatni_skup_SOA/` |
| Merenje tačnosti, eksperiment V0–V3, analiza grešaka | urađeno za SOA | `istrazivanje/`, `rezultati_objavljeni/` |
| Merenje na Ivaninom skupu (ESI128) | urađeno, jednom, sa unapred izabranom E1 | `rezultati/sumarizacija.md` |
| RDF graf sa ESCO hijerarhijom i 8 SPARQL upita | urađeno | `semanticki_veb/graf.py` |
| Aplikacija u pregledaču | radi, sa prikazom za korisnika i za administratora | `aplikacija.py` |
| Studija slučaja: E1 na celom kurikulumu (15 predmeta) i 35 oglasa | urađeno (30.12.) | `config_ra5.yaml`, `rezultati/ra15_E1_llm_isto/` |
| Ručna provera: izlaz sistema prema mišljenju čoveka (10 oglasa) | urađeno | `istrazivanje/rucna_provera.py`, `rucna_provera/` |
| Tekst rada (~10 strana) | plan napravljen, pisanje nije počelo | `SEMINARSKI_PLAN.md` |

**Glavni nalazi do sada:**

1. **Nastavni materijali su izvor koji najviše pomaže.** Za SOA, iz nastavnog lista (V0–V2) sistem ne vidi nijedno poklapanje sa oglasima, ni sa rečnikom ni sa LLM-om; tek sa materijalima (V3) predmet počinje da se poklapa.
2. **Usko grlo je prevođenje na ESCO, a ne izvlačenje.** LLM izvuče skoro sve veštine iz oglasa, ali 45% njih ne dobije ESCO pojam. Kada LLM bira ESCO pojam između 5 kandidata (varijanta E1), F1 uparivanja na test delu raste sa 0,12 na 0,40.
3. **Izbor E1 drži i na skupu koji sistem nije video.** Na Ivaninom skupu (drugi predmet, drugi izvor oglasa) E1 je takođe najbolja varijanta (F1 0,43).
4. **Procena pokrivenosti zavisi od metode.** Isti oglasi i isti predmet daju prosečnu pokrivenost od 9% do 44%, samo zbog načina prevođenja na ESCO. Zato uz svaki broj navodim metodu.
5. **ESCO pojmovi su ponekad preširoki.** Kada oglas i predmet padnu u isti široki pojam (npr. Git i go mod), sistem kaže „pokriveno“ iako se uče različite stvari. Zato uz F1 radim i kvalitativni pregled.
6. **Ceo kurikulum (15 predmeta, E1, samo tvrde kompetencije):** kurikulum pokriva **56%** od 922 stručna zahteva iz 35 oglasa. U grafu oglasi traže 250 različitih ESCO veština: kurikulum uči 188, a 62 fale; za 15 od tih 62 kurikulum uči srodnu veštinu ispod istog šireg ESCO pojma.
7. **Ručna provera (10 oglasa):** kada sistem kaže da nešto fali, slažem se u **73%** slučajeva, ali sistem nalazi samo **40%** onoga što po meni fali (F1 0,51). Glavni razlog je preširok ESCO pojam, koji „fali“ pretvara u „pokriveno“ (npr. AWS → *cloud technologies*, Next.js → *JavaScript Framework*).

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
| Studija slučaja na celom kurikulumu (smernica profesora) | 3.8, `config_ra5.yaml` | urađeno (15 predmeta) |
| Samo tvrde kompetencije u poređenju (konsultacije 23.12.) | 2.5, 3.6 | urađeno |
| Više semantike: ESCO hijerarhija, kategorije, srodna pokrivenost (konsultacije 23.12.) | 2.8, 3.8 | urađeno |
| Izlaz sistema da odgovara onome što bi rekao čovek (konsultacije 23.12.) | 2.9, 3.9 | urađeno (10 oglasa) |
| Tekst od oko 10 strana, sa snimcima ekrana | `SEMINARSKI_PLAN.md` | plan napravljen |

### 1.2 Šta preuzimam od drugih radova, a šta radim drugačije

| | Turaev i sar. (2026) | Moj projekat |
|---|---|---|
| Program | Računarstvo, UAE University, 85 predmeta | FTN, Računarstvo i automatika, 15 predmeta |
| Šta čitaju iz predmeta | samo ishode učenja | opis, ishode, sadržaj, materijale (poredim šta pomaže) |
| Oglasi | 30, isečeni na rečenice-zahteve (483) | 35 sa HelloWorld.rs, ceo tekst oglasa; u poređenje ulaze samo tvrde kompetencije (predfilter) |
| Izvlačenje veština | dva LLM-a | LLM (`gpt-oss-120b`) sa citatom; rečnik ESCO naziva kao osnovna linija |
| Standardizacija | ESCO, SBERT, prag 0,50 | ESCO: tačan naziv, inače višejezički embedding predloži 5 kandidata, a LLM bira (E1); poredim i put bez ESCO-a |
| Provera | uzorak od 50 zapisa, Cohenov κ = 0,79 | dva ručno označena skupa: moj (SOA, 20 oglasa) i Ivanin (ESI128, 20 oglasa); F1 uparivanja po ESCO URI-ju; uz to ručna provera izlaza na 10 oglasa |
| Rezultat | jaz po oblastima | jaz po ESCO kategorijama i srodna pokrivenost + lista poslova za studenta + RDF graf sa SPARQL upitima |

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
| Predfilter oglasa | `engine/predfilter.py` | LLM za svaku veštinu iz oglasa, zajedno sa njenim ESCO pojmom, kaže da li je tvrda kompetencija; ostale ne ulaze u poređenje, a pogrešan ESCO pojam se odbacuje |
| Poređenje oglasa sa smerom | `engine/poredjenje.py` | za svaku veštinu iz oglasa proverava da li isti ESCO pojam postoji u nekom predmetu, pa broji |
| Rezultati i dataset | `engine/dataset.py` | sve tabele snima u `rezultati/<naziv_pokretanja>/` |
| RDF graf i SPARQL | `semanticki_veb/graf.py` | rezultat pretvara u RDF graf, dodaje ESCO hijerarhiju i nad njim pokreće SPARQL upite |
| Merenje tačnosti | `istrazivanje/evaluacija_zlatni.py` | rezultat programa poredi sa ručno označenim tačnim odgovorima |
| Ručna provera | `istrazivanje/rucna_provera.py` | izlaz sistema za 10 oglasa poredi sa mojom ocenom šta kurikulumu fali |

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
        P["Predmeti RA (15)<br/>FTN stranice predmeta<br/>+ nastavni materijali (PDF → tekst)"]
        O["Oglasi (35)<br/>HelloWorld.rs, 04.12.2026"]
        E["ESCO v1.2.1<br/>13.960 veština + sinonimi"]
    end

    S1["1. Učitavanje<br/>tekst predmeta po nivou V0–V3"]
    S2["2. Izvlačenje veština<br/>LLM sa citatom (ili rečnik)"]
    S3["3. ESCO<br/>tačan naziv ili 5 kandidata embeddinga<br/>→ LLM bira (E1)"]
    S3b["3b. Predfilter<br/>samo tvrde kompetencije iz oglasa"]
    S4["4. Poređenje<br/>Put A: isti URI · Put B: sličnost ≥ 0,7"]
    S5["5. Rezultati<br/>rezultati/naziv_pokretanja/*.csv"]

    A["Aplikacija"]
    G["RDF graf + ESCO hijerarhija<br/>+ SPARQL"]
    M["Merenje tačnosti<br/>zlatni skupovi SOA i ESI128<br/>+ ručna provera"]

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
| Algebra (E213A) | 1, zimski | ~90.000 |
| System Modelling and Simulation (E232) | 2, zimski | ~524.000 |
| Object Oriented Programming (E223A) | 2, zimski | ~67.000 |
| Operating Systems (E225) | 2, letnji | ~447.000 |
| Databases 1 (RI43A) | 3, zimski (izborni) | ~455.000 |
| Methods of Optimization (E237) | 3, zimski | ~323.000 |
| The Fundamentals of Information Systems and Software Engineering (E235) | 3, zimski (izborni) | ~192.000 |
| Basics of Parallel Programming and Software Tools (E23A2N) | 3, letnji | ~146.000 (delimično) |
| Software Specification and Modeling (E242) | 3, letnji | ~48.000 |
| Computational Intelligence Fundamentals (E236A) | 3, letnji (izborni) | ~64.000 |
| Web Programming (E239A) | 3 (izborni) | ~227.000 |
| Databases 2 (RI43B) | 4, zimski | ~203.000 |
| Service Oriented Architectures (E2E40N) | 4, letnji | ~313.000 |
| E-Business Systems Security (E2E41) | 4, letnji (izborni) | ~61.000 |
| Mobile Apps (E2E41N) | 4, letnji (izborni) | ~92.000 |

Do 23.12. studija slučaja je imala 5 predmeta (prvih pet u nedelji 08.–15.12.). Posle konsultacija 23.12. dodato je još 10 predmeta smera za koje postoje zvanični nastavni materijali (predavanja i vežbe). Osnove programiranja nisu ušle, jer za taj predmet nema dostupnih materijala. Spisak od 5 predmeta je sačuvan u `data/predmeti_ra_5predmeta.json`.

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

Oglasi pored stručnih veština traže i opšte stvari: motivaciju, timski duh, strani jezik, rad na daljinu. To nije kompetencija studijskog programa, pa takve zahteve izbacujem pre poređenja (smernica profesora, 15.12.). Na konsultacijama 23.12. granica je pooštrena: u poređenje ulaze **samo tvrde kompetencije**, tj. ono što se može naučiti na predmetu. Primer koji ne sme da se računa: „Blameless retrospectives“, kojoj je dodeljen ESCO pojam *accept own accountability*.

Posle ESCO koraka LLM (Gemini) dobija spisak različitih veština iz oglasa (50 po upitu), **svaku zajedno sa ESCO pojmom koji joj je dodeljen**, i za svaku daje jedan od tri odgovora:

| Odgovor | Značenje | Šta program radi |
|---|---|---|
| **T** | tvrda kompetencija, ESCO pojam odgovara | veština ulazi u poređenje |
| **P** | tvrda kompetencija, ali je ESCO pojam pogrešan (npr. React → *react to physical changes*, Playwright → *analyse theatre texts*) | veština ulazi u poređenje bez ESCO pojma, pa se poredi po nazivu |
| **O** | meka veština, osobina, strani jezik, godine iskustva, uslovi rada | ne ulazi u poređenje ni u graf |

- Odgovor P sam dodao jer je proba sa samo dva odgovora izbacivala prave tehnologije kojima je embedding dodelio pogrešan ESCO pojam.
- Kada LLM ne odgovori za neku veštinu, ona ostaje (računa se kao tvrda).
- Prva verzija (stručno/opšte, bez ESCO pojma u upitu) ostaje u programu kao `predfilter_definicija: opste`; njeni rezultati su sačuvani u `rezultati/predfilter_v1_opsti/`. Podrazumevana je `tvrde`.
- Ako LLM nije uključen, rezervna pravila koriste ESCO oznaku *transversal* (prenosive veštine). Ta pravila prave greške, pa je glavni predfilter LLM.
- **Izvlačenje se meri pre filtera, a uparivanje posle.** Izbačeni zahtevi se čuvaju u `vestine_oglasa_sve.csv`, sa oznakom `opsta`, a odbačen ESCO pojam sa oznakom `esco_odbacen`.
- Granične slučajeve nisam naknadno ispravljao, da sistem ne bude podešen prema rezultatu. Definicija je promenjena po smernici sa konsultacija, a ne prema rezultatu merenja.
- Uključuje se u podešavanjima: `predfilter_oglasa: true`, `predfilter_definicija: tvrde`.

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

Korisnički prikaz i podrazumevani izbor administratora pokazuju glavni rezultat na celom kurikulumu (`ra15_E1_llm_isto`). Meni pokretanja sadrži samo ono što je potrebno za prikaz (glavni rezultat, merenja na SOA i ESI128, poređenje sa Putem B); ostala pokretanja su iza prekidača „Prikaži sva pokretanja“.

- Na kartici **5 · Za fakultet** je pregled „Kurikulum i tržište rada“: koliko traženih veština iz svake ESCO kategorije kurikulum uči, a koliko fali (grafikon), i lista srodne pokrivenosti.
- Graf za jedan oglas prikazuje i veštine koje predmeti uče, a taj oglas ih ne traži (svetloplavo).
- Kartica Predfilter prikazuje i veštine kojima je odbačen pogrešan ESCO pojam.

### 2.8 RDF graf i SPARQL (`semanticki_veb/graf.py`)

Rezultat pokretanja se pretvara u RDF graf (biblioteka rdflib) i izvozi kao Turtle (`.ttl`), pa može da se otvori i u GraphDB-u, Protégé-u ili Apache Jena Fuseki-ju.

```
Predmet —ka:uci→ esco:Skill ←ka:trazi— Oglas —ka:firma→ Firma
Predmet —ka:pripadaSmeru→ Smer
esco:Skill —skos:broader→ esco:Skill ili esco:SkillGroup (ESCO hijerarhija)
```

- Sopstvena ontologija je mala (prostor imena `ka:`): klase Smer, Predmet, Oglas, Firma; svojstva `uci`, `trazi`, `firma`, `pripadaSmeru`, `nivoHijerarhije`.
- Veštine se ne izmišljaju: to su ESCO pojmovi sa svojim URI-jem (`http://data.europa.eu/esco/skill/...`) i nazivom `skos:prefLabel`. Zato se predmet i oglas „sreću“ u istom čvoru kada uče, odnosno traže isti pojam.
- Predfilter deluje i na graf: u njemu su samo stručne kompetencije.
- **ESCO hijerarhija (više semantike, konsultacije 23.12.).** Za svaku veštinu koja se uči ili traži graf dobija i njene šire pojmove iz ESCO-a (`skos:broader`, iz `broaderRelationsSkillPillar_en.csv`), sve do grupa veština nivoa 0–3 (`skillsHierarchy_en.csv`). Tako se predmet i oglas mogu porediti i po oblastima, a ne samo po istom pojmu.
- Osam SPARQL upita (u aplikaciji, administrator → Graf; rezultat i u `rezultati/<naziv_pokretanja>/sparql_upiti.md`):
  1. jaz: veštine koje traže bar 3 oglasa, a nijedan predmet ih ne uči;
  2. veštine koje se i uče i traže;
  3. pokrivenost oglasa izračunata u SPARQL-u;
  4. predmet koji pokriva najviše traženih veština;
  5. kurikulum po ESCO kategorijama (nivo 3): koliko traženih veština iz kategorije kurikulum uči, a koliko fali;
  6. nepokrivene veštine grupisane po zajedničkom širem ESCO pojmu;
  7. **srodna pokrivenost**: oglas traži veštinu koju kurikulum ne uči, ali kurikulum uči drugu ispod istog šireg pojma (putanja `skos:broader+`);
  8. sažetak: traženo, pokriveno, nepokriveno i srodno pokriveno.
- Pokreće se i iz terminala: `python -m semanticki_veb.graf --rezultati rezultati/ra15_E1_llm_isto`.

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

**Ručna provera na celom kurikulumu (konsultacije 23.12., `istrazivanje/rucna_provera.py`).** Zlatni skupovi mere jedan predmet. Da bih video da li izlaz na celom kurikulumu odgovara onome što bi rekao čovek, uradio sam i ručnu proveru:
1. Nasumično sam izabrao 10 oglasa (seme 2312).
2. Za svaki oglas napravljen je spisak stručnih zahteva koji se po mom mišljenju ne uče na kurikulumu. Pošto nisam pohađao predmete ovog smera, koristio sam podsetnik o sadržaju predmeta napravljen iz zvaničnih opisa i naslova predavanja i vežbi (`rucna_provera/kurikulum_ukratko.md`), a ne iz izlaza sistema. Spisak je predložio GPT (136 stavki); pregledao sam ga i izbacio stavke koje nisu stručne kompetencije ili se ipak uče, pa je ostalo 88. Referenca je napravljena pre nego što sam video rezultat na celom kurikulumu.
3. Za svaku stavku sistema označio sam da li se slažem da fali, a za svaku svoju da li ju je sistem našao. Program predlaže parove po sličnosti naziva, a ja potvrđujem ili ispravljam (`rucna_provera/potvrdi.md`).
4. Iz toga se računaju preciznost i odziv prema čoveku i F1 (`rucna_provera/ocena.md`, rezultat u 3.9).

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
| ceo kurikulum: 922 stručna zahteva, 56% pokriveno | `rezultati/ra15_E1_llm_isto/vestine_oglasa.csv` | broj redova i udeo redova sa `pokriveno` = true |
| graf: 250 / 188 / 62 / 15 (traženo, uči se, fali, srodno) i kategorije | `rezultati/ra15_E1_llm_isto/sparql_upiti.md` | SPARQL upiti 5, 7 i 8 |
| ručna provera: 73% / 40% / F1 0,51 | `rucna_provera/ocena.md` | `python -m istrazivanje.rucna_provera oceni` |

### 2.11 Šta je pripremljeno, a još se ne koristi ili nije izmereno

| Deo | Stanje |
|---|---|
| Opis firme uz oglas (`oglas_sa_opisom_firme`) | radi u programu, nije izmereno |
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

Najtraženije veštine koje nijedan predmet ne uči: communication (15 oglasa), TypeScript (9), troubleshoot (7), JavaScript (6). Deo rasta 46% → 51% je šum: rečnik u srpskim materijalima nalazi reči koje se samo pominju (PHP, German, Russian), a ključne teme (paralelno programiranje, kompajleri) ne prepoznaje. Isto pokretanje sa glavnom varijantom E1, predfilterom i svih 15 predmeta je u odeljku 3.8.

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
| Prva verzija (stručno/opšte): izbačeno | 105 od 680 (15%) | 139 od 509 (27%) |
| **Druga verzija (tvrde): izbačeno (O)** | **104 od 680 (15%)** | **135 od 509 (27%)** |
| Druga verzija: tvrda kompetencija, pogrešan ESCO pojam (P) | 65 | 13 |
| E1 na razvoju: tačno / lažno / propušteno, F1 | prva 13 / 15 / 9, 0,52 → druga 12 / 12 / 10, 0,52 | – |
| E1 na testu: lažno pokriveno | bez predfiltera 30 → sa predfilterom 24 (tačno pokriveno ostaje 20) | 6 |
| E1 na testu: F1 uparivanja | bez predfiltera 0,38 → 0,40 (obe verzije) | 0,43 (obe verzije) |

Izbačeni su npr. engleski jezik, komunikacija, timski rad, proaktivnost, radoznalost, samostalan rad, rad na daljinu i dežurstva. Granični slučajevi su sertifikati CKA/CKS, pair programming, učešće u design review-u i *solve technical problems*.

Predfilter malo popravlja preciznost, a ne gubi tačna pokrivanja. Druga verzija praktično ne menja F1, jer zlatni skupovi i ranije sadrže uglavnom stručne veštine. Glavna razlika je u prikazu: opšti zahtevi i pogrešni ESCO pojmovi više ne ulaze u jaz ni u graf. Na celom kurikulumu (3.8) predfilter je izbacio 172 od 1.094 zahteva iz oglasa, a kod 79 je odbacio pogrešan ESCO pojam.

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

**Zaključak.** ESCO pojmovi su ponekad preširoki. To je glavno ograničenje poređenja preko ESCO-a i razlog zašto je kvalitativni pregled potreban pored F1. Na celom kurikulumu (3.8, 3.9) vidi se isti obrazac: preširok ESCO pojam je i glavni razlog neslaganja sistema sa ručnom proverom.

### 3.8 Studija slučaja: ceo kurikulum (15 predmeta, 35 oglasa, E1, samo tvrde kompetencije)

**Kako je dobijeno:** `python pokreni.py --config config_ra5.yaml` (595 delova teksta za LLM; zbog besplatne kvote trajalo je od 23. do 30.12.), pa `python -m semanticki_veb.graf --rezultati rezultati/ra15_E1_llm_isto`. Ovo nije mera tačnosti: tačnost je merena u 3.4, 3.5 i 3.9.

| Mera | Vrednost |
|---|---|
| Izvučene veštine iz predmeta / iz oglasa | 7.740 / 1.094 |
| Izbačeno predfilterom (O) / odbačen pogrešan ESCO pojam (P) | 172 / 79 |
| Stručni zahtevi iz oglasa | 922 |
| Udeo stručnih zahteva koje kurikulum pokriva | 56% |
| Prosečna pokrivenost oglasa (oglas → smer) | 55% |
| Graf | 7.521 trojka, 920 ESCO veština, 336 ESCO grupa veština |
| Različite ESCO veštine koje oglasi traže / kurikulum uči / fale | 250 / 188 / 62 |
| Od 62 koje fale: kurikulum uči srodnu (isti širi ESCO pojam) | 15 |

**Po ESCO kategorijama (SPARQL upit 5, najveći jaz prvo):**

| Kategorija (ESCO, nivo 3) | Traženo | Kurikulum uči | Fali |
|---|---|---|---|
| protecting ICT devices | 11 | 6 | 5 |
| software and applications development and analysis | 42 | 38 | 4 |
| designing ICT systems or applications | 16 | 12 | 4 |
| using digital tools for collaboration and productivity | 10 | 6 | 4 |
| database and network design and administration | 37 | 34 | 3 |

**Koji predmet pokriva najviše traženih veština (upit 4):** Servisno orijentisane arhitekture (102), Baze podataka 1 (76), OISISI (68), Operativni sistemi (62), Veb programiranje (49); najmanje Algebra (9).

**Srodna pokrivenost (upit 7), primeri:** oglas traži *perform ICT security testing*, a kurikulum uči *execute software tests*; oglas traži Nessus, a kurikulum uči druge alate za penetraciono testiranje (OWASP ZAP, Wireshark).

**Kvalitativno:**
- Jaz po SPARQL-u (upit 1, bar 3 oglasa) je kratak: network engineering (5 oglasa), automation technology (4), business intelligence i audit techniques (po 3). Tehnologije koje oglasi stvarno traže, a kurikulum ne uči, tu se ne vide iz dva razloga: React (4 oglasa) i Kubernetes (5) nemaju ESCO pojam, pa se porede po nazivu (sistem ih tačno vodi kao jaz), ali ne ulaze u graf, jer su u grafu samo ESCO pojmovi; Next.js i AWS preširok ESCO pojam proglasi pokrivenim (3.9).
- Git, koji na jednom predmetu (SOA) nije bio vidljiv (3.7), na celom kurikulumu je tačno pokriven predmetima koji ga zaista uče (SIMS, OISISI); isto važi za Python (Metode optimizacije, ORI) i Docker (SOA).
- ESCO pojmovi za veštine iz materijala predmeta su ponekad pogrešni (*calculate aircraft weight*, *assist children with homework*), pa se u kategorijama pojavljuje i *installing wooden and metal components*. To su greške izbora ESCO pojma, a ne stvarni sadržaj kurikuluma; nisu ručno ispravljane.

### 3.9 Ručna provera: da li sistem kaže isto što i čovek (10 oglasa)

**Kako je dobijeno:** postupak u 2.9; rezultat u `rucna_provera/ocena.md`.

| | |
|---|---|
| Kada sistem kaže da nešto fali, slažem se (preciznost prema čoveku) | 56 od 77 = **73%** |
| Od onoga što po meni fali, sistem nalazi (odziv prema čoveku) | 35 od 88 = **40%** |
| F1 | **0,51** |

Sistem je pouzdan kad kaže da nešto fali, ali propušta više od polovine onoga što bi rekao čovek. Najbolje se slaže kod oglasa za DevOps i baze podataka (O027: 13 od 15 stavki sistema, O032: 12 od 14), a najslabije kod bezbednosti (O018: 2 od 6) i full-stack razvoja (O007: 1 od 3).

**Zašto sistem propušta (53 stavke):**

| Razlog | Broj | Primeri |
|---|---|---|
| izvučeno, ali proglašeno pokrivenim | 35 | preširok ESCO pojam: AWS, Azure, GCP → *cloud technologies* (SOA ima predavanje o osnovama clouda); Next.js → *JavaScript Framework* (WEB uči Vue.js); Kubernetes → *manage ICT virtualisation environments*; k6 → *execute software tests*; MCP serveri → *proxy servers*. Deo su tehnologije koje se u materijalima zaista pominju (Redux u WEB-u, OpenTelemetry i agilne prakse u SOA) |
| nije izvučeno kao posebna veština | 17 | opisni zahtevi (automatizovano i regresiono testiranje, napredno upravljanje PostgreSQL bazama) i retki alati (S3, Apache Iceberg, DuckLake) |
| izbačeno predfilterom | 1 | Flutter, koji oglas navodi kao „spremnost da se nauči“ |

**Tumačenje.**
- Glavna slabost sistema na celom kurikulumu nije izvlačenje nego preširok ESCO pojam, koji „fali“ pretvara u „pokriveno“. To se ne vidi iz F1 na zlatnim skupovima jednog predmeta.
- Deo neslaganja je do reference: podsetnik je pravljen iz naslova predavanja, pa ne zna da se Redux ili OpenTelemetry pominju u materijalima. Otvoreno je pitanje koliko pominjanje u materijalu znači da se nešto uči.

---

### 3.10 Od oglasa ka kurikulumu: kvalitativna ocena jaza (34 oglasa)

**Zašto:** na konsultacijama 30.12. profesor je predložio da se gleda samo od oglasa ka kurikulumu i da se za svaku veštinu koja fali proceni da li je kurikulum treba da pokrije. Ono što kurikulum uči, a oglasi ne traže, nije mana fakulteta.

**Kako je dobijeno:** `python -m istrazivanje.analiza_oglasa tabele` pravi tabelu oglasa i obrazac sa 328 različitih veština za koje sistem kaže da fale. Svaku sam ručno označio jednom od četiri kategorije, uz čitanje oglasa gde nije bilo jasno. Zatim `python -m istrazivanje.analiza_oglasa oceni` računa rezultat (`analiza_jaza/ocena.md`, `rezultati/ra15_E1_llm_isto/analiza_jaza.csv`). Oglas O026 posle predfiltera nema stručnih zahteva, pa je oglasa 34.

| kategorija | različitih veština | pojavljivanja u oglasima |
|---|---|---|
| J: pravi jaz (u fokusu smera, ne uči se) | 112 | 141 |
| F: van fokusa smera | 141 | 157 |
| N: nije tvrda kompetencija / preopšte | 51 | 60 |
| G: greška sistema (ipak se uči) | 24 | 37 |

**Pokrivenost u fokusu smera** za jedan oglas je (pokriveno + G) / (traži − F − N). Ona meri koliko oglasa kurikulum pokriva od onoga što bi i trebalo da pokrije.

- Prosek po oglasu je **81%** (medijana 83%). Bez ove ocene, samo po sistemu, prosek je 57%.
- 6 oglasa ima 100%: kod njih fali samo ono što je van fokusa smera (npr. Network Engineer, Game Mathematician, Database Admin). Kurikulum im u suštini odgovara.
- 20 od 34 oglasa ima bar 80%.
- Ispod 60% su samo četiri oglasa, i svi su DevOps i infrastruktura: O004 DevOps Engineer, O027 DevOps Engineer (iGaming), O030 Container Engineer i O031 Senior DevSecOps Engineer.

**Pravi jaz** je skoncentrisan u jednoj oblasti: cloud i infrastruktura kao kod (Terraform 8 oglasa, AWS 5, Kubernetes 5, Pulumi 3, GCP 3, GitHub Actions 2) i observability (Prometheus, Grafana, ELK, SLO, tracing). Iz drugih oblasti tu su React (4 oglasa), Spring/Spring Boot i Hibernate, alati za testiranje (Playwright, Jest, Pytest, Postman) i redovi poruka (Kafka, RabbitMQ, Redis).

**Van fokusa smera** su mrežno inženjerstvo (BGP, MPLS, CCNP), domensko znanje (iGaming, AML/KYC, finansije, blockchain), specifične data platforme (Snowflake, Databricks, dbt), CAD formati, kao i Rust.

**Greška sistema (G)** je 24 veštine. Sistem je proglasio da fale, a kurikulum ih uči: CI/CD, strukture podataka, konkurentnost, transakcije, optimizacija upita, Git. Za većinu je pretraga materijala potvrdila da se pominju (npr. CI/CD u SOA i Osnovama IS i SI, transakcije u Bazama podataka 1 i 2, Git u četiri predmeta). Za *Graph theory*, *Pair programming* i *SDLC knowledge* pretraga materijala nije našla pojam, pa su te tri ocene nesigurne.

**Ograničenja:** ocenjivač je jedan (ja). Granica između J i F je delom stvar procene: za Rust ili Kotlin bi se moglo tvrditi i jedno i drugo. Pokrivenost u fokusu smera zavisi od te procene i nije mera tačnosti sistema.

## 4. Ograničenja i otvorena pitanja

- **Zlatni skup:** nacrt mog skupa napravio je LLM (Claude), a predmet SOA nisam slušao. Zato sistem koristi druge modele (`gpt-oss-120b`, Gemini), ali prednost LLM sistema na ovom skupu nije isključena. Ivanin skup, koji je označila Ivana, potvrđuje izbor E1 (F1 0,43).
- **Jedan anotator:** svaki zlatni skup je označila jedna osoba, pa saglasnost anotatora nije merena.
- **Mali uzorak:** deo razvoj ima 6 oglasa, test 14 oglasa i 55 redova uparivanja (SOA), odnosno 31 (ESI128). Razlike od nekoliko redova nisu pouzdane.
- **Postupak:** analizu grešaka i promenu kriterijuma (izvlačenje → uparivanje) uradio sam posle uvida u test rezultate (dnevnik, nedelja 08.–15.12.). Predfilter je uveden po smernici profesora i nije podešavan prema rezultatima.
- **Predfilter:** odlučuje LLM; granični slučajevi nisu ručno ispravljani.
- **Prevođenje na ESCO:** tehnologije kojih nema u ESCO-u (Docker, Spring Boot, Go) dobijaju samo širi pojam ili nijedan; višeznačne reči daju besmislene parove (*Playwright* → *work with playwrights*); preširoki pojmovi daju lažna pokrivanja (Git i go mod, 3.7).
- **Mera:** F1 po ESCO URI-ju ne vidi veštine bez ESCO pojma; mera po tekstu ide naruku Putu B.
- **Srpski tekst:** ESCO nema srpski. Rečnik na srpskim materijalima pravi šum; LLM i višejezički model to delimično rešavaju.
- **Besplatni API-ji:** dnevne kvote (Groq, Gemini). Zbog njih je za izbor ESCO pojma korišćen manji model (`gemini-3.5-flash-lite`), koji pravi više grešaka, a pokretanje na 15 predmeta je trajalo od 23. do 30.12.
- **Ceo kurikulum:** Osnove programiranja nisu ušle (nema dostupnih materijala). Sistem ne razlikuje da li se tehnologija na predmetu samo pominje ili se zaista uči: jedno pominjanje u materijalu je dovoljno za „pokriveno“.
- **Ručna provera:** 10 oglasa i jedan ocenjivač, koji nije pohađao predmete i koristio je podsetnik iz zvaničnih opisa. Referentni spisak je predložio GPT, a ja sam ga pregledao i ispravio. Zato je to ilustracija, a ne precizno merenje.
- **Pokrivenost zavisi od metode:** na istim podacima od 9% do 44%. Zaključci o relevantnosti kurikuluma moraju da navedu metodu.
- **Oglasi:** 35 umesto ciljanih ~200; uslove korišćenja HelloWorld.rs treba zapisati; LinkedIn zabranjuje automatsko prikupljanje.
- **Materijali** su dobijeni od kolega; ne objavljuju se i ne šalju se servisima koji ih mogu koristiti za treniranje.

**Rešeno:** ESCO nema srpsku verziju (28 jezika, hrvatski postoji) · Docker i Spring Boot ne postoje u ESCO v1.2.1 · predmeti: 15 predmeta RA, svi sa materijalima (bez Osnova programiranja) · oglasi: HelloWorld.rs (35, 04.12.2026) · Ivanin skup: ESI128 i 20 oglasa sa Infostuda, izmeren jednom · glavna varijanta: E1 · glavna mera: F1 uparivanja.

**Van opsega (dalji rad):** proširivanje ESCO-a pojmovima koje nađe LLM, a kojih u ESCO-u nema.

---

## 5. Sledeći koraci

| # | Šta radim | Status |
|---|---|---|
| 1 | E1 na celom kurikulumu (15 predmeta) i jedan zaključak za ceo kurikulum | **urađeno** (3.8) |
| 2 | Ručna provera i kvalitativni pregled za ceo kurikulum | **urađeno** (3.9) |
| 2a | Tabela 35 oglasa (oglas → kurikulum) i tabela po predmetu (konsultacije 30.12) | **urađeno** (`analiza_jaza/`) |
| 2b | Kvalitativna ocena svake veštine koja fali: pravi jaz / van fokusa / nije tvrda / greška sistema | **urađeno** (3.10) |
| 3 | Snimci ekrana aplikacije (3–4) | sledeće |
| 4 | Tekst rada (~10 strana): uvod, podaci, metod, izbor E1, rezultati na dve baze, studija slučaja, ručna provera, zaključak | plan postoji (`SEMINARSKI_PLAN.md`) |
| 5 | Izmeriti da li opis firme u oglasu pomaže (`oglas_sa_opisom_firme`) | nije urađeno; ako ostane vremena |
| 6 | Intervali poverenja (bootstrap po oglasima) za 3.4 i 3.5 | nije urađeno; ako ostane vremena |
| 7 | Proširivanje ESCO-a (npr. Spring Boot → Java) i jači model za izbor ESCO pojma | van opsega, dalji rad |
| 8 | Merenje na Ivaninom skupu (ESI128) | **urađeno** (3.5) |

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

### Nedelja 23.–30.12.2026: smernice sa konsultacija 23.12, tvrde kompetencije, ceo kurikulum, ESCO hijerarhija i ručna provera

**Smernice sa konsultacija (23.12.2026).**
1. Treba uraditi kvalitativnu proveru: ono što sistem kaže da kurikulumu fali treba da se poklopi sa onim što bi rekao kolega koji poznaje i kurikulum i oglase.
2. Predfilter treba da zadrži samo tvrde (stručne) kompetencije. Primer koji ne sme da se računa: „Blameless retrospectives“ → ESCO *accept own accountability*.
3. Jedinica poređenja je ceo kurikulum (smer), a ne pojedinačni predmeti.
4. Više semantike, manje tehničkih detalja.

**Šta sam uradio.**
- **Predfilter, druga verzija: tvrde kompetencije (smernica 2, `engine/predfilter.py`).** LLM za svaku veštinu iz oglasa sada vidi i ESCO pojam koji joj je dodeljen i daje jedan od tri odgovora:
  - **T**: tvrda kompetencija, a ESCO pojam odgovara;
  - **P**: tvrda kompetencija, ali je ESCO pojam pogrešan (npr. React → *react to physical changes*, Playwright → *analyse theatre texts*). Veština ostaje u poređenju, ali bez ESCO pojma, pa se poredi po nazivu;
  - **O**: meka veština, osobina, strani jezik, godine iskustva ili uslovi rada. Ne ulazi u poređenje.

  Treći odgovor (P) sam dodao jer je prva proba sa samo dva odgovora izbacivala prave tehnologije kojima je embedding dodelio pogrešan ESCO pojam. Prva verzija je sačuvana kao `predfilter_definicija: opste`, a njeni rezultati u `rezultati/predfilter_v1_opsti/`. Promena je urađena po smernici sa konsultacija, a ne prema rezultatu merenja. Izvlačenje se i dalje meri pre filtera.
- **Ceo kurikulum (smernica 3).** Glavno pokretanje (`config_ra5.yaml`) obuhvata svih 15 predmeta smera RA za koje postoje zvanični nastavni materijali (predavanja i vežbe) i 35 oglasa: ukupno 595 delova teksta za LLM. Osnove programiranja nisu ušle jer za taj predmet nema dostupnih materijala. Pošto besplatna Groq kvota propušta oko 55–60 delova dnevno, pokretanje je trajalo više dana. Model je isti kao u merenju (`gpt-oss-120b` za izvlačenje, Gemini za izbor ESCO pojma i predfilter).
- **Rezervni plan (`istrazivanje/presek.py`).** Program prvo obrađuje sve predmete, pa tek onda oglase. Zato sam napravio i pokretanje sa predmetima čije je izvlačenje već završeno (prvo 10, zatim 14 od 15), sa istim podešavanjima. Tako je rezultat za prikaz postojao i pre kraja glavnog pokretanja.
- **Ispravka čitanja odgovora (`engine/llm.py`).** Kod jednog dela materijala za Mobilne aplikacije model je, citirajući Android kod, vraćao JSON sa pravim prelaskom u novi red i neispravnim `\` unutar niske, pa je odgovor odbijan. Čitač sada podnosi te dve greške. Odgovori koji su i ranije bili ispravni čitaju se potpuno isto, pa se raniji rezultati ne menjaju.
- **Više semantike: ESCO hijerarhija u grafu (smernica 4, `semanticki_veb/graf.py`).** U RDF graf sam dodao ESCO hijerarhiju: veze `skos:broader` između veština i grupe veština (nivoi 0–3). Novi SPARQL upiti (5–8) koriste putanje kroz hijerarhiju (`skos:broader+`):
  - šta tržište traži i koliko kurikulum pokriva, po kategorijama veština;
  - nepokrivene veštine grupisane po širem ESCO pojmu;
  - **srodna pokrivenost**: veština nije pokrivena, ali kurikulum uči srodnu veštinu ispod istog šireg pojma;
  - zbirni pregled (traženo / pokriveno / fali / srodno pokriveno).
- **Aplikacija.** Na kartici „Za fakultet“ je pregled „Kurikulum i tržište rada“ po kategorijama veština, sa grafikonom i listom srodne pokrivenosti. Meni pokretanja sadrži samo ono što je potrebno za prikaz (glavni rezultat, merenja na SOA i ESI128, poređenje sa Putem B). Graf za jedan oglas sada prikazuje i veštine koje predmeti uče, a taj oglas ih ne traži.
- **Ručna provera (smernica 1, `istrazivanje/rucna_provera.py`).** Izabrao sam nasumično 10 oglasa (seme 2312). Pošto nisam pohađao predmete ovog smera, napravio sam podsetnik o sadržaju predmeta iz zvaničnih opisa i naslova predavanja i vežbi, a ne iz izlaza sistema (`rucna_provera/kurikulum_ukratko.md`). Za svaki oglas je GPT predložio spisak stručnih zahteva koji se ne uče na kurikulumu (136 stavki). Taj predlog sam pregledao uz podsetnik i izbacio stavke koje nisu stručne kompetencije ili se ipak uče. Ostalo je 88 stavki, i one su referenca za poređenje. Referenca je napravljena pre nego što sam video rezultat glavnog pokretanja.

**Rezultat 1: predfilter, druga verzija (ponovljeno merenje na obe baze).**

| | SOA | ESI128 |
|---|---|---|
| Izbačeno kao opšte (O) | 104 od 680 | 135 od 509 |
| Tvrda kompetencija, pogrešan ESCO pojam (P) | 65 | 13 |
| F1 uparivanja, E1, razvoj | 0,52 (ranije 0,52) | – |
| F1 uparivanja, E1, test | 0,40 (bez promene) | 0,43 (bez promene) |

F1 se praktično ne menja: predfilter odlučuje šta ulazi u poređenje, a zlatni skupovi su i ranije sadržali uglavnom stručne veštine. Glavna korist je u prikazu, jer opšti zahtevi i pogrešni ESCO pojmovi više ne ulaze u jaz ni u graf.

**Rezultat 2: ceo kurikulum (15 predmeta, 35 oglasa).**
- Iz oglasa je izvučeno 1.094 zahteva; predfilter je izbacio 172 kao opšta, a kod 79 je odbacio pogrešan ESCO pojam. Ostala su 922 stručna zahteva, i kurikulum pokriva 56% njih.
- U RDF grafu (7.521 trojka, 920 ESCO veština i 336 ESCO grupa) oglasi traže 250 različitih ESCO veština. Kurikulum uči 188, a 62 fale. Za 15 od tih 62 kurikulum uči srodnu veštinu ispod istog šireg ESCO pojma (npr. traži se *perform ICT security testing*, a uči se *execute software tests*).
- Najveći jaz po ESCO kategorijama: zaštita IKT uređaja (5 od 11 traženih se ne uči), razvoj i analiza softvera (4 od 42), projektovanje IKT sistema (4 od 16), alati za saradnju (4 od 10).
- Predmeti koji pokrivaju najviše traženih veština: Servisno orijentisane arhitekture (102), Baze podataka 1 (76), OISISI (68), Operativni sistemi (62), Veb programiranje (49).

**Rezultat 3: poređenje sa ručnom proverom (10 oglasa, `rucna_provera/ocena.md`).** Za svaku stavku sistema sam označio da li se slažem da stvarno fali, a za svaku svoju stavku da li ju je sistem našao.

| | |
|---|---|
| Kada sistem kaže da nešto fali, slažem se (preciznost) | 56 od 77 = 73% |
| Od onoga što po meni fali, sistem nalazi (odziv) | 35 od 88 = 40% |
| F1 | 0,51 |

Sistem je, dakle, pouzdan kad kaže da nešto fali, ali propušta više od polovine onoga što bi rekao čovek. Od 53 propuštene stavke:
- **35: sistem je zahtev izvukao, ali ga je proglasio pokrivenim.** Glavni uzrok je preširok ESCO pojam: AWS, Azure i GCP → *cloud technologies* (a SOA ima predavanje o osnovama clouda); Next.js → *JavaScript Framework* (WEB uči Vue.js); Kubernetes → *manage ICT virtualisation environments*; k6 → *execute software tests*; MCP serveri → *proxy servers*. Deo su i tehnologije koje se u materijalima zaista pominju, ali se ne uče detaljno (Redux u WEB-u, OpenTelemetry i agilne prakse u SOA). Tu je referenca nepotpuna, jer je podsetnik pravljen iz naslova predavanja, a pitanje je koliko pominjanje znači da se nešto uči.
- **17: sistem zahtev nije izvukao kao posebnu veštinu**, uglavnom opisne zahteve (automatizovano i regresiono testiranje, napredno upravljanje PostgreSQL bazama) i retke alate (S3, Apache Iceberg, DuckLake).
- **1: izbačen predfilterom** (Flutter, jer ga oglas navodi kao „spremnost da se nauči“).

**Šta sam naučio.**
- Ručna provera pokazuje gde je glavna slabost sistema: ne u izvlačenju, nego u tome što preširok ESCO pojam pretvara „fali“ u „pokriveno“. To se ne vidi iz F1 na zlatnim skupovima.
- Granica između opšteg i stručnog nije dovoljna. Predfilter mora da vidi i ESCO pojam, jer je deo „opštih“ veština zapravo prava tehnologija sa pogrešno dodeljenim pojmom.
- ESCO hijerarhija daje drugi pogled na jaz. Umesto spiska pojedinačnih alata vidi se koje oblasti tržište traži, a kurikulum ih ne pokriva, i gde kurikulum uči nešto srodno.
- Besplatni API-ji su dovoljni za ovakvo istraživanje, ali traže planiranje (redosled obrade, keš, rezervno pokretanje).

**Ograničenja.**
- Osnove programiranja nisu ušle u kurikulum (nema dostupnih materijala).
- Referenca za ručnu proveru nije napravljena potpuno ručno: GPT je predložio spisak, a ja sam ga pregledao i ispravio. Ocenjivač je jedan, i nije pohađao predmete, pa je koristio podsetnik iz zvaničnih opisa.
- Ručna provera obuhvata 10 oglasa, pa je to ilustracija, a ne precizno merenje.
- Sistem ne razlikuje da li se tehnologija na predmetu samo pominje ili se zaista uči; jedno pominjanje u materijalu je dovoljno za „pokriveno“.
- ESCO pojmovi su ponekad preširoki ili pogrešni i za veštine iz materijala predmeta (npr. *calculate aircraft weight*, *assist children with homework*), što se vidi u SPARQL upitu o srodnoj pokrivenosti.
- Predfilter i izbor ESCO pojma radi LLM, a granični slučajevi nisu ručno ispravljani.

**Sledeće.**
1. Snimci ekrana aplikacije.
2. Seminarski rad: rezultati na celom kurikulumu, poređenje sa ručnom proverom i ograničenja iz ovog unosa.

**Konsultacije 30.12.2026: smernice.**
- Pored grafa prikazati rezultat i tabelarno, verbalno: za svaki oglas šta traži, sa kojim predmetom se poklapa i šta fali; za svaki predmet šta je iz njega izvučeno.
- Gledati samo smer od oglasa ka kurikulumu. Ono što kurikulum uči, a oglasi ne traže, nije mana fakulteta, pa „zastareo sadržaj“ (smer → oglas) nije nalaz rada.
- Proći kvalitativno kroz svih 35 oglasa, jedan po jedan: za svaku veštinu koja fali odlučiti da li je kurikulum treba da pokrije (pravi jaz) ili je van fokusa smera (npr. elektromehanika za softversko inženjerstvo). Ako fali samo ono što je van fokusa, kurikulum oglasu u suštini odgovara.
- Tabelu 35 oglasa (izvučene kompetencije, mapiranje, šta fali) i njenu analizu uneti u tekst rada.

**Urađeno posle konsultacija.**
- `python -m istrazivanje.analiza_oglasa tabele` pravi `analiza_jaza/tabela_oglasa.md` (zbirna tabela za 34 oglasa sa stručnim zahtevima i tabela po oglasu: veština → predmet ili FALI; oglas O026 posle predfiltera nema stručnih zahteva), `analiza_jaza/tabela_predmeta.md` (za svaki predmet: koje tražene veštine pokriva i u koliko oglasa) i obrazac `analiza_jaza/ocena_jaza.md` sa 328 različitih veština koje fali.
- Kategorije za ocenu: **J** pravi jaz, **F** van fokusa smera, **N** nije tvrda kompetencija ili je preopšte, **G** greška sistema (ipak se uči). `python -m istrazivanje.analiza_oglasa oceni` iz ocena računa pokrivenost svakog oglasa samo nad onim što je u fokusu smera.
- U aplikaciji, tab Graf: ispod grafa za jedan oglas je ista informacija i u tabeli.
- U aplikaciji, tab „5 · Za fakultet“ (admin): nova sekcija 📋 sa tabelom svih oglasa (traži / uči se / J / F / N / G / pokrivenost u fokusu smera) i, za izabrani oglas, tabelom veština → predmet ili FALI sa ocenom zašto fali. „Zastareo sadržaj“ (smer → oglas) je sklopljen, uz napomenu da nije nalaz rada.
- Ručno sam ocenio svih 328 veština koje fale (J 112, F 141, N 51, G 24). Pokrivenost u fokusu smera je u proseku 81%, a pravi jaz je uglavnom cloud/DevOps (rezultat u 3.10).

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
| **Tvrda kompetencija** | stručno znanje ili veština koja se može naučiti na predmetu (jezik, alat, metoda); suprotno od meke veštine, osobine ili uslova rada |
| **ESCO hijerarhija** | veze `skos:broader` od uže ka široj veštini i do grupa veština (nivoi 0–3) |
| **Srodna pokrivenost** | oglas traži veštinu koju kurikulum ne uči, ali kurikulum uči drugu veštinu ispod istog šireg ESCO pojma |
| **Ručna provera** | poređenje izlaza sistema sa mojom ocenom šta oglasu fali, na 10 oglasa |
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
├── config_ra5.yaml        studija slučaja: ceo kurikulum (15 predmeta) i 35 oglasa, varijanta E1 (naziv fajla je ostao od verzije sa 5 predmeta)
├── config_ra_presek.yaml  rezervni plan: isto, samo predmeti čije je izvlačenje završeno (istrazivanje/presek.py)
├── pokreni.py             pokretanje celog programa
├── aplikacija.py          aplikacija u pregledaču (Streamlit), prikaz za korisnika i za administratora
├── engine/                program, koraci 1–5 (učitavanje, izvlačenje, LLM, embedding, ESCO, predfilter, poređenje, dataset)
├── semanticki_veb/        RDF graf, ontologija i SPARQL upiti
├── istrazivanje/          merenje tačnosti, eksperimenti, zbirna tabela, podešavanje praga, analiza grešaka, kvalitativni pregled, ručna provera
├── rucna_provera/         ručna provera: podsetnik o predmetima, moja ocena, potvrda i rezultat (tekstovi oglasa NE idu na git)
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
