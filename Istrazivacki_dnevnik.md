# Istraživački dnevnik

**Projekat 11 — Procena relevantnosti kurikuluma analizom oglasa za posao**
(*Curriculum Relevance Assessment by Analyzing Job Ads*)

Autor: Goran Malešev (E2 162) · Mentor: Goran Savić · Stanje: 07.12.2026.

---

## Pregled (za brzo čitanje)

**Šta radim:** poredim šta se uči na predmetima smera Računarstvo i automatika (FTN) sa onim što traže pravi oglasi za posao, i merim koji podaci o predmetu (opis, ishodi, sadržaj, nastavni materijali) najviše pomažu da to poređenje bude tačno.

**Šta je urađeno:**

| Deo | Stanje | Gde |
|---|---|---|
| Pregled literature | urađeno (12 izvora, 5 detaljno) | `Projekat11.docx` |
| Program (pipeline) od tekstova do rezultata | radi na pravim podacima | `engine/`, `pokreni.py` |
| Pravi podaci: 5 predmeta RA, 35 oglasa, ESCO | prikupljeno | `data/` (nije javno) |
| Ručno označen test skup za predmet SOA (20 oglasa) | urađeno, razmenjen sa koleginicom Ivanom | `zlatni_skup_SOA/` |
| Merenje tačnosti i eksperiment V0–V3 | urađeno za SOA | `istrazivanje/`, `rezultati_objavljeni/` |
| Aplikacija u pregledaču (3 taba) | radi | `aplikacija.py` |

**Glavni nalazi do sada:**

1. Na svih 35 oglasa smer u proseku pokriva **46%** veština koje oglas traži; najtraženije veštine koje nijedan predmet ne uči su TypeScript, JavaScript, C# i PHP.
2. Za predmet SOA, samo iz nastavnog lista sistem **ne vidi nijedno** poklapanje sa oglasima; tek sa **nastavnim materijalima** predmet počinje da se poklapa (8 tačno prepoznatih pokrivenih veština). Materijali su, za sada, izvor koji najviše pomaže.
3. Najveća slabost je izvlačenje veština: metoda rečnik propušta većinu veština iz oglasa (129 od 184 u test delu).

**Kako se čita ovaj dokument:** odeljak 2 objašnjava kako sistem radi i odakle dolazi svaki broj; odeljak 3 daje rezultate; odeljak 6 je dnevnik rada po nedeljama.

---

## 1. Projekat ukratko

1. Iz predmeta smera i iz oglasa za posao izvlačim **listu veština**.
2. Obe liste prevodim na **iste standardne nazive** iz ESCO-a (evropski katalog veština), da bih mogao da ih uporedim.
3. Za svaki oglas računam **poklapanje u oba smera**: koliko traženih veština smer pokriva (oglas → smer) i koliko od onoga što smer uči oglas traži (smer → oglas).
4. Iz toga dobijam **jaz** (šta se traži, a ne uči) i **kandidate za zastareo sadržaj** (šta se uči, a ne traži).
5. Sve čuvam kao **dataset** (oglasi, predmeti, veštine, poklapanja), koji je i sam rezultat projekta.

**Istraživačko pitanje:** da li poređenje postaje tačnije kada predmetu dodam još izvora (ishode, sadržaj, materijale), i koji izvor najviše pomaže?

**Šta je novo u odnosu na najbliži rad (Turaev i sar., 2026):** oni koriste samo ishode učenja i 30 oglasa. Ja merim koliko svaki dodatni izvor o predmetu menja rezultat, na ručno označenom skupu.


### 1.1 Kako projekat pokriva zadatak

| Zahtev iz zadatka | Gde se rešava |
|---|---|
| Izdvojiti kompetencije iz kurikuluma i oglasa | 2.3 (izvlačenje veština) |
| Uporediti ih | 2.4 i 2.5 (ESCO, poređenje) |
| Šta kurikulum dobro pokriva | 2.5 (pokrivenost oglasa) |
| Nedostaci | 2.6 (jaz) |
| Zastareli sadržaji | 2.6 (uči se, a ne traži se) |
| Obogatiti kratke tekstove dodatnim izvorima | 2.2 (nivoi V0–V3) |
| Koji izvori najviše doprinose | 2.7 i 3.3 (merenje, eksperiment V0–V3) |
| Prototip za jedan domen | aplikacija (2.6), domen: FTN, smer Računarstvo i automatika |
| Dataset kao rezultat (smernica profesora) | `rezultati/<naziv_pokretanja>/` (2.6) |

### 1.2 Šta preuzimam od drugih radova, a šta radim drugačije

| | Turaev i sar. (2026) | Moj projekat |
|---|---|---|
| Program | Računarstvo, UAE University, 85 predmeta | FTN, Računarstvo i automatika, 5 predmeta |
| Šta čitaju iz predmeta | samo ishode učenja | opis, ishode, sadržaj, materijale (poredim šta pomaže) |
| Oglasi | 30, isečeni na rečenice-zahteve (483) | 35 sa HelloWorld.rs, ceo tekst oglasa |
| Izvlačenje veština | dva LLM-a | trenutno rečnik (ESCO nazivi i sinonimi u tekstu); LLM sa citatom je pripremljen |
| Standardizacija | ESCO, SBERT, prag 0,50 | ESCO: tačan naziv, inače embedding + prag 0,5; poredim i put bez ESCO-a |
| Provera | uzorak od 50 zapisa, Cohenov κ = 0,79 | ručno označen skup za SOA (20 oglasa), odziv i preciznost po ESCO URI-ju |
| Rezultat | jaz po oblastima | jaz + lista poslova za studenta |

