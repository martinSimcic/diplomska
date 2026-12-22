# Začetni katalog podatkovnih virov

Volilne zbirke FEC za leta 1998, 2000, 2002, 2004, 2006, 2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022 in 2024 so v `data/raw/fec/`. Evidenca je v `manifest.json`, opis obdelave pa v `data/README.md` in notebooku.

| Podatki | Vir | Uporaba in preverjanje |
| --- | --- | --- |
| Volilni rezultati | [FEC](https://www.fec.gov/introduction-campaign-finance/election-results-and-voting-information/) | Zbirne tabele po državah so podlaga za vseh sedem zgodovinskih preizkusov. |
| Dodatni arhiv rezultatov | [U.S. House: Election Statistics](https://history.house.gov/Institution/Election-Statistics/) | Uradne objave za dopolnjevanje in preverjanje rezultatov. |
| Rezultati 2026 | [FEC: objavljanje zbirk](https://www.fec.gov/press/resources-journalists/elections/) in državni volilni uradi | Zbirke FEC običajno izidejo poleti naslednje leto. Preveriti dejansko objavo in certificiranost; delnih podatkov ne označiti kot končnih. |
| Začasni rezultati 2026 | [Call the Map](https://www.callthemap.com/results/data) in [civicAPI](https://www.civicapi.org/results/elections/november-3-2026) | Uvožen posnetek rezultatov za 435 sedežev v 50 državah. Izvor in licenca CC BY 4.0 sta navedena v evidenci. [Pushbuild na Hugging Face](https://huggingface.co/datasets/pushbuildteam/us-2026-election-results) ima 40 državnih datotek z neenakomerno pokritostjo. |
| Ankete | [FiveThirtyEight: arhiv](https://github.com/fivethirtyeight/data/blob/master/polls/README.md) | Preveriti delovanje prenosov in pokritost 2000, 2016, 2020 in 2024. Vir prihodnjih anket 2028 še ni izbran. |
| Ocene anketarjev | [FiveThirtyEight: Pollster Ratings](https://github.com/fivethirtyeight/data/blob/master/pollster-ratings/README.md) | Dokumentacija ocen in osnovnih anket. Potrebujemo časovno ustrezne različice ali rekonstrukcijo. |
| Ocene anketarjev | [Silver Bulletin: januar 2026](https://www.natesilver.net/p/pollster-ratings-silver-bulletin) | Opis ocen in povezavi na izdaji 2025 in 2024. Preveriti prenos in pogoje uporabe. Izdaja 2026 ni ustrezen takratni vhod za napoved 2024. |
| Realni BDP | [BEA API](https://apps.bea.gov/api/) | Nacionalne in regionalne zbirke; določiti serije, enote, frekvenco in razpoložljivost ob preseku. |
| Inflacija in brezposelnost | [BLS API](https://www.bls.gov/developers/) | Izbrati CPI in kazalnik brezposelnosti ter preveriti nacionalno/državno pokritost. |
| Zgodovinske ekonomske različice | [ALFRED](https://alfred.stlouisfed.org/) | Objave, dostopne na določen datum; pokritost različic preveriti za vsako serijo. |
| Demografija | [Census API datasets](https://www.census.gov/data/developers/data-sets.html) | ACS 1-year zajema leta od 2005. Za napoved 2000 potrebujemo starejši primerljiv vir, objavljen do preseka. |
| Podpora predsedniku | [American Presidency Project](https://www.presidency.ucsb.edu/statistics/data/presidential-job-approval) | Zgodovinski podatki, prirejeni po Gallupu; preveriti datume, izvoz in pokritost. Aktualni vir za 2028 določiti posebej. |
| Elektorji in delitev | [National Archives](https://www.archives.gov/electoral-college/results) | Uporabimo razdelitve za 2000, 2004, 2008, 2012, 2016, 2020 in 2024. V Mainu in Nebraski upoštevamo tudi okraje. |

## Predlagane obdelane zbirke

- `election_results`: leto, tip volitev, država, okraj, kandidat, stranka, glasovi, status rezultata.
- `polls`: ID ankete in vprašanja, anketar, območje, kandidata, začetek/konec anketiranja, datum objave, vzorec, populacija, metoda in podpora.
- `pollster_ratings`: ID in ime anketarja, ponudnik ocene, datum različice, obdobje podatkov za oceno, izvirna ocena, dokumentirana pretvorba v utež.
- `fundamentals`: kazalnik, območje, obdobje opazovanja, vrednost, enota, datum objave in datum različice.
- `incumbency`: leto, kandidat, stranka, predsednikova stranka in indikator ponovne kandidature.
- `electoral_votes`: leto, enota dodelitve, število elektorjev in pravilo dodelitve.
- `predictions`: model, leto, presečni datum, območje, pričakovani delež, interval, verjetnost zmage in različica izvedbe.
- `evaluation`: model, leto, presečni datum, metrika, rezultat in sprememba glede na prejšnjo stopnjo.

Vsak pridobljeni izvirnik bo imel evidenco URL-ja, datuma pridobitve, pogojev uporabe, različice in kontrolne vsote. Manjkajočih vrednosti ne označujemo kot ničelne podpore. Izvirniki bodo v `data/raw/`, obdelane tabele v `data/processed/`.
