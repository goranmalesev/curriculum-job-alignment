# Istraživački dnevnik

**Projekat 11 — Procena relevantnosti kurikuluma analizom oglasa za posao**
(*Curriculum Relevance Assessment by Analyzing Job Ads*)

Autor: Goran Malešev (E2 162) · Mentor: Goran Savić

---

## 0. Projekat ukratko

1. Iz predmeta smera Računarstvo i automatika na FTN-u (trenutno 5 predmeta, od toga 2 sa nastavnim materijalima) i iz oglasa za posao izvlačim **listu veština**.
2. Obe liste prevodim na **iste standardne nazive** (ESCO), da bih mogao da ih uporedim.
3. Za svaki oglas računam **meru poklapanja u oba smera**: koliko traženih veština smer pokriva i koliko od onoga što smer uči oglas traži. Tako student dobija listu poslova koji odgovaraju njegovom smeru, a fakultet vidi šta mu nedostaje.
4. Sve što prikupim i izračunam čuvam kao **dataset** (celi oglasi, predmeti, veštine), koji je i sam jedan od rezultata.

**Šta je novo u odnosu na najbliži rad (Turaev i sar., 2026):** oni koriste samo ishode učenja i 30 oglasa. Ja proveravam da li uparivanje postaje tačnije kada predmetu dodam još izvora (ishode, sadržaj, materijale), i to merim na ručno proverenim primerima.

Kako su delovi sistema povezani: odeljak 3 (Arhitektura sistema).

---

## 0.1 Kako metodologija pokriva zadatak projekta

| Zahtev iz zadatka | Gde se rešava |
|---|---|
| Izdvojiti kompetencije iz kurikuluma i oglasa | Korak 2 |
| Uporediti ih | Koraci 3 i 4 |
| Pokazati šta kurikulum dobro pokriva | Korak 4 (pokrivenost oglasa) |
| Pokazati nedostatke | Korak 5 (jaz) |
| Pokazati zastarele sadržaje | Korak 5 (uči se, a ne traži se) |
| Obogatiti kratke tekstove dodatnim izvorima | Korak 7 (V0–V3, opis firme) |
| Istražiti koji izvori najviše doprinose | Korak 7 + ručna provera iz koraka 6 |
| Prototip za jedan domen | Korak 5 (aplikacija), domen: FTN, smer Računarstvo i automatika |
| Dataset kao rezultat (smernica profesora) | Korak 1 i modul `dataset` |

## 0.2 Šta preuzimam od Turaeva i sar. (2026), a šta radim drugačije

| | Turaev i sar. | Moj projekat |
|---|---|---|
| Program | Računarstvo, UAE University, 85 predmeta | FTN, Računarstvo i automatika |
| Šta čitaju iz predmeta | samo ishode učenja | opis, ishode, sadržaj, materijale (poredim šta pomaže) |
| Oglasi | 30, isečeni na rečenice-zahteve (483) | 35 sa HelloWorld.rs (cilj ~200), ceo tekst oglasa |
| Izvlačenje veština | dva LLM-a, neslaganja se rešavaju u dva koraka | trenutno rečnik (ESCO nazivi i sinonimi u tekstu); LLM uz citat iz teksta je pripremljen kao druga tehnika |
| Standardizacija | ESCO, SBERT, prag sličnosti 0,50 | ESCO preko višejezičkog embeddinga + LLM bira tačnu veštinu; poredim i put bez ESCO-a |
| Provera | uzorak od 50 zapisa, Cohenov κ = 0,79 za polje veštine | Ivanin označeni skup kao test (20 oglasa) i moj skup za razvoj (20 oglasa); odziv i preciznost po ESCO URI-ju, saglasnost (κ) na 3–5 zajedničkih oglasa |
| Jezik | engleski | srpski + engleski |
| Rezultat | jaz po oblastima računarstva | jaz + lista poslova za studenta |

Pored Turaeva, koristim ideje iz još dva rada:
- **Andonovikj i Boškoski (2024)** uparuju tekst sa ESCO veštinama samo pomoću embeddinga i kosinusne sličnosti, bez dodatne provere. Tu ideju koristim u **Putu B** (korak 8), s tim što veštinu iz oglasa ne poredim sa ESCO-om, nego direktno sa veštinama iz predmeta.
- **Pelucchi i sar. (2026)** uparuju u dva koraka. Prvo embedding brzo pronađe nekoliko najsličnijih veština (kandidata). Među njima je obično i tačna, ali ima i pogrešnih. Zatim LLM pregleda kandidate i odluči koji je tačan. Isto radim u **koraku 3**: za veštinu „SQL upiti“ embedding vrati 5 kandidata (npr. SQL, PL/SQL, MySQL, NoSQL, upravljanje bazama podataka), a LLM izabere **SQL**. Sam embedding bi lako izabrao pogrešnu veštinu, npr. MySQL, jer je i ona značenjem blizu.

## 1. Osnovni pojmovi (onako kako ih ja koristim)

| Pojam | Šta znači u ovom projektu |
|---|---|
| **Kurikulum** | Spisak predmeta smera sa opisom, ciljem, ishodima i sadržajem svakog predmeta. |
| **Oglas** | Tekst oglasa za posao: šta se radi i šta se traži od kandidata. |
| **Veština** | Jedna konkretna stvar koju neko zna ili ume: „SQL“, „Java“, „rad u timu“. |
| **Ekstrakcija veština** | Iz teksta izvučem listu veština. Npr. iz „Iskustvo sa Javom i Spring Bootom“ dobijem `[Java, Spring Boot]`. |
| **ESCO** | Evropski spisak veština. Svaka veština ima jedan standardni naziv i ID. Koristim ga kao rečnik da „JS“, „JavaScript“ i „Javascript programiranje“ postanu ista stavka. |
| **Mapiranje na ESCO** | Za veštinu iz teksta nađem kojoj ESCO veštini odgovara. |
| **Embedding** | Tekst pretvoren u niz brojeva. Tekstovi sličnog značenja dobijaju slične nizove, pa mogu da merim koliko su dva teksta slična. |
| **Kosinusna sličnost** | Broj koji kaže koliko su dva embeddinga slična: blizu 1 znači „isto značenje“, blizu 0 znači „nema veze“. |
| **Višejezički model** | Embedding model koji „baze podataka“ i „databases“ smešta blizu, pa mogu da poredim srpski i engleski tekst. |
| **LLM** | Veliki jezički model (npr. GPT, Claude). Koristim ga za izvlačenje veština iz teksta i za proveru da li je neko uparivanje tačno. |
| **Pokrivenost oglasa** | Koliki deo veština iz oglasa smer pokriva. Oglas traži 8 veština, smer pokriva 4: pokrivenost je 4/8 = 50%. |
| **Jaz (skills gap)** | Veštine koje se često traže u oglasima, a nijedan predmet ih ne pokriva. |
| **Obogaćivanje** | Kratkom opisu predmeta dodam još teksta (ishode, sadržaj, materijale) da bi se lakše videlo šta se na predmetu uči. |
| **Referentni skup** | Mali skup primera koje sam **ručno** proverio. Služi da izmerim koliko sistem greši. |
| **Krouler** | Program koji automatski skida tekstove sa sajta (npr. oglase). |