- **Andonovikj i Boškoski (2024)** uparuju tekst sa ESCO veštinama samo embeddingom i kosinusnom sličnošću. Tu ideju koristim u **Putu B** (2.5).
- **Pelucchi i sar. (2026)** uparuju u dva koraka: embedding nađe nekoliko kandidata, LLM izabere tačan. Isti postupak je pripremljen u koraku 2.4 (kada se uključi LLM).

---

## 2. Kako sistem radi i odakle dolaze rezultati

Ovaj odeljak opisuje sistem **onakav kakav danas radi**, sa pravim podacima i podešavanjima iz `config.yaml`. Svaki korak je jedan fajl u `engine/`.

### 2.0 Ko šta radi

Sve korake radi **moj program u Python-u, automatski**, kada pokrenem `python pokreni.py`. Za sada nigde ne radi veštačka inteligencija (LLM); sve su jednostavna pravila i računanje sličnosti.

| Korak | Ko to radi | Kako, jednom rečenicom |
|---|---|---|
| Izvlačenje veština iz teksta | `engine/ekstrakcija.py` | program u tekstu traži sve nazive i sinonime veština iz ESCO-a; svaki pronađen naziv je jedna veština |
| Prevođenje na ESCO | `engine/esco.py` | pronađeni naziv se zameni ESCO pojmom kome pripada (njegovim URI-jem); ako naziv nije tačno iz ESCO-a, uzima se najsličniji pojam |
| Poređenje oglasa sa smerom | `engine/poredjenje.py` | za svaku veštinu iz oglasa proverava da li isti ESCO pojam postoji u nekom predmetu, pa broji |
| Rezultati i dataset | `engine/dataset.py` | sve tabele snima u `rezultati/<naziv_pokretanja>/` |
| Merenje tačnosti | `istrazivanje/evaluacija_zlatni.py` | rezultat programa poredi sa ručno označenim tačnim odgovorima |

**Da li je sve povezano preko ESCO-a?** Da (Put A, koji se podrazumevano koristi). I predmet i oglas idu kroz ESCO, a poređenje se radi tek između ESCO pojmova:

```
Oglas   → izvučene veštine → ESCO pojmovi ─┐
                                            ├─ isti ESCO pojam = veština je pokrivena
Predmet → izvučene veštine → ESCO pojmovi ─┘
```

Iz istog poređenja se računa u oba smera: **oglas → smer** (koliko od onoga što oglas traži smer pokriva) i **smer → oglas** (koliko od onoga što smer uči oglas traži). Kod Puta B se poslednji korak radi bez ESCO pojmova, poređenjem sličnosti naziva (2.5).

### 2.1 Tok podataka

```mermaid
flowchart TB
    subgraph ULAZ["Ulazni podaci (data/, nije javno)"]
        P["Predmeti RA (5)<br/>FTN stranice predmeta<br/>+ nastavni materijali (PDF → tekst)"]
        O["Oglasi (35)<br/>HelloWorld.rs, 04.12.2026"]
        E["ESCO v1.2.1<br/>13.960 veština + sinonimi"]
    end

    S1["1. Učitavanje<br/>tekst predmeta po nivou V0–V3"]
    S2["2. Izvlačenje veština (rečnik)<br/>ESCO nazivi i sinonimi nađeni u tekstu + citat"]
    S3["3. ESCO<br/>svaka veština dobija ESCO URI"]
    S4["4. Poređenje<br/>Put A: isti URI · Put B: sličnost ≥ 0,7"]
    S5["5. Rezultati<br/>rezultati/naziv_pokretanja/*.csv"]

    A["Aplikacija<br/>(3 taba)"]
    M["Merenje tačnosti<br/>zlatni skup SOA"]

    P --> S1
    O --> S1
    S1 --> S2 --> S3 --> S4 --> S5
    E --> S2
    E --> S3
    S5 --> A
    S5 --> M
```

### 2.2 Ulazni podaci: odakle su i šta sadrže

**Predmeti** (`data/predmeti_ra.json`). Za svaki predmet: naziv, opis (cilj), ishodi, sadržaj i nastavni materijali.

| Predmet | Odakle tekst predmeta | Nastavni materijali |
|---|---|---|
| Programming Languages and Data Structures (E214) | stranica predmeta na ftn.uns.ac.rs | nema |
| Object Oriented Programming (E223A) | stranica predmeta | nema |
| Operating Systems (E225) | stranica predmeta | nema |
| Algebra (E213A) | stranica predmeta | 6 PDF-ova, pretvoreno u tekst (~90.000 znakova) |
| Service Oriented Architectures (E2E40N) | stranica predmeta | predavanja i vežbe od koleginice Sare, pretvoreno u tekst (~313.000 znakova, bez ponavljanja i bez pitanja za test) |

**Koliko teksta o predmetu sistem vidi** određuje podešavanje `nivo_predmeta` (to je osnova istraživačkog pitanja):

| Nivo | Polja koja se spajaju u tekst predmeta |
|---|---|
| V0 | naziv + opis |
| V1 | + ishodi |
| V2 | + sadržaj |
| V3 | + nastavni materijali |

