# Podatki

- `raw/`: izvirne prenesene datoteke. Vsebinsko jih ne spreminjamo; obdelava naj vedno ustvari novo datoteko.
- `processed/`: očiščeni in pripravljeni podatki, ki jih je mogoče ponovno ustvariti iz izvirnih podatkov.

## Preneseni viri

V `raw/fec/` so uradne datoteke Federal Election Commission:

| Leto | Volitve | Datoteka |
| --- | --- | --- |
| 1998 | Predstavniški dom, zbirni glasovi po strankah | `FederalElections98_1998VotesCastfortheHouse.pdf` |
| 2000 | Predsedniške | `2000presge.xls` |
| 2002 | Predstavniški dom, zbirni glasovi po strankah | `2002fedresults.xls` |
| 2004 | Predsedniške, zbirni glasovi po kandidatih | `2004tables.xls` |
| 2006 | Predstavniški dom, zbirni glasovi po strankah | `tables06.xls` |
| 2008 | Predsedniške, zbirni glasovi po kandidatih | `tables2008.xls` |
| 2010 | Predstavniški dom, zbirni glasovi po strankah | `tables10.xls` |
| 2012 | Predsedniške, zbirni glasovi po kandidatih | `tables2012.xls` |
| 2014 | Kongresne; uporabimo zbirno tabelo predstavniškega doma | `federalelections2014.xls` |
| 2016 | Zvezne; uporabimo predsedniško zbirno tabelo | `federalelections2016.xlsx` |
| 2018 | Kongresne; uporabimo zbirno tabelo predstavniškega doma | `federalelections2018.xlsx` |
| 2020 | Zvezne; uporabimo predsedniško zbirno tabelo | `federalelections2020.xlsx` |
| 2022 | Kongresne; uporabimo zbirno tabelo predstavniškega doma | `federalelections2022.xlsx` |
| 2024 | Predsedniške | `2024presgeresults.xlsx` |