---

## 2. Metodologija: šta konkretno radim

Postupak objašnjavam na jednom primeru. **Nazivi predmeta, tekst oglasa i brojevi u primeru su izmišljeni i služe samo za ilustraciju.** Prave vrednosti će biti u pilotu.

### Korak 1 — Prikupljam podatke

**Kurikulum.** Fokusiram se na mali broj predmeta smera *Računarstvo i automatika* (smernica: 2–3 predmeta; trenutno ih je 5, a nastavne materijale imaju Algebra i Service Oriented Architectures). Za njih ne uzimam samo knjigu predmeta (naziv, cilj, ishodi, sadržaj, literatura), nego i **nastavne materijale** (slajdove, zadatke), jer oni najbolje pokazuju šta se na predmetu stvarno uči. Engine pravim generički, tako da se kasnije isti postupak pokrene za bilo koji predmet ili smer.

**Oglasi.** Sa portala (LinkedIn, Infostud, HelloWorld; konačan izbor zavisi od uslova korišćenja) prikupljam oglase za poslove koji odgovaraju smeru („Java developer“, „Software engineer“, „QA engineer“...). Za početak je dovoljno oko 200 oglasa; trenutno imam 35 aktivnih oglasa sa HelloWorld.rs (04.12.2026). Pre prikupljanja proveravam uslove korišćenja sajta i `robots.txt`. Ne čuvam lične podatke, a sirove oglase ne stavljam u javni repozitorijum.

**Dataset kao rezultat.** Sve što prikupim i obradim čuvam kao skup podataka (dataset), koji je i sam jedan od rezultata projekta:

| Deo dataseta | Šta sadrži |
|---|---|
| `oglasi` | ceo tekst oglasa, naziv pozicije, firma, izvor, link, datum prikupljanja |
| `predmeti` | naziv, cilj, ishodi, sadržaj, nastavni materijali (tekst) |
| `vestine` | za svaki oglas i predmet: veština, citat iz teksta, ESCO naziv i ID |
| `poklapanja` | za svaki par oglas–smer: mera poklapanja u oba smera |

Za testiranje koristim i **Ivanin dataset**, koji mi je profesor odredio kao test skup (vidi korak 6).

*Primer:*
> **Predmet „Baze podataka“** — Ishodi: student ume da projektuje relacionu bazu i piše SQL upite. Sadržaj: ER model, normalizacija, SQL, transakcije, PostgreSQL.
>
> **Oglas „Junior Backend Developer“** — Tražimo: Java, Spring Boot, SQL (PostgreSQL), REST API, Git, Docker, dobra komunikacija.

### Korak 2 — Iz svakog teksta izvlačim listu veština

LLM-u dam tekst i tražim da vrati listu veština. Uz svaku veštinu mora da navede i deo teksta iz kog ju je izvukao, da bih mogao da proverim da nije izmislio.

**Napomena (profesor, 23.11.):** tehniku izvlačenja treba preispitati. Pored LLM-a razmatram i jednostavnije tehnike (npr. traženje ESCO naziva i sinonima direktno u tekstu) i modele specijalizovane za izvlačenje veština iz oglasa. Izbor donosim poređenjem na test skupu.

*Primer:*
- Predmet „Baze podataka“ → `[projektovanje relacionih baza, SQL, normalizacija, transakcije, PostgreSQL]`
- Oglas → `[Java, Spring Boot, SQL, PostgreSQL, REST API, Git, Docker, komunikacija]`

### Korak 3 — Prevodim veštine na ESCO nazive

Problem: ista veština se piše na različite načine („SQL upiti“, „SQL“, „rad sa bazama“). Zato svaku veštinu prevodim na ESCO naziv:

1. Svaku ESCO veštinu jednom pretvorim u embedding.
2. Veštinu iz teksta pretvorim u embedding i nađem 5 najsličnijih ESCO veština.
3. LLM bira koja od tih 5 je tačna, ili kaže „nijedna“.

*Primer:* „SQL upiti“ → kandidati iz ESCO-a → LLM bira **SQL**.

Posle ovog koraka i predmeti i oglasi su **liste ESCO veština**, pa ih mogu direktno porediti.

**Napomena o jeziku:** ESCO postoji na 28 jezika, ali **srpski nije među njima** (hrvatski jeste). Zato veštine sa srpskog ne tražim po nazivu, već preko višejezičkog embedding modela, koji srpsku veštinu poredi sa engleskim ESCO nazivima. Kao proveru mogu da probam i hrvatske ESCO nazive.

### Korak 4 — Poredim oglas sa smerom

Spojim veštine svih predmeta smera u jednu listu. Za svaki oglas gledam koje njegove veštine se nalaze u toj listi.

*Primer:*

| Veština iz oglasa | Da li je smer pokriva? | Kojim predmetom? |
|---|---|---|
| Java | da | Objektno programiranje (primer) |
| Spring Boot | ne | — |
| SQL | da | Baze podataka |
| PostgreSQL | da | Baze podataka |
| REST API | da | Veb programiranje (primer) |
| Git | ne | — |
| Docker | ne | — |
| komunikacija | ne | — |

**Pokrivenost oglasa = 4/8 = 50%.** Nedostaju Spring Boot, Git, Docker i komunikacija.