**Oglasi** (`data/oglasi.csv`). 35 aktivnih oglasa sa HelloWorld.rs, preuzeto 04.12.2026: ceo tekst oglasa, naziv, firma, link, rok prijave, opis firme. Lični podaci (imejlovi, telefoni) su uklonjeni. Po izboru se tekstu oglasa dodaje opis firme (`oglas_sa_opisom_firme`).

**ESCO** (`data/esco/skills_en.csv`). Evropski katalog veština, verzija 1.2.1, engleski. Za svaku veštinu koristim: URI (jedinstvena adresa), zvanični naziv, sinonime i opis. Ukupno 13.960 veština i 99.623 naziva sa sinonimima. Srpska verzija ESCO-a ne postoji.

### 2.3 Korak 2: izvlačenje veština iz teksta (`engine/ekstrakcija.py`)

Trenutno koristim **metodu rečnik**: program u tekstu traži sve ESCO nazive i sinonime.

- Tekst se pretvori u mala slova i latinicu, pa se prolazi jednom.
- Pogodak se računa samo na granici reči; duži naziv ima prednost („SQL Server“ pobeđuje „SQL“).
- Nazivi kraći od 4 znaka se ne traže (da „it“ ili „pr“ ne postanu veštine), osim spiska pravih tehnologija (`c#`, `sql`, `git`, `php`…).
- Preskače se kratka lista običnih reči koje u ESCO-u znače nešto drugo („lead“, „plan“, „call“…). Na listu sme samo reč viđena kao greška van test dela zlatnog skupa (dnevnik, nedelja 30.11.–07.12.).
- Za svaku nađenu veštinu čuva se **citat**: rečenica iz teksta u kojoj je nađena, da bi se moglo proveriti.

Pripremljena je i druga metoda, **LLM** (vraća veštine sa citatom, a citat se proverava u tekstu), ali je za sada isključena jer zahteva plaćeni API.

### 2.4 Korak 3: prevođenje na ESCO (`engine/esco.py`)

Svaka izvučena veština dobija ESCO URI:

1. Ako je veština napisana isto kao neki ESCO naziv ili sinonim, uzima se taj pojam. Kod metode rečnik to je skoro uvek slučaj, jer su veštine i nađene kao ESCO nazivi.
2. Ako nije, embedding (trenutno TF-IDF) nađe 5 najsličnijih ESCO veština, i uzima se najbolja ako joj je sličnost bar 0,5. Kada se uključi LLM, on bira među tih 5.

Važno za tumačenje grešaka: sinonim može da pripada pojmu neočekivanog naziva. Na primer, reč „design“ je u ESCO-u sinonim pojma *think creatively*, pa se u rezultatima pojavljuje *think creatively*.

### 2.5 Korak 4: poređenje oglasa sa smerom (`engine/poredjenje.py`)

Veštine svih predmeta se spoje u jednu listu (to je „smer“), pa se za svaku veštinu iz oglasa odlučuje da li je pokrivena. Dva načina:

| | Put A: preko ESCO-a (podrazumevano) | Put B: bez ESCO-a |
|---|---|---|
| Kada je veština pokrivena | neki predmet ima **isti ESCO URI** | neki predmet ima veštinu čiji je naziv dovoljno **sličan** (sličnost ≥ 0,7) |
| Prednost | jasno i proverljivo | hvata i ono čega nema u ESCO-u |
| Mana | promaši ako je veština pogrešno mapirana | prag mora da se podesi |

Za svaki oglas se računaju dve mere:

| Mera | Pitanje | Formula |
|---|---|---|
| **oglas → smer** | Koliko smer pokriva ovaj oglas? | pokrivene veštine oglasa / sve veštine oglasa |
| **smer → oglas** | Koliko od onoga što smer uči ovaj oglas traži? | veštine smera koje oglas traži / sve veštine smera |

**Primer sa pravim podacima: oglas O012 „Node.js Developer“ (WorkaNova).**

| Veština nađena u oglasu | ESCO pojam | Pokrivena? | Kojim predmetom |
|---|---|---|---|
| postgresql | PostgreSQL | da | Service Oriented Architectures |
| english | English | da | Service Oriented Architectures |
| design | think creatively | da (greška izvlačenja) | Programming Languages…, SOA |
| typescript | TypeScript | ne | — |
| communication | communication | ne | — |

Oglas → smer = 3/5 = **60%**; smer → oglas = 4,6% (smer uči mnogo više nego što ovaj oglas traži). Primer pokazuje i slabost: oglas traži i Node.js, REST API i transakcije, ali ih rečnik ne nalazi.

### 2.6 Korak 5: rezultati, dataset i aplikacija

Svako pokretanje (`python pokreni.py`) snima rezultate u `rezultati/<naziv_pokretanja>/`. Ovo je i **dataset** projekta:

| Fajl | Šta sadrži |
|---|---|
| `oglasi.csv`, `predmeti.csv` | ulazni tekstovi (predmet na izabranom nivou V0–V3) |
| `vestine_oglasa.csv` | svaka veština iz svakog oglasa: citat, ESCO pojam, da li je pokrivena i kojim predmetom |
| `vestine_predmeta.csv` | svaka veština iz svakog predmeta: citat, ESCO pojam |
| `poklapanja.csv` | za svaki oglas: broj veština, pokriveno, oglas → smer, smer → oglas, šta nedostaje |
| `jaz.csv` | veštine koje oglasi traže, a smer ne pokriva, poređane po broju oglasa |
| `zastareo.csv` | veštine koje predmeti uče, a nijedan oglas ne traži (kandidati, ne dokaz) |
| `config.yaml` | tačna podešavanja kojima su rezultati dobijeni |

**Aplikacija** (`streamlit run aplikacija.py`) samo čita ove fajlove i prikazuje ih; ništa ne računa iznova:

| Tab | Šta prikazuje | Iz kog fajla |
|---|---|---|
| Smer → oglasi | oglasi poređani po pokrivenosti | `poklapanja.csv` |
| Oglas → smer | za izabrani oglas: pokrivene i nedostajuće veštine, sa citatom | `vestine_oglasa.csv` |
| Za fakultet | jaz i kandidati za zastareo sadržaj | `jaz.csv`, `zastareo.csv` |

### 2.7 Merenje tačnosti (`istrazivanje/`)

Da bih znao koliko sistem greši, poredim ga sa **ručno označenim (zlatnim) skupom**: za predmet SOA i 20 oglasa zapisano je koje veštine stvarno postoje i da li ih predmet pokriva.

- Oglasi su izabrani nasumično, srazmerno po vrsti posla (seme 0). Podela: 6 oglasa **razvoj** (smem da podešavam sistem), 14 oglasa **test** (samo merim).
- Poređenje ide po ESCO URI-ju. Odnos predmeta prema veštini ima 4 vrednosti (`pokriveno`, `djelimicno`, `preduslov`, `nije_pokriveno`), u formatu koji smo dogovorili Ivana i ja.
- Mere: **odziv** (koliko tačnih veština je sistem našao) i **preciznost** (koliko je od nađenog tačno), plus tabela pokrivenosti: tačno pokriveno, lažno pokriveno, propušteno.
- `evaluacija_zlatni.py` meri jedno pokretanje; `eksperimenti_zlatni.py` pokreće sistem 8 puta (V0–V3 × Put A/B) i pravi tabelu u `rezultati_objavljeni/`.
- Nacrt skupa je napravio LLM, a ja sam ga pregledao. Ivanin skup (predmet ESI128) koristim na kraju, jednom, kao neviđeni test.

### 2.8 Odakle dolazi koji broj

| Broj u dnevniku | Fajl | Kako je dobijen |
|---|---|---|
| 46% prosečna pokrivenost | `rezultati/helloworld35/poklapanja.csv` | prosek kolone `oglas_smer` |
| 106 veština u jazu | `rezultati/helloworld35/jaz.csv` | broj redova |
| TypeScript u 9 oglasa | `rezultati/helloworld35/jaz.csv` | kolona `broj_oglasa` |
| SOA pokriva 29 traženih veština | `rezultati/helloworld35/vestine_oglasa.csv` | različiti ESCO pojmovi iz oglasa pokriveni predmetom SOA |
| odziv i preciznost, V0–V3 | `rezultati_objavljeni/eksperimenti_zlatni_2026-12-06.csv` | `eksperimenti_zlatni.py` na test delu zlatnog skupa |

### 2.9 Šta je pripremljeno, a još se ne koristi

| Deo | Zašto još nije uključen |
|---|---|
| LLM za izvlačenje veština i izbor ESCO pojma | zahteva plaćeni API |
| Višejezički embedding model (bge-m3, multilingual-e5, mpnet) | treba ga izabrati testom na 30–50 parova; za sada TF-IDF |
| Krouler za oglase | oglasi su preuzeti jednokratno; krouler ima samo osnovu (robots.txt, pauza) |

---

## 3. Rezultati do sada

### 3.1 Svi predmeti i svi oglasi (pokretanje `helloworld35`)

Podešavanja: 5 predmeta, 35 oglasa, nivo V3, metoda rečnik, Put A, verzija koda od 06.12.2026.

**Kako je dobijeno:** jednim pokretanjem `python pokreni.py`. Program je iz svih 5 predmeta (sa materijalima) i svih 35 oglasa izvukao veštine, preveo ih na ESCO i uporedio. Brojevi u tabeli su prebrojani redovi i proseci iz fajlova u `rezultati/helloworld35/` (odeljak 2.8). Ovo **nije provera tačnosti**: pokazuje šta program kaže, ne da li je u pravu.

| Mera | Vrednost |
|---|---|
| Veštine iz predmeta / iz oglasa | 79 / 360 |
| Prosečna pokrivenost oglasa (oglas → smer) | 46% |
| Veštine u jazu | 106 |
| Kandidati za zastareo sadržaj | 33 |

Najtraženije veštine koje nijedan predmet ne uči: TypeScript (9 oglasa), JavaScript (6), C# (4), PHP (4). Predmet SOA pokriva najviše traženih veština (29), jer jedini ima kompletne materijale.

### 3.2 Merenje na zlatnom skupu SOA (test deo, 14 oglasa)

**Kako je dobijeno:** za predmet SOA i 20 oglasa unapred su zapisani tačni odgovori (zlatni skup): koje veštine stvarno stoje u tekstu i da li ih SOA pokriva. Program je obradio iste tekstove, pa sam njegov odgovor uporedio sa tačnim, kao kad se test pregleda pomoću rešenja. Merim samo na 14 test oglasa, na kojima program nisam podešavao.