`raw/fec/manifest.json` vsebuje točne URL-je, ponudnika, čas prenosa v UTC, velikost, kontrolne vsote SHA-256 in opombo, da posebna licenca zbirke v preneseni objavi ni navedena. Izvirniki ostanejo nespremenjeni, njihovo avtorstvo pa je ohranjeno. Zbirne objave so dostopne prek [arhiva FEC](https://www.fec.gov/introduction-campaign-finance/election-results-and-voting-information/).

Za 2026 uporabljamo začasni posnetek [Call the Map](https://www.callthemap.com/results/data), ki vključuje podatke državnih volilnih uradov in [civicAPI](https://www.civicapi.org/results/elections/november-3-2026). Posnetek in evidenca s kontrolno vsoto sta v `raw/callthemap/`. Pokritih je 435 sedežev v 50 državah. V FL-10 je bil kandidat izvoljen brez nasprotnika, zato je število glasov v okrajni tabeli prazno. D.C. v tem viru ni zajet. Za predlagano zbirko [Pushbuild na Hugging Face](https://huggingface.co/datasets/pushbuildteam/us-2026-election-results) je bilo na voljo 40 državnih datotek, nekatere z delno pokritostjo.

Izvleček `raw/fec/presidential_1996_state_extract.csv` vsebuje arhivske rezultate za leto 1996 po državah in D.C. Pri napovedi za leto 2000 iz njih izračunamo nadomestni nagib za države z nič zabeleženimi glasovi za D ali R na vmesnih volitvah. Za poznejše cikle uporabimo obstoječe predsedniške podatke FEC. [FEC, volilni izid 1996 po državah](https://www.fec.gov/resources/cms-content/documents/federalelections96.pdf#page=187)

## Zgodovinske nacionalne predsedniške ankete

`raw/polls/national_presidential_poll_extract.csv` vsebuje arhivske meritve podpore glavnima kandidatoma za sedem predsedniških volitev od 2000 do 2024. Vrstice hranijo poročana odstotka, začetek in konec merjenja, datum objave in velikost vzorca, kadar sta razvidna, ter povezavo do vira. Izpis združuje vire z različnimi metodami in zajema del objavljenih anket. [Arhiv RealClearPolitics](https://www.realclearpolling.com/historical-polling-archive) · [Akademski izpis za 2000](https://www.aeaweb.org/conference/2009/retrieve.php?pdfid=424#page=15)

Poglavje 5 notebooka ustvari `processed/historical_national_polls.csv` z zadnjo pravočasno anketo vsakega izvajalca v 14-dnevnem oknu. Pri manjkajočih datumih objave oceni razpoložljivost na naslednji dan po koncu merjenja in označi te vrstice. `outputs/tables/historical_poll_comparison.csv` vsebuje anketno povprečje, dejanski nacionalni delež ter primerjavo anketne reference, M1 in M2.

M1 izhaja iz 50 % in uporabi 10 % odmika nacionalnega anketnega povprečja od te vrednosti. K izhodišču doda osnovne dejavnike, med njimi učinek ponovne kandidature predsednika. Pri oceni tega učinka uporabimo samo predhodne cikle, v katerih je aktualni predsednik kandidiral. M2 napovedi M1 prišteje še nagib države iz vmesnih volitev. [Kandidati po letih, tabela A.1](https://stage.econ.cam.ac.uk/sites/default/files/publication-cwpe-pdfs/cwpe2464.pdf#page=30)

V ponovljenem preizkusu za leto 2012 je iz obdelane tabele izločena anketa CNN/ORC z zaključkom 4. novembra. To je naknadni preizkus občutljivosti. Meritev ostane v arhivskem izvlečku. [Izvorna anketa CNN/ORC](https://i2.cdn.turner.com/cnn/2012/images/11/04/top16.pdf#page=2)

## Obdelane tabele

Tabele ponovno ustvari poglavje 1 v [raziskovalnem notebooku](../JupyterNotebook/raziskovalni_eksperiment.ipynb):

- `election_state_results.csv`: štirinajst zgodovinskih volilnih let s 50 državami in D.C. ter začasni podatki leta 2026 za 50 držav.
- `midterm_state_results.csv`: kongresni del zbirke.
- `presidential_state_results.csv`: predsedniški rezultati za poznejše vrednotenje.
- `midterm_state_lean_descriptive.csv`: opisni nagib glede na nacionalni dvostrankarski delež 50 držav.
- `data_quality_checks.csv`: primerjava prebranih in izvornih vsot.
- `data_availability.csv`: razpoložljivost vhodnih in ciljnih let.
- `midterm_2026_district_results.csv`: glasovi po okrajih, status vira, izvorne povezave in manjkajoči seštevek za FL-10.

Glavni ključ je `year`, `office`, `state`. `dem_votes`, `rep_votes`, `other_votes` in `total_votes` so celoštevilski glasovi. `dem_share_two_party` in `rep_share_two_party` sta deleža med 0 in 1; `dem_margin_pp` je razlika D−R v odstotnih točkah. `relative_lean_pp` je razlika demokratskega deleža države in nacionalnega demokratskega deleža v odstotnih točkah. D.C. tega kazalnika nima. `source_file` in `source_table` omogočata sledenje izvoru vrstice.

`source_blank` pri zbirkah FEC označuje prazno kategorijo v kongresni tabeli. Leta 2026 označuje državo z okrajem brez objavljenega števila glasov. `quality_flags` vsebuje opozorila za pregled. Kongresni seštevki sledijo strankarskim oznakam vira. Pri podatkih leta 2026 se oznake lahko razlikujejo od poznejše klasifikacije FEC, zlasti pri kandidatih na več strankarskih listah in posebnih volilnih pravilih.

Opisni nagib še ni napoved in ni potrjen vhod modela. Posebno obravnavo zahtevajo D.C., Louisiana, prednostno glasovanje, tekme brez obeh glavnih strank in velik delež drugih kandidatov.

Za leto 2018 sta posebej označena Maine (glasovi prve izbire pri prednostnem glasovanju) in Severna Karolina (vključeni nepotrjeni rezultati 9. okraja). Ohranjen je seštevek iz FEC; ločeni rezultati ponovljenih volitev 2019 niso prišteti.

## Politične in gospodarske osnove

Poglavje 2 notebooka pripravi naslednje tabele. Izvirne arhivske datoteke in prepisani izvlečki imajo ločene oznake v `raw/fundamentals/manifest.json`, kjer so zapisani tudi URL-ji in kontrolne vsote.

| Datoteka | Vsebina |
| --- | --- |
| `macro_asof.csv` | Nacionalna medletna rast realnega BDP, medletna inflacija CPI in stopnja brezposelnosti pred volitvami 2000, 2004, 2008, 2012, 2016, 2020 in 2024 ter presek novembra 2026 |
| `macro_history_latest_vintage.csv` | Časovne vrste iz zadnjih različic arhiva Philadelphia Fed za opisno analizo |
| `presidential_approval.csv` | Nacionalne ankete o podpori predsedniku z datumi izvedbe, anketarji in deleži. Datumi javne objave še niso potrjeni. |
| `state_demographics.csv` | Ocene prebivalstva, mediane starosti ter deležev belih nehispanskih prebivalcev in Hispancev za 50 držav in D.C. za leta 1999, 2010 in 2024 |

Za preizkusa 2012 in 2016 notebook uporabi popisne podatke 2010 iz poročil, objavljenih leta 2011. Pri izvozu je kot konservativni datum dostopnosti zapisan konec leta 2011. Za 2020 in 2024 uporabi izvlečke ACS 2019 in 2023, za 2004 in 2008 pa ocene iz leta 1999. Kadar pri meritvi podpore predsedniku manjka datum objave, zgodovinski preizkus uporabi sedemdnevni zamik po koncu merjenja.
