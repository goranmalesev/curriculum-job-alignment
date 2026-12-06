# Zlatni skup: Goran, FTN, predmet E2E40N (Service Oriented Architectures)

## Šta je u paketu
- `1_zlatni_skup/izdvajanje.csv`: kompetencije izdvojene iz nastavnog lista E2E40N, materijala predmeta i 20 oglasa, svaka sa ESCO pojmom (URI) gde postoji.
- `1_zlatni_skup/uparivanje.csv`: za svaku kompetenciju iz oglasa piše da li je predmet E2E40N pokriva (pokriveno / djelimicno / preduslov / nije_pokriveno). Kolona `dio` je `razvoj` ili `test`.
- `1_zlatni_skup/oglasi_izbor.csv`: izabranih 20 oglasa, vrsta posla i podela razvoj/test.
- `3_tekstovi/`: tekstovi koji su označavani.
  - nastavni list (izvor: https://ftn.uns.ac.rs/courses/E2E40N/service-oriented-architectures);
  - tekst materijala (predavanja i vežbe), jedan fajl po predavanju ili vežbi; na njih se odnosi kolona `izvor_fajl`;
  - 20 oglasa sa HelloWorld.rs, sa URL-om i datumom preuzimanja.

## Kako su izabrani oglasi
Od 35 IT oglasa sa HelloWorld.rs (preuzeto 04.12.2026) izabrano je 20, srazmerno po vrsti posla, slučajno, sa semenom 0. Oglasi nisu birani po rezultatima sistema. Podela: 6 oglasa `razvoj`, 14 `test`.

## Uputstvo
Isti format i isto uputstvo kao u tvom `README_zlatni_skup.md` (verzija 2). ESCO verzija **v1.2.1**, pojmovi se porede po URI-ju. Kodne vrednosti (`vjestina`, `djelimicno`, kolona `dio`) su ostavljene kao u tvom formatu, da bi tvoji programi mogli da ih pročitaju.

## Napomene o anotaciji
- **Nacrt oba fajla (izdvajanje i uparivanje) napravio je LLM (Claude), 01.12.2026**, po tvom uputstvu (verzija 2). Citati su automatski provereni (svi su doslovno u tekstu), kao i ESCO URI-ji (svi postoje u v1.2.1).
- Goran je pregledao oba fajla 04.12.2026. U `uparivanje.csv` je promenio odnos u 5 redova; u `izdvajanje.csv` nije menjao redove. Kolona `anotator` je zato `GM`, ali odluke su većinom iz nacrta.
- **Važno ograničenje:** Goran nije slušao predmet E2E40N. Odnos „predmet pokriva / ne pokriva“ procenjen je samo na osnovu nastavnog lista i materijala, a ne na osnovu iskustva sa predmetom. Najpouzdaniji su redovi `nije_pokriveno` za tehnologije koje se u materijalima ne pominju; redove `pokriveno`, `djelimicno` i `preduslov` (89 redova) treba čitati sa više rezerve.
- Pre izrade nacrta viđen je deo izlaza mog sistema na ovim oglasima (pokretanje sa tehnikom „rečnik“: najčešće veštine, jaz i kandidati za zastareo sadržaj).
- Pošto je nacrt napravio LLM, sistemi zasnovani na LLM-u mogu na ovom skupu da dobiju bolji rezultat nego na ljudski označenom skupu. Zato je predlog za saglasnost (3–5 oglasa koje označiš i ti) ovde posebno važan. Ako znaš nekoga ko je slušao E2E40N, bilo bi dobro da on pregleda kolonu `odnos`.

## Važno
- Materijali i oglasi su tuđi tekstovi. Koristi ih samo za merenje i ne objavljuj ih.
- Ne šaljem promptove ni rezultate svog sistema. Prvo izmeri svoj sistem na mom skupu, pa ćemo uporediti.
- 