- **Odziv:** od veština koje stvarno postoje, koliko ih je program našao. Primer: odziv 30% znači da je od 10 stvarnih veština u oglasu našao 3.
- **Preciznost:** od onoga što je program našao, koliko je zaista tačno. Primer: preciznost 41% znači da je od 10 nađenih veština 4 tačno, a 6 pogrešno.

| | Odziv | Preciznost |
|---|---|---|
| Izvlačenje iz predmeta SOA (V3) | 62% | 14% |
| Izvlačenje iz oglasa | 30% | 41% |

### 3.3 Eksperiment V0–V3: koji izvor o predmetu pomaže

**Kako je dobijeno:** isti program sam pokrenuo 8 puta (`python -m istrazivanje.eksperimenti_zlatni`) na istim 14 test oglasa. Menjao sam samo koliko teksta o predmetu SOA program vidi (V0 do V3) i način poređenja (Put A ili Put B), a svako pokretanje sam izmerio kao u 3.2.

Kolone u tabeli:
- **Predmet: odziv / preciznost:** koliko dobro program izvlači veštine iz teksta predmeta.
- **Tačno pokriveno:** zlatni skup kaže da SOA pokriva veštinu (potpuno, delimično ili kao preduslov), i program kaže isto.
- **Lažno pokriveno:** zlatni skup kaže da SOA ne pokriva veštinu, a program kaže da pokriva.
- **Propušteno:** SOA pokriva veštinu, a program kaže da ne pokriva ili veštinu uopšte nije našao u oglasu. Od 55 veština koje SOA pokriva, na V0–V2 program je propustio svih 55.

| Nivo teksta o predmetu | Predmet: odziv / preciznost | Tačno pokriveno / lažno pokriveno / propušteno |
|---|---|---|
| V0 (naziv + opis) | 23% / 50% | 0 / 0 / 55 |
| V1 (+ ishodi) | 23% / 50% | 0 / 0 / 55 |
| V2 (+ sadržaj) | 23% / 33% | 0 / 0 / 55 |
| V3 (+ materijali) | 62% / 14% | Put A: 8 / 16 / 47 · Put B: 10 / 16 / 45 |

**Tumačenje:** nastavni list SOA opisuje XML/SOAP, a materijali pokazuju Go, Docker i mikroservise, pa tek materijali daju poklapanje sa oglasima. Cena je preciznost: usputna pominjanja u materijalima (npr. Python u primeru koda) računaju se kao gradivo. Razlika Put A / Put B je premala da bi se tumačila na 14 oglasa.

---

## 4. Ograničenja i otvorena pitanja

- **Izvlačenje veština:** rečnik nalazi samo ono što je napisano istim rečima kao u ESCO-u; tehnologije kojih nema u ESCO-u (Docker, Spring Boot, Go) ne vidi; pravi greške kod višeznačnih reči („design“ → *think creatively*, „invocation“ → *prayer*).
- **Srpski tekst:** ESCO nema srpski, pa predmeti opisani samo na srpskom dobijaju malo veština (Operating Systems dobija 1).
- **Zlatni skup:** nacrt je napravio LLM, predmet SOA nisam slušao; za predmet postoji samo 49 zlatnih redova na ~300.000 znakova materijala; 14 test oglasa je mali uzorak.
- **Materijali** postoje samo za Algebru i SOA.
- **Oglasi:** 35 umesto ciljanih ~200; uslove korišćenja HelloWorld.rs treba zapisati; LinkedIn zabranjuje automatsko prikupljanje.
- **Otvoreno:** da li SOA materijale smem da delim dalje (dobijeni su od koleginice).

**Rešeno:** ESCO nema srpsku verziju (28 jezika, hrvatski postoji) · Docker i Spring Boot ne postoje u ESCO v1.2.1 · predmeti: 5 predmeta RA · oglasi: HelloWorld.rs (35, 04.12.2026) · Ivanin skup: ESI128 i 20 oglasa sa Infostuda.

---

## 5. Sledeći koraci

| # | Šta radim | Status |
|---|---|---|
| 1 | Bolje izvlačenje bez LLM-a: dopunski rečnik tehnologija kojih nema u ESCO-u, prag pojavljivanja za materijale; podešavam samo na delu razvoj | sledeće |
| 2 | Izbor višejezičkog embedding modela (30–50 parova, 3 modela) | nije počelo |
| 3 | Ponoviti eksperiment V0–V3 posle boljeg izvlačenja | posle 1 i 2 |
| 4 | Više oglasa (cilj ~200) i materijali za ostale predmete | delimično |
| 5 | Merenje na Ivaninom skupu (ESI128), jednom, sa unapred izabranim podešavanjima | na kraju |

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
- Napravio sam prvu verziju programa: ceo tok od tekstova do rezultata, sve podesivo u `config.yaml`, dve tehnike izvlačenja: rečnik (koristi se) i LLM (pripremljen, za sada isključen)
- Preuzeo sam pravi ESCO (v1.2.1, 13.960 veština).
- Prva zapažanja sa pravim ESCO-om: Docker i Spring Boot ne postoje u ESCO-u; rečnik pravi greške kod običnih reči („design“ → *think creatively*).
- Konsultacije (25.11.): uzeti predmete RA, fokus na jedan predmet, materijali od koleginice Sare, oglasi sa HelloWorld.rs.