**Poklapanje u oba smera.** Za svaki oglas dobijam meru poklapanja, a poređenje radi u dva smera:

| Smer | Pitanje | Mera |
|---|---|---|
| **oglas → smer** | Koliko smer pokriva ovaj oglas? | pokriveno / sve veštine oglasa (u primeru 4/8 = 50%) |
| **smer → oglas** | Koliko ovaj oglas traži od onoga što smer uči? | pokriveno / sve veštine smera |

Prvi smer kaže studentu da li je spreman za oglas. Drugi smer kaže koliko je oglas „na temu“ smera: oglas može da traži samo 2 veštine i da ih smer obe pokriva (100%), a da je ipak slabo povezan sa onim što smer uči. U aplikaciji to znači: **izaberem smer i dobijem oglase**, ili **izaberem oglas i vidim koliko ga smer pokriva**.

### Korak 5 — Rezultat za studenta i za fakultet

- **Student** bira smer i vidi oglase poređane po pokrivenosti, a za svaki oglas i šta mu nedostaje. To je aplikacija koju je profesor opisao.
- **Fakultet** vidi veštine koje se često traže u oglasima, a nijedan predmet ih ne pokriva (npr. „Docker se traži u 40% oglasa, nijedan predmet ga ne pokriva“). To je jaz.
- **Fakultet** vidi i obrnuto: veštine koje predmeti uče, a skoro nijedan oglas ih ne traži (npr. „alat X se uči na dva predmeta, a traži se u 1% oglasa“). To su kandidati za **zastareo sadržaj**. Ovo ne znači automatski da je sadržaj loš (teorija i osnove se retko pišu u oglasima), već da ga treba pogledati.

Oba prikaza dolaze iz **iste tabele** (oglasi × veštine × predmeti), samo je drugačije čitamo: student čita po redovima (oglas po oglas), fakultet po kolonama (veština po veština).

### Korak 6 — Proveravam koliko sistem greši

Proveru radim na **označenim (zlatnim) skupovima** u Ivaninom formatu. Jedan skup ima dva fajla:

| Fajl | Šta sadrži |
|---|---|
| `izdvajanje.csv` | kompetencije iz nastavnog lista, materijala i oglasa; za svaku tip, ESCO URI (ako postoji), veza sa ESCO pojmom i doslovan citat |
| `uparivanje.csv` | za svaku kompetenciju iz oglasa odnos prema predmetu: `pokriveno`, `djelimicno`, `preduslov` ili `nije_pokriveno`; podela na `razvoj` i `test` |

1. Sistem obradi iste tekstove (predmet i oglase iz skupa).
2. Poredim **po ESCO URI-ju**, ne po nazivu: kompetencija je pronađena ako sistem u istom dokumentu ima isti ESCO pojam (ili jedan od prihvatljivih).
3. Merim:
   - **Odziv izdvajanja:** od kompetencija iz skupa, koliko ih je sistem pronašao?
   - **Preciznost izdvajanja:** od onoga što je sistem pronašao, koliko je u skupu?
   - **Uparivanje:** tabela „odnos u skupu × šta je sistem rekao“ (pokriveno / nije pokriveno / nije ni izvukao). Odnos ne svodim na da/ne, jer su `djelimicno` i `preduslov` posebne kategorije.

**Dva skupa:**
- **Ivanin skup (test):** predmet ESI128 (Uvod u baze podataka) i 20 oglasa sa Infostuda. Profesor ga je odredio kao moj test skup. Pošto ga nisam pravio, za moj sistem je neviđen: podešavanja biram pre merenja i ne menjam ih posle gledanja rezultata.
- **Moj skup (razvoj):** predmet Service Oriented Architectures (E2E40N) i 20 oglasa sa HelloWorld.rs. Služi za razvoj sistema, a Ivani kao test za njen sistem. Tokom podešavanja gledam samo deo `razvoj`.

**Saglasnost:** Ivana i ja označavamo i po 3–5 oglasa iz skupa onog drugog, pa računamo koliko se slažemo (Cohenov κ).

### Korak 7 — Glavni eksperiment: da li više izvora pomaže?

Isti postupak (koraci 2–6) pokrećem više puta, svaki put sa više teksta o predmetu:

| Verzija | Šta sistem zna o predmetu |
|---|---|
| V0 | samo naziv i kratak opis |
| V1 | + ishodi učenja |
| V2 | + detaljan sadržaj |
| V3 | + nastavni materijali (ako su dostupni) |

Za svaku verziju zapišem preciznost i odziv iz koraka 6. **Pitanje: da li rezultat raste kada dodam izvor, i koji izvor najviše pomaže?**

Isto mogu da uradim i na strani oglasa (oglas sam / oglas + opis firme).

### Korak 8 — Drugi eksperiment: sa ESCO-om ili bez njega

- **Put A (preko ESCO-a):** kako je opisano gore.
- **Put B (bez ESCO-a):** veštinu iz oglasa direktno poredim embeddingom sa veštinama iz predmeta. Ako je sličnost iznad praga, računam da je pokrivena. **Prag ne biram unapred:** probam nekoliko vrednosti (npr. 0,5; 0,6; 0,7; 0,8) na ručno označenom skupu i uzmem onu koja daje najbolji rezultat.

Na istom ručnom skupu poredim koji put češće pogađa. Put B je jednostavniji, ali može da pogreši kod sličnih veština (npr. „MySQL“ i „PostgreSQL“). Put A je strožiji, ali ESCO možda ne sadrži sve nove alate.

### Izbor embedding modela

Pošto su predmeti na srpskom, a mnogi oglasi na engleskom, treba mi višejezički model. Kandidati: `BAAI/bge-m3`, `intfloat/multilingual-e5-large`, `paraphrase-multilingual-mpnet-base-v2`. Biram tako što ručno napravim 30–50 parova (npr. „baze podataka“ – „databases“, „rad u timu“ – „teamwork“) i proverim koji model ih najbolje prepoznaje kao slične. Ćirilicu pre obrade prebacujem u latinicu.

---

## 3. Arhitektura sistema

Ovaj odeljak pokazuje **od kojih delova se sistem sastoji i kako podaci prolaze kroz njih**. Delovi se poklapaju sa koracima metodologije iz odeljka 2.

### 3.1 Dva dela projekta

