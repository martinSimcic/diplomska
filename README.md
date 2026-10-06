# Volilne projekcije ZDA 2026 in 2028

Reproducibilni raziskovalni projekt s tremi ločenimi empirično Bayesovimi hierarhičnimi modeli: **House 2026**, **Senate 2026** in **predsedniške volitve 2028**. Vsebuje časovno urejeno zgodovinsko validacijo, lokalni interaktivni prikaz pogojev za zmago in slovenski raziskovalni članek v LaTeXu.

**Stanje:** delujoča osnovna raziskovalna različica. Privzete številke so zgodovinske projekcije iz podatkov do 2024, brez aktualnih anket. Niso dokončane aktualne kandidatne napovedi. Meje 2026, kandidatni učinki, zahtevnejša volilna pravila ter empirično ocenjeni demografski scenariji zahtevajo nadgradnjo. Podrobno stanje in pogoji za objavo so v [raziskovalnem protokolu](docs/research_protocol.md).

## Zagon

PowerShell iz korena projekta; potrebujete Python 3.11 ali novejši:

```powershell
uv venv .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
.venv/Scripts/python.exe -m src.collect --sources president_history house_history senate_history president_2024 senate_2024 fec_2020 fec_2022 clerk_2024
.venv/Scripts/python.exe -m src.data
.venv/Scripts/python.exe -m src.research --draws 10000 --as-of 2026-10-06
.venv/Scripts/python.exe -m src.paper
.venv/Scripts/python.exe -m src.server --port 8765
```

Odprite **http://127.0.0.1:8765**. Strežnik ustavite s Ctrl+C. Če podatki in rezultati že obstajajo, zadostuje zagon strežnika. Za lokalni zagon v Codexovem okolju je na voljo tudi `start_dashboard.ps1`.

Vir dela je `paper/manuscript.tex`; odprite ga v vgrajenem urejevalniku LaTeX. Uporablja postavitev diplomskega dela UL FRI po priloženem vzorcu, s poglavji, kazalom, seznamom kratic ter slovenskim in angleškim povzetkom. Postavitev in podatki naslovnice so v `src/thesis_layout.py`; pred oddajo dopolnite avtorja, mentorja, študijski program, uradno temo in besedilo o licenci. Vse tabele so vstavljene neposredno iz izhodnih datotek. Vir je samostojen in ne potrebuje zunanjih slik ali BibTeX datotek. Prvotne raziskovalne beležke ostajajo ohranjene.

## Pogoji za zmago

- Lokalna verjetnost zmage in napovedni interval razlike D minus R.
- Porazdelitev mandatov oziroma elektorskih glasov in verjetnost večine.
- Minimalne kombinacije največ 12 tesnih enot, ob jasno navedenih fiksnih izidih ostalih enot.
- Pogojne verjetnosti po izbiri lokalnih zmagovalcev; redki dogodki z manj kot 500 ohranjenimi simulacijami se ne ocenijo.
- Enoten premik podpore za večino in njegova porazdelitev.
- Računovodski scenariji skupinske udeležbe, podpore ter pragov za posamezno skupino, na podlagi vaših vhodov.

Imeni kandidatov v vmesniku sta oznaki hipotetičnega soočenja; model iz imen ne sklepa o podpori. Premiki podpore in udeležbe niso ocenjeni vzročni učinki političnih ukrepov.

## Podatki in izhodi

Primarni javni viri: MIT/MEDSL, FEC, U.S. House Clerk ter potrjeni dokumenti Maine in Nebraska. Datoteke in njihove SHA-256 vrednosti so zabeležene v `data/raw/manifest.json`. Prenosi so eksplicitni; vmesnik ne zbira podatkov v ozadju. Opcijski prenos Maine XLSX trenutno vrača HTTP 403; uporabljeni okrožni podatki prihajajo iz potrjenega elektorskega dokumenta in Nebraska canvass.

`outputs/backtests.csv` vsebuje merila po testnih letih; `backtest_predictions.csv` posamezne napovedi. Vsak urad ima JSON poročilo, CSV vhodov in NPZ simulacij. Natančno uporabljeno okolje je zapisano v `outputs/environment.json`.

Opcijski anketni popravek:

```powershell
.venv/Scripts/python.exe -m src.research --polls data/polls.csv --as-of 2026-10-06
```

Oblika anket, scenarijev in lokalnega API-ja je opisana v [podatkovnih vmesnikih](docs/data_contracts.md). Parametri anketnih napak v tej začetni razširitvi še niso zgodovinsko validirani.

## Preverjanje

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Preizkusi preverjajo elektorsko neodločenost, senatne zadržane sedeže in podpredsedniško predpostavko, skupne šoke, pragove premika, minimalne koalicije, filtriranje pogojev, udeležbo, časovne reze anket in podvojene objave.