### Nedelja 30.11.–07.12.2026: pravi podaci, test skup i prvo merenje

**Šta sam uradio.**
- **Pravi podaci:** 5 predmeta RA (Algebra i SOA sa materijalima) i 35 aktivnih oglasa sa HelloWorld.rs. Pokretanje na svim podacima je nazvano `helloworld35` (rezultati u odeljku 3.1).
- **Popravke metode rečnik:** program je bio spor (15 minuta), sada radi za oko 18 sekundi; izbacio sam kratke reči koje su postajale lažne veštine („it“, „pr“, „rt“).
- **Pregledao sam Ivanin test skup** (predmet ESI128, 20 oglasa sa Infostuda) i preuzeo njen format.
- **Napravio sam svoj test skup** za predmet SOA i 20 oglasa (nacrt je napravio LLM, ja sam ga pregledao), podelio ga na 6 oglasa za podešavanje (razvoj) i 14 za merenje (test) i poslao ga Ivani.
- **Izmerio sam sistem** na test skupu i **pustio eksperiment V0–V3** (rezultati i objašnjenje u odeljcima 3.2 i 3.3).
- **Preuredio sam dnevnik:** pregled na početku, opis sistema kakav danas radi (odeljak 2), rezultati na jednom mestu (odeljak 3), dnevnik po nedeljama.

**Jedna ispravka u merenju.** U programu postoji kratka lista reči koje rečnik preskače, jer u ESCO-u znače nešto drugo. Tri reči na toj listi (absorb, crafting, purchase) izabrao sam gledajući baš test oglase. To je kao da pogledam rešenja pre testa, pa sam ih izbacio i uveo pravilo: na listu sme samo reč koju sam video van test oglasa. Rezultat se skoro nije promenio (preciznost 42% → 41%).

**Šta sam naučio.**
- Za SOA tek nastavni materijali daju poklapanje sa oglasima; sam nastavni list ne daje nijedno.
- Najveći problem je izvlačenje veština iz oglasa: većinu veština rečnik ne nađe.

**Odluka.** Fokusiram se na jedan predmet, SOA, jer za njega imam materijale i test skup. Ivanin test skup koristim tek na kraju, jednom, kada moj sistem bude gotov, da bi to bio pravi test na neviđenim podacima.
**Sledeće:** bolje izvlačenje veština (dopunski rečnik tehnologija kojih nema u ESCO-u, prag za usputna pominjanja u materijalima) i izbor višejezičkog embedding modela.

### Nedelja 08.–15.12.2026: LLM izvlačenje, analiza grešaka i izbor ESCO pojma

**Šta sam uradio.**
- **Uključio sam LLM izvlačenje veština.** Model je `gpt-oss-120b` preko besplatnog Groq API-ja, sa temperaturom 0. Za svaku veštinu LLM vraća i citat, a program proverava da citat zaista postoji u tekstu. Svi odgovori se čuvaju na disku (`.llm_kes/`), pa ponovno pokretanje daje iste rezultate i ne troši kvotu.
- **Zamenio sam TF-IDF višejezičkim embedding modelom** (`paraphrase-multilingual-mpnet-base-v2`). TF-IDF ne zna da su „baze podataka“ i „databases“ isto.
- **Podesio sam prag za ESCO** (`prag_esco`) samo na delu razvoj (6 oglasa). Najbolji F1 je na pragu 0,75 (program `podesi_prag.py`).
- **Ponovio sam eksperiment V0–V3 × Put A/B** sa LLM izvlačenjem.
- **Napravio sam analizu grešaka** (`analiza_gresaka.py`). Za svaku veštinu iz zlatnog skupa program kaže gde se izgubila: nije izvučena, izvučena je bez ESCO pojma ili je dobila pogrešan ESCO pojam.
- **Probao sam da LLM bira ESCO pojam** između 5 kandidata koje nađe embedding (ideja iz rada Pelucchi i sar.), u dve varijante: samo pojam istog značenja i pojam istog značenja ili najbliži širi.

**Kako je dobijeno.** Sve je mereno na zlatnom skupu SOA, isto kao u 3.2 i 3.3: varijantu biram samo po delu razvoj (6 oglasa), a na delu test (14 oglasa) samo merim. Rezultati 1–4 su sa test dela.

**Oznake varijanti.** U svim varijantama veštine iz teksta izvlači isti LLM (`gpt-oss-120b`). Razlikuju se samo po tome kako veština dobija ESCO pojam. Embedding prvo nađe 5 ESCO pojmova najsličnijih veštini (kandidati), a onda:

| Oznaka | Ko bira ESCO pojam među 5 kandidata |
|---|---|
| E0 | embedding: uzima najsličnijeg kandidata ako mu je sličnost bar 0,75, inače nijednog |
| E1 | LLM (`gemini-3.5-flash-lite`): bira kandidata **istog značenja**, ili nijednog |
| E2 | isto kao E1, ali sme da izabere i **širi** pojam (npr. *Spring Boot* → *Java*) |
| E4 / E5 | kombinacija: gde je embedding siguran (≥ 0,75) važi njegov izbor, ostalo bira LLM kao u E1 / E2 |
| Put B | ESCO se ne koristi: veština iz oglasa se poredi direktno sa veštinama predmeta (sličnost naziva ≥ 0,7) |