Kao što je dogovoreno na konsultacijama, projekat ima dva odvojena dela:

| Softverski deo (engine) | Istraživački deo |
|---|---|
| Program koji od tekstova predmeta i oglasa pravi rezultat: pokrivenost i jaz. | Eksperimenti koji proveravaju koliko je taj rezultat tačan i šta ga popravlja. |
| Koraci 1–5 iz odeljka 2 | Koraci 6–8 iz odeljka 2 |
| Rezultat: aplikacija za studenta i pregled za fakultet | Rezultat: tabele preciznosti i odziva, odgovor na istraživačko pitanje |

Istraživački deo **ne pravi novi sistem**, nego isti engine pokreće više puta sa različitim podešavanjima (V0–V3, Put A / Put B, različiti embedding modeli) i meri rezultat.

---

### 3.2 Dijagram

```mermaid
flowchart TB
    subgraph IZVORI["Izvori podataka"]
        K["Knjiga predmeta FTN<br/>(PDF)"]
        O["Portal sa oglasima"]
        E["ESCO<br/>(CSV, engleski + hrvatski)"]
    end

    subgraph ENGINE["Softverski deo (engine)"]
        S1["1. Prikupljanje<br/>krouler + čitanje PDF-a"]
        S2["2. Izvlačenje veština<br/>LLM + citat iz teksta"]
        S3["3. Prevođenje na ESCO<br/>embedding → 5 kandidata → LLM bira"]
        S4["4. Poređenje<br/>tabela oglasi × veštine × predmeti"]
    end

    subgraph IZLAZ["5. Rezultat"]
        A1["Za studenta:<br/>smer → oglasi, oglas → smer"]
        A2["Za fakultet:<br/>jaz i moguće zastareo sadržaj"]
        A3["Dataset:<br/>oglasi, predmeti, veštine, poklapanja"]
    end

    subgraph ISTR["Istraživački deo"]
        R1["6. Zlatni skupovi:<br/>Ivanin (test) + moj SOA skup (razvoj)"]
        R2["Merenje: preciznost i odziv"]
        R3["7–8. Eksperimenti:<br/>V0–V3, Put A / Put B, modeli"]
    end

    K --> S1
    O --> S1
    S1 --> S2 --> S3 --> S4
    E --> S3
    S4 --> A1
    S4 --> A2
    S4 --> A3
    S4 --> R2
    R1 --> R2
    R3 -. "pokreće engine sa drugim podešavanjima" .-> S2
    R2 --> R3
```

---

### 3.3 Put jednog oglasa kroz sistem

Najlakše se razume ako se prati jedan oglas (primer je izmišljen, isti kao u odeljku 2):

| Deo | Šta ulazi | Šta izlazi |
|---|---|---|
| **1. Prikupljanje** | stranica oglasa „Junior Backend Developer“ | čist tekst oglasa + datum i izvor |
| **2. Izvlačenje veština** | tekst oglasa | `[Java, Spring Boot, SQL, PostgreSQL, REST API, Git, Docker, komunikacija]`, uz citat za svaku |
| **3. Prevođenje na ESCO** | „SQL“, „Git“, ... | ESCO naziv i ID za svaku veštinu (ili „nema u ESCO-u“) |
| **4. Poređenje** | ESCO veštine oglasa + ESCO veštine svih predmeta RA | Java (da), SQL (da), PostgreSQL (da), REST API (da), Spring Boot (ne), Git (ne), Docker (ne), komunikacija (ne) |
| **5. Rezultat** | tabela iz koraka 4 | pokrivenost 50%; nedostaju Spring Boot, Git, Docker i komunikacija |

Predmet prolazi **isti put** (koraci 1–3), samo što je ulaz tekst iz knjige predmeta umesto oglasa.

---

### 3.4 Delovi sistema (moduli)

| Modul | Šta radi | Ulaz | Izlaz |
|---|---|---|---|
| `prikupljanje` | Skida oglase sa portala i vadi tekst predmeta iz PDF-a. Poštuje `robots.txt`, pravi pauzu između zahteva, ne čuva lične podatke. | URL-ovi, PDF | tekst + datum + izvor |
| `ekstrakcija` | Šalje tekst LLM-u i dobija listu veština sa citatima. Model i podešavanja su fiksirani da bi rezultat bio ponovljiv. | tekst | lista veština (JSON) |
| `esco` | Pretvara ESCO veštine u embeddinge (jednom) i za svaku veštinu iz teksta nalazi ESCO naziv. | lista veština | lista ESCO ID-eva |
| `poredjenje` | Pravi tabelu oglasi × veštine × predmeti i računa meru poklapanja u oba smera (oglas → smer, smer → oglas) i jaz. | ESCO veštine oglasa i predmeta | mera poklapanja za svaki oglas, lista jazova |
| `dataset` | Snima sve u skup podataka: cele oglase, predmete, izvučene veštine i poklapanja. | rezultati svih koraka | dataset (CSV/JSON) |
| `aplikacija` | Student bira smer i vidi oglase; fakultet vidi jaz. | rezultati poređenja | prikaz u pregledaču |
| `evaluacija` | Poredi sistem sa zlatnim skupom po ESCO URI-ju. | rezultat sistema + `izdvajanje.csv` i `uparivanje.csv` | odziv i preciznost izdvajanja, tabela uparivanja |
| `eksperimenti` | Pokreće engine za V0–V3, Put A / Put B i različite modele i zapisuje rezultate. | podešavanja | tabela rezultata |

---

### 3.5 Struktura repozitorijuma

Prva verzija pipeline-a je implementirana (Unos 7). Svaki korak iz odeljka 2 je jedan fajl:

```
curriculum-job-alignment/
├── README.md                 kratak opis projekta
├── Istrazivacki_dnevnik.md   istraživački dnevnik sa arhitekturom (ovaj dokument)
├── PIPELINE.md               kako se pokreće kod i koji fajl je koji korak
├── Projekat11.docx           pregled literature
├── config.yaml               sva podešavanja (predmeti, izvori, nivo V0–V3, put A/B, model, pragovi)
├── config_soa.yaml           isto, ali samo SOA i 20 oglasa iz mog zlatnog skupa
├── pokreni.py                pokretanje celog pipeline-a
├── aplikacija.py             prototip aplikacije (Streamlit)
├── requirements.txt          potrebne biblioteke
├── engine/                   softverski deo (koraci 1–5)
│   ├── ucitavanje.py         1. učitavanje predmeta i oglasa, nivoi V0–V3
│   ├── krouler.py            1. osnova za krouler (robots.txt, pauza)
│   ├── ekstrakcija.py        2. izvlačenje veština: rečnik ili LLM
│   ├── esco.py               3. prevođenje na ESCO
│   ├── embedding.py          3. embedding model
│   ├── poredjenje.py         4–5. poklapanje u oba smera, jaz, zastareo sadržaj
│   ├── dataset.py            5. snimanje dataseta
│   ├── pipeline.py           povezuje korake 1–5
│   ├── llm.py, tekst.py      pomoćni moduli
├── istrazivanje/             istraživački deo (koraci 6–8)
│   ├── evaluacija.py         6. prva verzija evaluacije (stari format test skupa: da/ne)
│   ├── evaluacija_zlatni.py  6. merenje na zlatnom skupu po ESCO URI-ju (Ivanin format)
│   ├── pripremi_zlatni_skup.py  izbor oglasa i radni fajlovi za označavanje
│   ├── eksperimenti.py       7–8. stara verzija (izmišljeni test skup)
│   └── eksperimenti_zlatni.py  7–8. V0–V3 × Put A/B na test delu zlatnog skupa
├── primer_podaci/            mali izmišljeni primer za probu
├── zlatni_skup_SOA/          moj zlatni skup (oznake mogu na git; tekstovi materijala i oglasa NE)
├── rezultati_objavljeni/     agregatne tabele eksperimenata (samo brojevi, mogu na git)
├── data/                     NE ide na git: pravi oglasi, predmeti, ESCO (i data/zlatni_soa/)
├── rezultati/                NE ide na git: izlaz pokretanja (dataset)
└── rezultati_arhiva/         NE ide na git: stara pokretanja na izmišljenim podacima
```

### 3.6 Tehnologije (plan, može da se promeni)

| Za šta | Plan | Zašto |
|---|---|---|
| Jezik | Python | najviše biblioteka za obradu teksta |
| Čitanje PDF-a | `pdfplumber` | knjiga predmeta je u PDF-u |
| Krouler | `requests` + `BeautifulSoup` | dovoljno za jednostavne stranice sa oglasima |
| Embeddings | `sentence-transformers` | lako se menja model (bge-m3, multilingual-e5, mpnet) |
| LLM | jedan model preko API-ja; za sada ga ne koristim (bez plaćenog API-ja, Unos 8) | izvlačenje veština i izbor ESCO kandidata |
| Čuvanje podataka | CSV / JSON fajlovi | za ~200 oglasa baza nije potrebna |
| Aplikacija | Streamlit | brz prototip bez posebnog frontenda |

---

## 4. Šta još ne znam (proveriti)

- Nastavni materijali za ostale predmete (trenutno ih imaju samo Algebra i SOA).
- Uslovi korišćenja i `robots.txt` za HelloWorld.rs (zapisati).
- Da li ću koristiti LLM i koji (za sada ne, zbog troška).
- Koliko dobro višejezički modeli rade za srpski (proveravam testom iz odeljka „Izbor embedding modela“).
- Da li neko ko je slušao SOA (E2E40N) može da pregleda odnose u mom zlatnom skupu.
- Da li smem da prosledim SOA materijale Ivani (dobijeni su od koleginice).
- LinkedIn u uslovima korišćenja zabranjuje automatsko prikupljanje; proveriti sa profesorom da li oglase sa LinkedIna prikupljam ručno, koristim gotov dataset ili uzimam drugi portal.
- Šta je tačno mislio pod „FTN baze“ kao izvorom za dataset.

