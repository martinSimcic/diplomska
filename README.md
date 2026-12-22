# Statistični model ameriških predsedniških volitev 2028

V eksperimentu preverjamo, v kolikšni meri lahko iz rezultatov vmesnih volitev v predstavniški dom ZDA napovemo izid naslednjih predsedniških volitev. Modele vrednotimo na sedmih predsedniških volitvah od leta 2000 do 2024. Obe izbrani različici M3 nato uporabimo za napoved leta 2028.

- [Končni Jupyter notebook](JupyterNotebook/raziskovalni_eksperiment.ipynb) vsebuje pripravo podatkov, modele, vrednotenje in napoved 2028.
- [Diplomsko delo (PDF)](ThesisPDF/diplomska.pdf) opisuje raziskovalno ozadje, zasnovo in rezultate eksperimenta. [Izvorna datoteka LaTeX](latex/diplomska.tex)
- [Spletna aplikacija](web_app/README.md) prikazuje metode, zgodovinske rezultate in interaktivno napoved za leto 2028.

## Metoda

V vsakem ciklu uporabimo nacionalne predsedniške ankete, dostopne do dneva pred volitvami. Državni nagib je razlika med državno in nacionalno dvostrankarsko razliko D–R na istih volitvah. Politični dejavniki so gospodarski sklop (rast realnega BDP, inflacija in brezposelnost), podpora predsedniku in njegova ponovna kandidatura.

| Model | Vhodni podatki |
|---|---|
| M0 | Nacionalne ankete in politični dejavniki kot kontrolna napoved. |
| M1 | Nacionalne ankete in nagib iz prejšnjih predsedniških volitev. |
| M2 | Nacionalne ankete in nagib iz vmesnih volitev. |
| M3 | Nacionalne ankete, politični dejavniki in kombinacija obeh nagibov. |

Pri M3 preizkusimo 672 kombinacij uteži. Deset kombinacij pravilno napove vseh sedem zmagovalcev. Različico **M3 (zmagovalci)** izberemo med temi desetimi po napaki števila elektorskih glasov. Različico **M3 (napaka)** izberemo po povprečni absolutni napaki (MAE) po državah, glavnem merilu eksperimenta.

## Zgodovinski rezultati

Napako razlike D–R merimo čez 350 izidov, po 50 zveznih držav v sedmih ciklih. Elektorsko napako merimo kot povprečno absolutno razliko med mediano simuliranih in uradno oddanimi elektorskimi glasovi na kandidata. Simulacija vključuje ločeno razdelitev elektorskih glasov po kongresnih okrožjih Maina in Nebraske.

| Model | Pravilno napovedani zmagovalci | MAE po državah (o. t.) | MAE elektorskih glasov na kandidata |
|---|---:|---:|---:|
| M0 | 4/7 | 21,76 | 104,50 |
| M1 | 6/7 | 4,38 | 32,07 |
| M2 | 6/7 | 10,89 | 34,07 |
| M3 (zmagovalci) | **7/7** | 10,07 | 33,50 |
| M3 (napaka) | 6/7 | **4,07** | **25,21** |

M1 in M2 imata enako anketno izhodišče. Manjša napaka M1 kaže, da je bil v teh ciklih nagib iz prejšnjih predsedniških volitev natančnejši od nagiba iz vmesnih volitev. Obe različici M3 sta izbrani in ocenjeni na istih sedmih volitvah, zato njuna rezultata opisujeta ujemanje s tem zgodovinskim vzorcem.

## Napoved za leto 2028

Predsedniški nagib izhaja iz volitev leta 2024, vmesni nagib pa iz začasnega zajema rezultatov leta 2026. Začetna napoved ima podatkovni presek **15. decembra 2026**. Časovno utežena nacionalna anketna razlika je 11,93 odstotne točke v korist demokratov. Obe različici M3 dajeta prednost demokratom, M3 (zmagovalci) z ocenjeno verjetnostjo 70,9 %, M3 (napaka) pa z 83,2 %.

V aplikaciji lahko uporabnik vnese več nacionalnih anket in političnih meritev ter izbere datum preseka. Nacionalne ankete utežimo po datumu konca merjenja s 30-dnevno razpolovno dobo. Za druge kazalnike uporabimo zadnjo dostopno meritev. Simulacija obeh različic M3 upošteva negotovost meritev in sprememb kazalnikov do dneva volitev. Izpis prikaže verjetnosti zmage, mediane elektorskih glasov, napovedni interval in napovedi po državah.

## Zagon

Iz korena projekta v PowerShellu ustvari okolje in namesti odvisnosti.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Za ponovitev eksperimenta odpri končni notebook v JupyterLabu, izberi jedro tega okolja in zaženi **Run All Cells**.

```powershell
.venv\Scripts\python.exe -m jupyterlab JupyterNotebook\raziskovalni_eksperiment.ipynb
```

Za zagon spletne aplikacije uporabi spodnji ukaz in odpri [lokalno aplikacijo na vratih 8061](http://localhost:8061/).

```powershell
.venv\Scripts\python.exe -m web_app.app --port 8061
```

Aplikacija naloži pripravljeni [izvoz rezultatov notebooka](outputs/tables/experiment_web.json). Postopek za ponovni izvoz po spremembah notebooka je opisan v [navodilih za aplikacijo](web_app/README.md).

## Podatki in struktura

| Mapa | Vsebina |
|---|---|
| `data/raw/` | Izvirni podatki FEC, ankete, politični in gospodarski viri ter začasni posnetek vmesnih volitev 2026. |
| `data/processed/` | Pripravljene tabele, ki jih uporabljata notebook in napoved za leto 2028. |
| `JupyterNotebook/` | Končni Jupyter notebook za izvedbo eksperimenta. |
| `src/`, `web_app/` | Koda za pripravo podatkov, izračun napovedi in prikaz v aplikaciji. |
| `outputs/tables/` | Izvožene tabele in podatki za spletni prikaz. |
| `latex/`, `ThesisPDF/` | Izvorna datoteka LaTeX in PDF diplomskega dela. |
| `docs/` | Raziskovalni načrt in pregled virov. |

Notebook uporablja lokalne izvode podatkov in pri uvozu izvirnikov preveri njihove kontrolne vsote. Obseg, izvor in časovne omejitve posameznih zbirk so opisani v [evidenci podatkov](data/README.md).