**Rezultat 1: LLM izvlačenje (test deo, nivo V3).**

| | Predmet: odziv / preciznost | Oglasi: odziv / preciznost |
|---|---|---|
| Rečnik (prošla nedelja) | 62% / 14% | 30% / 41% |
| LLM, prag 0,75 | 64% / 21% | 30% / 49% |

LLM je tačniji (preciznost iz oglasa 41% → 49%), ali ne nalazi više veština. To me je iznenadilo, pa sam napravio analizu grešaka.

**Rezultat 2: analiza grešaka (184 veštine iz test oglasa).**

| Gde se veština izgubila | Broj | Udeo |
|---|---|---|
| pronađena, sa tačnim ESCO pojmom | 55 | 30% |
| izvučena, ali bez ESCO pojma (sličnost ispod praga) | 82 | 45% |
| izvučena, ali sa pogrešnim ESCO pojmom | 18 | 10% |
| uopšte nije izvučena | 29 | 16% |

Od 82 veštine bez ESCO pojma, njih 61 u zlatnom skupu ima vezu „šire“: u ESCO-u nema tačnog pojma, nego samo šireg (npr. *Spring Boot* → *Java*). Tačan pojam je među 5 kandidata embeddinga u 42 od 100 promašaja.

**Ovim ispravljam zaključak iz prošle nedelje.** Najveći problem nije izvlačenje nego **prevođenje na ESCO**. LLM izvuče skoro sve, ali embedding ne nađe ESCO pojam ili nađe pogrešan.

**Rezultat 3: ko bira ESCO pojam (test deo, nivo V3, Put A).** Izvlačenje je u sva tri reda isto (LLM). ESCO pojam u E1 i E2 bira `gemini-3.5-flash-lite` (besplatni Google API, 50 veština po upitu).

| Varijanta | Ko bira ESCO pojam | Odziv | Preciznost | F1 | Prosečna pokrivenost oglasa |
|---|---|---|---|---|---|
| E0 | embedding, prag 0,75 | 30% | 49% | 0,37 | 9% |
| E1 | LLM, samo isto značenje | 52% | 31% | 0,39 | 36% |
| E2 | LLM, isto ili širi pojam | 51% | 29% | 0,37 | 44% |

Po F1 izvlačenja na delu razvoj najbolji je E0. LLM izbor nađe mnogo više veština, ali dodaje i mnogo pogrešnih. Neke greške su besmislene (*Playwright*, alat za testiranje → *work with playwrights*; *GCP* → *green computing*). Neke „greške“ su verovatno tačne, ali ih nema u zlatnom skupu (*proaktivnost* → *think proactively*).

**Rezultat 4: uparivanje sa predmetom (nivo V3).** Zlatni skup ima 55 veština iz oglasa koje SOA bar delimično pokriva (`pokriveno`, `djelimicno` ili `preduslov`).

| | Tačno pokriveno | Lažno pokriveno | Propušteno | Nađeno od 55 | Kad kaže „pokriveno“, tačno je |
|---|---|---|---|---|---|
| Put A (E0) | 4 | 9 | 51 | 7% | 31% |
| Put B (bez ESCO-a) | 10 | 20 | 45 | 18% | 33% |
| Put A + LLM izbor (E1) | 20 | 30 | 35 | 36% | 40% |
| Put A + LLM izbor, širi pojam (E2) | 24 | 36 | 31 | 44% | 40% |

Na nivoima V0–V2 sistem i dalje ne nalazi nijedno pokrivanje (0 / 0 / 55), isto kao sa rečnikom.

**Rezultat 5: izbor varijante po uparivanju i kombinacija embeddinga i LLM-a.** Pošto je cilj projekta uparivanje, a ne izvlačenje, uparivanje sam izmerio i na delu razvoj i izračunao F1 uparivanja. Probao sam i kombinaciju: kad je embedding siguran (sličnost ≥ 0,75), važi njegov izbor, a LLM bira samo ostale (E4, E5). Sve je izračunato iz sačuvanih odgovora, bez novih upita.

| Varijanta | Razvoj (6 oglasa): tačno / lažno / propušteno | Razvoj F1 | Test (14 oglasa): tačno / lažno / propušteno | Test F1 |
|---|---|---|---|---|
| E0 (Put A, embedding) | 3 / 5 / 19 | 0,20 | 4 / 9 / 51 | 0,12 |
| Put B (bez ESCO-a) | 5 / 7 / 17 | 0,29 | 10 / 20 / 45 | 0,24 |
| **E1 (LLM, isto značenje)** | 13 / 17 / 9 | **0,50** | 20 / 30 / 35 | **0,38** |
| E2 (LLM, isto ili širi) | 14 / 21 / 8 | 0,49 | 24 / 36 / 31 | 0,42 |
| E4 (kombinacija, kao E1) | 13 / 20 / 9 | 0,47 | 22 / 26 / 33 | 0,43 |
| E5 (kombinacija, kao E2) | 14 / 23 / 8 | 0,47 | 26 / 33 / 29 | 0,46 |