**Rešeno:** ESCO ne postoji na srpskom (postoji na 28 jezika, među njima hrvatski). Izvor: [ESCO languages](https://esco.ec.europa.eu/en/escopedia/ESCO-languages).

**Rešeno:** ESCO ne pokriva sve konkretne alate: Docker i Spring Boot u njemu ne postoje (provera na v1.2.1, Unos 7).

**Rešeno:** Ivanin dataset: predmet ESI128 i 20 oglasa sa Infostuda, ručno označene kompetencije sa ESCO URI-jem i odnosom prema predmetu u 4 kategorije (Unos 8).

**Rešeno:** predmeti: 5 predmeta RA (Programming Languages and Data Structures, Object Oriented Programming, Operating Systems, Algebra, Service Oriented Architectures), Unos 8.

**Delimično rešeno:** za oglase je korišćen HelloWorld.rs (35 oglasa, 04.12.2026, Unos 8). Uslove korišćenja i `robots.txt` za taj portal treba zapisati.

---

## 5. Dnevnik

### Unos 1 — pregled literature (do 28.10.2026)

- Pregledano 12 izvora, u celini pročitano 5 (Andonovikj i Boškoski 2024; Senger i sar. 2024; Patterson 2026; Pelucchi i sar. 2026; Turaev i sar. 2026), ostali na nivou apstrakta.
- Najbliži rad: Turaev i sar. (2026). Izvlače veštine iz ishoda učenja pomoću LLM-a, mapiraju ih na ESCO i porede sa 30 oglasa za jedan program.
- Zapažanje: nisam našao rad koji meri koliko svaki dodatni izvor o predmetu poboljšava uparivanje. To je moja hipoteza za doprinos; proveriću je čitanjem punih tekstova.
- Dokument: `Projekat11.docx`.

### Unos 2 — konsultacije sa profesorom (28.10.2026)

- Oslanjam se na Turaeva i sar., ali sa više izvora na obe strane.
- Metodologiju opisati konkretno: šta tačno radim, kojim redom, sa kojim podacima.
- Mapiranje kurikuluma na nešto konkretno: preko ESCO-a i preko embeddinga.
- Embedding model mora biti višejezički (srpski + engleski).
- Razdvojiti softverski deo (pipeline, aplikacija) od istraživačkog dela (eksperimenti, evaluacija).
- Pogledati i druge metode i izvore, ne samo Turaeva i sar.
- Domen: FTN Novi Sad. Student bira smer i dobija oglase povezane sa smerom.
- GitHub repozitorijum deljen sa profesorom (`savic071`).

### Unos 3 — prepravka metodologije (08.11.2026)

- Metodologiju sam prepisao kao niz koraka sa primerom (odeljak 2), da bude jasno šta ulazi i šta izlazi iz svakog koraka.
- Izbacio sam stvari koje za sada ne koristim (složen indeks usklađenosti, mere za rangiranje), da se fokusiram na osnovno: pokrivenost oglasa, preciznost i odziv.
- Sledeće: početi od smera Računarstvo i automatika i proveriti dostupnost kurikuluma.

### Unos 4 — arhitektura i dorade (15.11.2026)

- Dodao sam arhitekturu (odeljak 3): koji delovi sistema postoje i kako podaci idu kroz njih.
- Proverio sam da ESCO nema srpsku verziju; dodao napomenu u korak 3.
- Za Put B prag sličnosti biram na ručno označenom skupu, a ne unapred.
- Zapisao sam koje ideje uzimam iz drugih radova, ne samo iz Turaeva (odeljak 0.2).

### Unos 5 — jedan dokument (17.11.2026)

- Dnevnik i arhitekturu sam spojio u jedan dokument, da sve bude na jednom mestu.

### Unos 6 — smernice sa časa (23.11.2026)

Profesor je rekao:
- Fokus na **2–3 predmeta**, sa **nastavnim materijalima**.
- Napraviti **generički engine** (isti postupak za bilo koji predmet ili smer).
- Za **svaki oglas** dobijam **meru poklapanja**.
- Poklapanje je **dvosmerno**: smer → oglasi i oglas → smer.
- Jedan od rezultata je **dataset** u kome čuvam cele oglase i izvučene veštine (izvori: FTN, LinkedIn).
- **Ivanin dataset** je moj **test skup**.
- **Tehniku izvlačenja** veština treba preispitati.
- **Sledeći korak: implementirati pipeline.**

Šta sam promenio: korak 1 (2–3 predmeta, nastavni materijali, dataset), korak 2 (napomena o tehnici izvlačenja), korak 4 (poklapanje u oba smera), korak 6 (Ivanin dataset), odeljak 4 (nova pitanja) i sledeće korake.

### Unos 7 — prva verzija pipeline-a (24.11.2026)

- Implementiran ceo tok (koraci 1–8) kao generički engine: sve se podešava u `config.yaml`.
- Dve tehnike izvlačenja veština (rečnik i LLM), poklapanje u oba smera, dataset kao rezultat, prototip aplikacije.
- Isprobano na malom izmišljenom primeru (`primer_podaci/`): radi od početka do kraja. Na primeru F1 raste od V0 do V3, ali brojevi ne govore ništa o pravim predmetima.
- Preuzeo sam pravi ESCO (v1.2.1, engleski, CSV): fajl `skills_en.csv` sa 13.960 veština. Čuva se u `data/esco/` i ne ide na git.
- Pipeline sam pokrenuo sa pravim ESCO-om na primeru. Zapažanja:
  - Tehnika `recnik` nalazi manje veština (11 umesto 16 u oglasima), jer ESCO ne zapisuje veštine istim rečima kao oglasi.
  - **Docker i Spring Boot uopšte ne postoje u ESCO-u**; timski rad i testiranje postoje, ali pod drugim nazivima (npr. „manage teamwork“, „plan software testing“).
  - Ima i pogrešnih pogodaka: „design“ → „think creatively“, „Git“ → „tools for software configuration management“ (preopšte).
  - Zaključak: prosto traženje ESCO naziva u tekstu nije dovoljno, što potvrđuje smernicu da tehniku izvlačenja treba preispitati. Sledeće: LLM ekstrakcija i pravi višejezički embedding model.
- Ispravka u kodu: TF-IDF vektori se čuvaju kao retka (sparse) matrica, jer je pun oblik za ceo ESCO trošio previše memorije.
- Još nije isprobano: višejezički embedding model, LLM, pravi predmeti i oglasi, Ivanin dataset.

### Unos 8 — pravi podaci, Ivanin dataset i moj zlatni skup (04.12.2026)

**Pravi podaci.**
- Predmeti: 5 predmeta smera RA (Programming Languages and Data Structures, Object Oriented Programming, Operating Systems, Algebra, Service Oriented Architectures). Algebra i SOA imaju i nastavne materijale. Fajl `data/predmeti_ra.json`.
- Oglasi: 35 aktivnih oglasa sa HelloWorld.rs, preuzeto 04.12.2026. Fajl `data/oglasi.csv`.
- Pokretanje `helloworld35` (rečnik, TF-IDF, Put A, V3): prošlo od početka do kraja.

**Ispravke tehnike `recnik`.**
- Korak 2 je na pravim podacima trajao oko 15 minuta, jer se tekst pretraživao posebno za svaki od 99.623 ESCO naziva i sinonima. Sada se tekst prolazi jednom, a ceo pipeline traje oko 18 sekundi. Na 6 oglasa sam proverio da je rezultat isti kao pre.
- Rečnik je hvatao kratke nazive kao veštine („it“, „re“, „pr“, „rt“). ESCO ih je zatim mapirao u besmislice („rt“ → *radiotherapy*, „pr“ → *public relations*). Sada se nazivi kraći od 4 znaka ne traže, osim spiska pravih tehnologija (`c#`, `sql`, `git`, `php`...), a uvedene su i zabranjene obične reči („lead“, „call“, „plan“...).
- Efekat na `helloworld35`: veštine iz predmeta 107 → 79, iz oglasa 478 → 357, prosečno poklapanje oglas → smer 53% → 48%, jaz 111 → 103, kandidati za zastareo sadržaj 38 → 33.
- Ostaje problem višeznačnih reči (npr. „invocation“ → *prayer*, „persist“ → *show determination*) i srpskih opisa predmeta: Operating Systems dobija samo 1 veštinu, jer rečnik traži engleske ESCO nazive.

**Ivanin dataset (pregledan).**
- Predmet ESI128 (Uvod u baze podataka, FTN) i 20 oglasa sa Infostuda.
- `izdvajanje.csv`: 325 kompetencija (nastavni list 18, materijali 63, oglasi 244), svaka sa ESCO URI-jem gde postoji (ESCO v1.2.1).
- `uparivanje.csv`: 244 reda sa odnosom prema ESI128: `pokriveno`, `djelimicno`, `preduslov`, `nije_pokriveno`. Podela: razvoj (6 oglasa, 71 red) i test (14 oglasa, 173 reda).
- Provera: svi URI-ji postoje u ESCO v1.2.1, nema duplikata, citati iz oglasa su doslovni.
- Dogovor: skup jednog je neviđen test za sistem drugog; ne razmenjujemo promptove ni izlaze sistema pre merenja.
- Zaključak: odnos se ne svodi na da/ne. `djelimicno` i `preduslov` su posebne kategorije, a poređenje ide po ESCO URI-ju, ne po nazivu.

**Moj zlatni skup za Ivanu.**
- Predmet: Service Oriented Architectures (E2E40N), nastavni list i materijali (17 predavanja, 28 fajlova vežbi).
- Oglasi: 20 od 35, birani srazmerno po vrsti posla, slučajno, sa semenom 0 (ne po rezultatima sistema). Podela: 6 razvoj, 14 test.
- Isti format i uputstvo kao Ivanin skup: 49 kompetencija predmeta, 333 kompetencije iz oglasa, 333 reda uparivanja.
- Nacrt je napravio LLM (Claude). Pregledao sam oba fajla i promenio odnos u 5 redova.
- Ograničenje: predmet E2E40N nisam slušao, pa je pokrivenost procenjena samo iz nastavnog lista i materijala. Sve to piše u `PROCITAJ_ME.md` uz skup.
- Paket: `data_set_goran.zip`.

**Prvo merenje na mom zlatnom skupu** (pokretanje `soa_zlatni`: rečnik, TF-IDF, Put A, V3). Poređenje po ESCO URI-ju:

| | Odziv | Preciznost |
|---|---|---|
| Predmet SOA | 62% | 14% |
| Oglasi, razvoj | 38% | 35% |
| Oglasi, test | 30% | 42% |

- Uparivanje, deo test: od 19 kompetencija koje SOA pokriva, sistem je 17 propustio već u izdvajanju (Go, Docker, REST, mikroservisi, observability). Od 129 koje SOA ne pokriva, za 16 je rekao „pokriveno“ (Python, English, Java, C++ se usput pominju u materijalima).
- Zaključak: najveći problem je izdvajanje. Rečnik ne nalazi tehnologije kojih nema u ESCO-u, a usputno pominjanje u materijalima računa kao gradivo.
- Napomena: ovo nije neviđen test mog sistema (skup je pravljen uz pogled na izlaz sistema, a nacrt je pravio LLM). Služi za razvoj; tokom podešavanja gledam samo deo razvoj.

**Novi fajlovi.**
- `config_soa.yaml`: isto kao `config.yaml`, samo SOA i 20 oglasa iz zlatnog skupa.
- `istrazivanje/pripremi_zlatni_skup.py`: bira oglase i pravi radne fajlove za označavanje.
- `istrazivanje/evaluacija_zlatni.py`: merenje po ESCO URI-ju, sa sva 4 odnosa. Isti kod služi i za Ivanin skup.
- Stara pokretanja na izmišljenim podacima premeštena su u `rezultati_arhiva/`.

**Odluka:** za sada ne koristim plaćeni LLM API.

**Sledeći korak:**
- Poboljšati izdvajanje bez LLM-a: dopunski rečnik tehnologija i srpskih izraza povezanih sa ESCO pojmovima, prag pojavljivanja za materijale i višejezički embedding model. Merim samo na delu razvoj.
- Izmeriti sistem na Ivaninom skupu (ESI128).

### Unos 9 — sređen dnevnik (04.12.2026)

- Opšti delovi dnevnika usklađeni sa stanjem posle Unosa 8: broj predmeta i oglasa (odeljci 0, 0.2, korak 1), korak 6 (zlatni skupovi, poređenje po ESCO URI-ju, 4 odnosa, razvoj/test), dijagram i moduli (3.2, 3.4), struktura repozitorijuma (3.5), LLM (3.6), otvorena pitanja (4) i sledeći koraci (6).
- Unosi 1–8 su ostali kakvi su bili, kao zapis toga šta se kada radilo.

### Unos 10 — eksperiment V0–V3 na zlatnom skupu i ispravka curenja (06.12.2026)

**Ispravka: curenje test podataka.**
- Listu reči koje rečnik preskače (`ZABRANJENI` u `engine/ekstrakcija.py`) pravio sam gledajući izlaz sistema. Proverio sam gde se svaka reč javlja: „absorb“, „crafting“ i „purchase“ javljaju se **samo u test oglasima**, pa bi njihovo filtriranje značilo podešavanje sistema na test skupu. Izbacio sam ih.
- Novo pravilo (zapisano u kodu): reč sme na listu samo ako je lažni pogodak viđen van test dela (deo razvoj, oglasi van zlatnog skupa, predmeti koji nisu SOA).
- Efekat je mali: preciznost izdvajanja na test oglasima 42% → 41%. Ranije merenje nije bilo bitno ulepšano, ali je sada metodološki čisto.

**Eksperiment V0–V3 × Put A/B na test delu zlatnog skupa** (`istrazivanje/eksperimenti_zlatni.py`, rečnik, TF-IDF). Tabela: `rezultati_objavljeni/eksperimenti_zlatni_2026-12-06.csv`.

| Nivo predmeta | Predmet: odziv / preciznost | Uparivanje (test): tačno pokriveno / lažno pokriveno / propušteno |
|---|---|---|
| V0 (naziv + opis) | 23% / 50% | 0 / 0 / 55 |
| V1 (+ ishodi) | 23% / 50% | 0 / 0 / 55 |
| V2 (+ sadržaj) | 23% / 33% | 0 / 0 / 55 |
| V3 (+ materijali) | 62% / 14% | Put A: 8 / 16 / 47; Put B: 10 / 16 / 45 |

- „Tačno pokriveno“ znači da zlatni skup kaže `pokriveno`, `djelimicno` ili `preduslov`, a sistem kaže pokriveno. „Propušteno“ znači da zlatni skup kaže da predmet ima veze sa veštinom, a sistem kaže da nema ili veštinu nije ni izvukao.
- Izdvajanje iz oglasa (test deo) je isto u svim redovima: odziv 30%, preciznost 41%. Ne zavisi od nivoa predmeta.

**Šta to znači.**
- Samo iz nastavnog lista (V0–V2) sistem ne prepoznaje **nijednu** veštinu iz oglasa kao pokrivenu. Tek sa materijalima (V3) predmet počinje da se poklapa sa oglasima. To je prvi odgovor na istraživačko pitanje: **za SOA najviše pomažu nastavni materijali**. Nastavni list opisuje XML/SOAP, a materijali pokazuju Go, Docker i mikroservise.
- Cena je preciznost: iz materijala rečnik izvuče i usputna pominjanja (preciznost na strani predmeta 14%), pa sistem 16 puta kaže „pokriveno“ kada nije.
- Najveći problem je izdvajanje, ne poređenje: 129 od 184 reda u test delu sistem uopšte nije izvukao iz oglasa.
- Put B je na V3 za nijansu bolji od Puta A (10 prema 8 tačno pokrivenih). Razlika je premala da bi se tumačila na 14 oglasa.

**Ograničenja.**
- Zlatni skup je napravio LLM, a pregledao sam ga ja, bez iskustva sa predmetom (Unos 8).
- Za predmet postoji samo 49 zlatnih redova na oko 300.000 karaktera materijala, pa je deo „pogrešnih“ veština predmeta verovatno ispravan, a nedostaje u zlatnom skupu.
- 14 test oglasa je mali uzorak.

**Ostalo.**
- Zlatni skup (`data_set_goran.zip`) poslat Ivani 06.12.2026. Pre slanja proverio sam programom: svi ESCO URI-ji postoje, svi citati su doslovno u tekstovima, svi fajlovi iz `izvor_fajl` postoje, nema imejlova ni telefona. Predložio sam proveru saglasnosti na 3–5 oglasa.
- `engine/embedding.py` vraćen na verziju sa retkom (sparse) matricom; jedno merenje sada traje oko 15 sekundi.
- U `engine/ekstrakcija.py` LLM ekstrakcija sada deli dugačak tekst na delove (materijali imaju i preko 300.000 karaktera).

**Sledeći korak:** bolje izdvajanje (dopunski rečnik tehnologija kojih nema u ESCO-u i prag pojavljivanja za materijale) i višejezički embedding model, podešavano samo na delu razvoj mog zlatnog skupa.

**Odluka:** Ivanin skup ostavljam za kraj. Prvo završavam svoj sistem, pa ga na njenom skupu merim jednom, sa unapred izabranim podešavanjima, kao pravi neviđeni test.

<!--
Šablon za nove unose:

### Unos N — kratak naslov (DD.MM.GGGG)

- Šta sam uradio:
- Šta sam dobio (brojevi, fajlovi):
- Problem / šta nije radilo:
- Sledeći korak:
-->

---

## 6. Sledeći koraci

Prioritet je **bolje izdvajanje veština** na mom zlatnom skupu (Unos 10). Merenje na Ivaninom skupu radim **na kraju**, jednom, kada je moj sistem gotov.

| # | Šta radim | Rezultat | Status |
|---|---|---|---|
| 1 | Predmeti RA: knjiga predmeta + nastavni materijali | `data/predmeti_ra.json` (5 predmeta, materijali za Algebru i SOA) | urađeno; materijali za ostale predmete fale |
| 2 | Pregled Ivaninog dataseta | format i sadržaj poznati (Unos 8) | urađeno |
| 3 | ESCO (v1.2.1, CSV, engleski; hrvatski kasnije) | `data/esco/skills_en.csv` | urađeno |
| 4 | Prikupljanje oglasa | 35 oglasa sa HelloWorld.rs u `data/oglasi.csv` | delimično (cilj ~200; zapisati uslove korišćenja) |
| 5 | Pipeline od početka do kraja, generički | radi na pravim podacima (`helloworld35`) | urađeno |
| 6 | Rezultati kao dataset (oglasi, predmeti, veštine, poklapanja) | `rezultati/<naziv_pokretanja>/` | urađeno |
| 7 | Moj zlatni skup za Ivanu (SOA + 20 oglasa) | `zlatni_skup_SOA/`, `data_set_goran.zip` | urađeno; poslato Ivani 06.12.2026 |
| 8 | Evaluacija po ESCO URI-ju u Ivaninom formatu | `istrazivanje/evaluacija_zlatni.py`, prvo merenje (Unos 8) | urađeno |
| 9 | Bolje izdvajanje bez LLM-a: dopunski rečnik tehnologija i srpskih izraza, prag pojavljivanja za materijale | veći odziv i preciznost na delu `razvoj` | sledeće |
| 10 | Izbor embedding modela (30–50 parova, 3 modela) | izabran višejezički model | nije počelo |
| 11 | Merenje na Ivaninom skupu (ESI128): uvoz njenih tekstova, jedno pokretanje sa unapred izabranim podešavanjima | rezultat na neviđenom testu | na kraju, kada je sistem gotov |
| 12 | Eksperimenti V0–V3 i Put A / Put B na zlatnom skupu SOA | `istrazivanje/eksperimenti_zlatni.py`, rezultat u Unosu 10 | urađeno za SOA; ponoviti posle boljeg izdvajanja i na Ivaninom skupu |
| 13 | Prototip aplikacije: smer → oglasi i oglas → smer | `aplikacija.py` (Streamlit) | prva verzija radi |

---

## 7. Glavna literatura

- Turaev, S., John, M., Awad, M., Zaki, N., & Shuaib, K. (2026). *An NLP-driven framework for curriculum-labor market alignment.* arXiv:2606.01982 (preprint).
- Pelucchi, M. i sar. (2026). *Bridging skills demand and vocational qualifications* (konferencijska prezentacija, Lightcast).
- Patterson, A. (2026). *UpSkill-Scanner.* Issues in Information Systems, 27(2), 79–94.
- Senger, E. i sar. (2024). *Deep learning-based computational job market analysis.* NLP4HR 2024.
- Andonovikj, V., & Boškoski, P. (2024). *Extracting competencies from job adverts and academic syllabi.* ERK 2024.

Pun spisak: `Projekat11.docx`, odeljak 6.