- Po F1 uparivanja na delu razvoj najbolja je **E1**. Na testu ima F1 0,38, **tri puta više** od E0 (0,12) i bolje od Puta B (0,24).
- Kombinacija (E4, E5) nije pomogla onako kako sam očekivao: na razvoju je malo slabija od E1. Kada je embedding siguran, LLM je uglavnom birao isto ili bolje, pa davanje prednosti embeddingu ne popravlja preciznost. Na testu su E4 i E5 nešto bolji, ali po pravilu biram po razvoju, a razlike su u okviru nekoliko redova.
- **Važna napomena o postupku:** kriterijum (izvlačenje → uparivanje) promenio sam posle uvida u test rezultate. Sam izbor je napravljen na delu razvoj, ali to treba imati u vidu. Konačna provera biće Ivanin skup (ESI128), koji sistem nije video.

**Šta sam naučio.**
- Usko grlo je ESCO mapiranje, a ne izvlačenje.
- Za izvlačenje je najbolji osnovni Put A (E0), a za uparivanje sa predmetom, što je glavni cilj projekta, bolji su Put B i Put A sa LLM izborom. Izbor po izvlačenju nije isto što i izbor po uparivanju, pa sam varijantu ponovo izabrao po uparivanju (Rezultat 5). Brojevi su mali (55 veština), pa razliku od nekoliko redova ne treba tumačiti, ali razlika 4 → 20–24 je velika.
- **Procena pokrivenosti zavisi od metode:** isti oglasi i isti predmet daju prosečnu pokrivenost od 9% do 44%. Zato u rezultatima uvek moram da navedem kojom metodom su dobijeni.
- Materijali (V3) ostaju jedini izvor posle kog predmet počinje da se poklapa sa oglasima.

**Ograničenja.**
- Nacrt zlatnog skupa napravio je LLM (Claude). Zato sam za sistem koristio druge modele (`gpt-oss-120b`, Gemini), ali prednost LLM sistema na ovom skupu i dalje nije isključena.
- Besplatni API-ji imaju dnevne kvote. `gemini-3.8-flash` je stao posle oko 10 upita, pa sam prešao na manji `gemini-3.5-flash-lite`, koji pravi više grešaka.
- Deo razvoj ima samo 6 oglasa, pa je izbor varijante nesiguran.

**Sledeće.**
1. Izmeriti delove zadatka koji fale: da li opis firme u oglasu pomaže (`oglas_sa_opisom_firme`) i jedan zaključak za ceo kurikulum.
2. Test na Ivanin dataset.
3. Glavna varijanta je od sada **E1** (izbor po uparivanju na delu razvoj). Sledeća popravka: mala tabela za tehnologije kojih nema u ESCO-u (npr. Spring Boot → Java), napravljena samo na delu razvoj, i jači model za izbor ESCO pojma umesto `gemini-3.5-flash-lite`.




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
| **URI** | jedinstvena adresa pojma, npr. jedne ESCO veštine |
| **Rečnik (metoda)** | izvlačenje veština traženjem ESCO naziva i sinonima direktno u tekstu |
| **Embedding** | tekst pretvoren u niz brojeva; tekstovi sličnog značenja dobijaju slične nizove |
| **Kosinusna sličnost** | broj od 0 do 1 koji kaže koliko su dva embeddinga slična |
| **LLM** | veliki jezički model (GPT, Claude); pripremljen za izvlačenje veština, za sada isključen |
| **V0–V3** | koliko teksta o predmetu sistem vidi: naziv i opis, + ishodi, + sadržaj, + materijali |
| **Put A / Put B** | poređenje preko istog ESCO URI-ja / po sličnosti naziva, bez ESCO-a |
| **Oglas → smer** | koliki deo veština iz oglasa smer pokriva (npr. 3 od 5 = 60%) |
| **Smer → oglas** | koliki deo veština smera oglas traži |
| **Jaz** | veštine koje oglasi traže, a nijedan predmet ne pokriva |
| **Zastareo sadržaj (kandidat)** | veštine koje predmeti uče, a oglasi ne traže; treba ih pogledati, nisu automatski loše |
| **Zlatni skup** | ručno označeni tačni odgovori (kao rešenja testa) sa kojima poredim sistem |
| **Razvoj / test** | deo zlatnog skupa na kom smem da podešavam sistem / deo na kom samo merim |
| **Odziv / preciznost** | koliko tačnih veština je sistem našao / koliko je od nađenog tačno |

---

## 8. Struktura repozitorijuma

```
curriculum-job-alignment/
├── README.md, Istrazivacki_dnevnik.md, PIPELINE.md, Projekat11.docx   dokumentacija
├── config.yaml, config_soa.yaml   podešavanja (podaci, nivo V0–V3, put A/B, model, pragovi)
├── pokreni.py             pokretanje celog programa
├── aplikacija.py          aplikacija u pregledaču (Streamlit, 3 taba)
├── engine/                program, koraci 1–5 (učitavanje, izvlačenje, ESCO, poređenje, dataset)
├── istrazivanje/          merenje tačnosti i eksperimenti
├── zlatni_skup_SOA/       ručno označen skup za SOA (oznake; tekstovi materijala i oglasa NE)
├── rezultati_objavljeni/  tabele sa brojevima iz eksperimenata
├── primer_podaci/         mali izmišljeni primer za probu
├── data/                  NE ide na git: oglasi, predmeti, ESCO
└── rezultati/             NE ide na git: rezultati pokretanja (dataset)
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
