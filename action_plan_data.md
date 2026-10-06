# Action plan: statistični model za napoved zmagovalca ameriških predsedniških volitev

## Raziskovalno vprašanje

**V kolikšni meri lahko napovemo zmagovalca ameriških predsedniških volitev po zveznih državah ali okrožjih na podlagi zgodovinskih rezultatov, demografije, ekonomskih kazalcev, anket in financiranja kampanj?**

---

## 1. Opredelitev raziskovalnega problema

Cilj raziskave je napovedati **zmagovalca predsedniških volitev v ZDA** na dveh možnih ravneh:

1. **state-level model**: napoved zmagovalca po zveznih državah,
2. **county-level model**: napoved zmagovalca po okrožjih.

Glavna ciljna spremenljivka bo:

```text
winner = Democrat / Republican
```

Dodatno je smiselno modelirati tudi:

```text
dem_vote_share
rep_vote_share
two_party_dem_share
dem_margin = dem_share - rep_share
turnout
```

Za osnovni vir volilnih rezultatov uporabi **MIT Election Data and Science Lab**, posebej zbirko *County Presidential Election Returns 2000–2024*, ki vsebuje okrožne predsedniške rezultate od leta 2000 do 2024. MEDSL ima tudi državno raven za predsedniške volitve 1976–2020 in novejše precinct-level podatke za 2024.

Vir: <https://electionlab.mit.edu/data>

---

## 2. Zbiranje podatkov

### 2.1 Volilni rezultati

**Glavni vir: MIT Election Data and Science Lab / Harvard Dataverse**

| Raven | Vir | Namen |
|---|---|---|
| State-level | MEDSL U.S. President 1976–2020 | daljša zgodovinska časovna vrsta |
| County-level | MEDSL County Presidential Election Returns 2000–2024 | glavna ciljna spremenljivka za okrožja |
| Precinct-level | MEDSL / VEST precinct podatki | napredna razširitev, če greš pod raven okrožij |

MEDSL je primeren kot primarni vir, ker je namenjen raziskavam volitev in združuje standardizirane podatkovne zbirke za različne ravni ameriških volitev.

Vira:

- <https://electionlab.mit.edu/data>
- <https://www.electproject.org/election-data>

Za naprednejši precinct-level del lahko uporabiš tudi **VEST / U.S. Elections Project**, ki vsebuje povezave do podatkov o precinct mejah in statewide election results. Članek v *Scientific Data* poudarja, da so precinct-level podatki redki in metodološko zahtevni, ker so ameriške volitve decentralizirane in jih poročajo posamezne zvezne države.

Vir:

- <https://www.nature.com/articles/s41597-022-01745-0>

---

### 2.2 Demografski podatki

**Glavni vir: U.S. Census Bureau — American Community Survey 5-Year**

| Spremenljivka | Primer |
|---|---|
| izobrazba | % college degree |
| dohodek | median household income |
| rasa / etnična sestava | % White, % Black, % Hispanic, % Asian |
| starost | median age, % 65+ |
| urbanost | gostota prebivalstva, metro status |
| revščina | poverty rate |
| zaposlitvena struktura | employment by industry |

ACS 5-year podatki so posebej uporabni, ker so dostopni za države, okrožja, kraje, trakte in block groups. Vsebujejo socialne, ekonomske, stanovanjske in demografske značilnosti.

Praktično:

```text
source: Census ACS 5-Year API
join key: state FIPS + county FIPS
granularity: county / state
years: 2009–2024
```

Pri county-level modelu uporabi ACS 5-year podatke, ki so znani **pred volilnim dnem**, da se izogneš *data leakage*. Za volitve 2024 na primer ne uporabljaj podatkov, ki realno niso bili znani pred volitvami, če model simulira napoved pred volitvami.

Vir:

- <https://www.census.gov/data/developers/data-sets/acs-5year.html>

---

### 2.3 Geografski podatki in FIPS kode

**Glavni vir: U.S. Census TIGER/Line Shapefiles**

| Podatek | Namen |
|---|---|
| state FIPS | povezovanje držav |
| county FIPS | povezovanje okrožij |
| geometrija okrožij | zemljevidi in prostorska analiza |
| boundary files | preverjanje sprememb meja |

TIGER/Line shapefiles ne vsebujejo demografskih podatkov, vsebujejo pa geografske kode, ki jih lahko povežeš s Census demografskimi podatki.

To bo pomembno pri:

```text
data cleaning
county matching
map visualization
spatial validation
regional grouping
```

Vir:

- <https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html>

---

### 2.4 Urbanost in ruralnost

**Glavni vir: USDA ERS Rural-Urban Continuum Codes**

| Spremenljivka | Namen |
|---|---|
| RUCC code | stopnja ruralnosti / urbanosti |
| metro / nonmetro | razlika med mestnimi in podeželskimi okrožji |
| adjacency to metro | vpliv bližine urbanih centrov |

USDA-jevi Rural-Urban Continuum Codes razvrščajo ameriška okrožja v devet kategorij glede na metro status, velikost populacije in stopnjo urbanizacije.

To je zelo uporabna spremenljivka za ameriške volitve, ker je urban-rural razcep eden najmočnejših političnih vzorcev.

Vir:

- <https://www.ers.usda.gov/data-products/rural-urban-continuum-codes>

---

### 2.5 Ekonomski kazalci

#### Vir A: BLS Local Area Unemployment Statistics

| Spremenljivka | Namen |
|---|---|
| unemployment rate | lokalno gospodarsko stanje |
| labor force | velikost delovne sile |
| employment | zaposlenost |
| unemployment | število brezposelnih |

BLS LAUS program proizvaja mesečne in letne podatke o zaposlenosti, brezposelnosti in delovni sili za Census regije, države, okrožja, metropolitanska območja in številna mesta.

Vir:

- <https://www.bls.gov/lau/>

#### Vir B: BEA Regional GDP & Personal Income

| Spremenljivka | Namen |
|---|---|
| GDP by county/state | lokalna gospodarska moč |
| personal income | dohodek prebivalstva |
| per-capita income | standardiziran dohodek |
| growth rate | gospodarska sprememba pred volitvami |

BEA regionalni podatki vključujejo GDP in osebni dohodek po državah, okrožjih in metropolitanskih območjih.

Vir:

- <https://www.bea.gov/itable/regional-gdp-and-personal-income>

#### Vir C: FRED / St. Louis Fed

| Spremenljivka | Namen |
|---|---|
| inflation | nacionalno makro okolje |
| interest rates | makroekonomski kontekst |
| national unemployment | nacionalno stanje gospodarstva |
| GDP growth | splošna gospodarska dinamika |

FRED vsebuje veliko ekonomskih časovnih vrst in ima API za programski dostop do podatkov.

Vir:

- <https://fred.stlouisfed.org/>

---

### 2.6 Ankete

**Glavni vir: FiveThirtyEight polling data**

| Spremenljivka | Namen |
|---|---|
| state poll margin | neposreden signal za napoved |
| national poll margin | nacionalni politični trend |
| poll average | stabilnejši signal od posameznih anket |
| polling error | ocena negotovosti |
| days_to_election | časovna utež ankete |

FiveThirtyEight objavlja trenutne in zgodovinske datoteke za presidential general election polls, polling averages, approval polls in druge tipe anket.

V modelu naredi več različic:

```text
poll_margin_7d
poll_margin_14d
poll_margin_30d
poll_margin_60d
last_poll_margin
weighted_poll_average
poll_count
poll_recency
```

Pomembno: ankete uporabi samo do izbranega presečnega datuma, na primer:

```text
T-60 days
T-30 days
T-14 days
T-7 days
T-1 day
```

Tako lahko v članku pokažeš, kako se natančnost modela izboljšuje, ko se približuje volilni dan.

Vir:

- <https://github.com/fivethirtyeight/data/blob/master/polls/README.md>

---

### 2.7 Financiranje kampanj

**Glavni vir: Federal Election Commission — FEC**

| Spremenljivka | Namen |
|---|---|
| candidate receipts | zbrani denar kandidata |
| disbursements | poraba kampanje |
| individual contributions | donacije posameznikov |
| committee spending | poraba odborov |
| independent expenditures | zunanja poraba |
| contribution geography | donacije po državah / ZIP |

FEC je uradni vir za ameriške zvezne *campaign finance* podatke. FEC API omogoča iskanje po kandidatih, odborih in financiranju kampanj, podatki pa so vezani na uradne obrazce in se redno posodabljajo.

Kot dodatni vir lahko uporabiš **OpenSecrets / FollowTheMoney**, predvsem za primerjalno preverjanje ali širši kontekst, vendar naj bo FEC primarni vir za reproducibilen znanstveni model.

Vira:

- <https://api.open.fec.gov/developers/>
- <https://www.followthemoney.org/our-data/apis/documentation/>

---

## 3. Gradnja master dataseta

Ustvari enoten panel:

```text
unit_id = state_fips ali county_fips
year = election_year
target = winner / dem_margin / two_party_dem_share
features = demographics + economy + polls + campaign finance + lagged election results
```

Primer strukture:

| year | state_fips | county_fips | dem_share | rep_share | winner | median_income | unemployment | college_pct | rural_code | poll_margin | dem_funding | rep_funding |
|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|

Ključna pravila:

1. Vse združuj prek FIPS kod.
2. Vse spremenljivke časovno zamakni, da model ne vidi prihodnosti.
3. Za vsake volitve shrani snapshot podatkov, ki bi bil znan pred volilnim dnem.
4. Loči state-level in county-level model, ker imata drugačno kakovost anketnih in finančnih podatkov.

---

## 4. Feature engineering

Iz vseh navedenih virov ustvari naslednje skupine spremenljivk.

### 4.1 Zgodovinski volilni vzorci

Iz MEDSL:

```text
previous_dem_share
previous_rep_share
previous_margin
swing_from_last_election
party_flip_last_election
average_dem_share_last_3_elections
trend_dem_share
```

To bo najmočnejši baseline.

---

### 4.2 Demografija

Iz ACS:

```text
median_income
poverty_rate
college_pct
white_pct
black_pct
hispanic_pct
asian_pct
median_age
population_density
foreign_born_pct
homeownership_rate
```

---

### 4.3 Ekonomija

Iz BLS, BEA in FRED:

```text
county_unemployment_rate
state_unemployment_rate
personal_income_per_capita
gdp_growth
income_growth
national_inflation
national_unemployment
```

Za članek posebej testiraj, ali lokalni ekonomski kazalci izboljšajo model nad zgodovinskimi rezultati.

---

### 4.4 Ankete

Iz FiveThirtyEight:

```text
poll_margin_state
poll_margin_national
poll_average_7d
poll_average_30d
poll_count
poll_recency
polling_error_historical
```

Pri county-level modelu ankete najverjetneje ne bodo neposredno dostopne na ravni okrožij, zato jih prenesi iz state-level ravni na vsa okrožja v isti državi.

---

### 4.5 Financiranje kampanj

Iz FEC:

```text
dem_receipts_state
rep_receipts_state
dem_spending_state
rep_spending_state
dem_independent_expenditures
rep_independent_expenditures
funding_margin
log_dem_funding
log_rep_funding
funding_per_capita
```

Pri individualnih donacijah lahko poskusiš geografsko razporeditev po državi ali ZIP kodi, vendar za prvo verzijo modela raje uporabi state-level agregate.

---

### 4.6 Urbanost / ruralnost

Iz USDA RUCC in Census TIGER:

```text
rural_urban_code
metro_dummy
population_density
region
division
neighboring_state_margin
```

---

## 5. Modeliranje

Naredi modele po stopnjah, da bo članek metodološko jasen.

### Model 1: baseline model

Uporabi samo prejšnji rezultat:

```text
winner_t ~ previous_margin
```

Namen: pokažeš, koliko lahko napovemo samo iz zgodovine.

---

### Model 2: demografski model

```text
winner_t ~ previous_margin + ACS variables + RUCC
```

Namen: preveriš, ali demografija izboljša baseline.

---

### Model 3: ekonomski model

```text
winner_t ~ previous_margin + demographics + unemployment + income + GDP
```

Namen: preveriš vpliv gospodarstva.

---

### Model 4: polling model

```text
winner_t ~ previous_margin + demographics + economy + poll_margin
```

Namen: preveriš, koliko ankete izboljšajo napoved.

---

### Model 5: campaign finance model

```text
winner_t ~ previous_margin + demographics + economy + polls + campaign_finance
```

Namen: preveriš, ali financiranje kampanj doda napovedno vrednost.

---

### Model 6: ensemble / final model

Primerjaj več algoritmov:

```text
logistic regression
elastic net
random forest
gradient boosting
XGBoost / LightGBM
Bayesian hierarchical model
```

Za znanstveni članek bo najbolj prepričljivo, če imaš:

1. preprost interpretabilen model, na primer logistic regression,
2. naprednejši predictive model, na primer gradient boosting,
3. hierarhični model, če želiš resnejši statistični pristop.

---

## 6. Validacija

Ne uporabljaj naključnega train-test splita, ker gre za časovne podatke. Uporabi časovno validacijo:

```text
train: 2000–2012
test: 2016

train: 2000–2016
test: 2020

train: 2000–2020
test: 2024
```

Za state-level model lahko uporabiš daljšo zgodovino, za county-level pa MEDSL county podatke 2000–2024.

Metrike:

```text
accuracy
balanced accuracy
Brier score
log loss
AUC
calibration curve
state winner accuracy
county winner accuracy
electoral college accuracy
```

Za članek je zelo pomemben **Brier score**, ker meri kakovost probabilističnih napovedi, ne samo pravilnega zmagovalca.

---

## 7. Analiza pomembnosti virov

V članku naredi *ablation study*:

| Model | Viri | Namen |
|---|---|---|
| A | samo zgodovina | baseline |
| B | zgodovina + ACS | vpliv demografije |
| C | B + BLS/BEA/FRED | vpliv ekonomije |
| D | C + FiveThirtyEight | vpliv anket |
| E | D + FEC | vpliv financiranja |
| F | vsi viri + ensemble | končni model |

To neposredno odgovori na raziskovalno vprašanje:

**Koliko vsak podatkovni sklop prispeva k napovedi zmagovalca?**

---

## 8. Reproducibilna struktura projekta

Predlagana mapa projekta:

```text
election-prediction-model/
│
├── data/
│   ├── raw/
│   │   ├── medsl/
│   │   ├── census_acs/
│   │   ├── bls_laus/
│   │   ├── bea/
│   │   ├── fred/
│   │   ├── fivethirtyeight/
│   │   └── fec/
│   │
│   ├── interim/
│   └── processed/
│
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_cleaning_and_merging.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   ├── 04_baseline_models.ipynb
│   ├── 05_final_models.ipynb
│   └── 06_results_for_paper.ipynb
│
├── src/
│   ├── collect/
│   │   ├── get_medsl.py
│   │   ├── get_acs.py
│   │   ├── get_bls.py
│   │   ├── get_bea.py
│   │   ├── get_fred.py
│   │   ├── get_polls.py
│   │   └── get_fec.py
│   │
│   ├── features/
│   ├── models/
│   ├── evaluation/
│   └── visualization/
│
├── paper/
│   ├── manuscript.qmd
│   ├── references.bib
│   └── figures/
│
├── requirements.txt
├── README.md
└── data_sources.yaml
```

---

## 9. `data_sources.yaml`

Dodaj še datoteko, ki dokumentira vse vire:

```yaml
election_results:
  primary:
    name: "MIT Election Data and Science Lab"
    datasets:
      - "County Presidential Election Returns 2000-2024"
      - "U.S. President 1976-2020"
      - "U.S. President Precinct-Level Returns 2024"
    unit: ["state", "county", "precinct"]
    purpose: "target variable and historical vote features"

demographics:
  primary:
    name: "U.S. Census ACS 5-Year"
    years: "2009-2024"
    unit: ["state", "county", "tract"]
    purpose: "demographic, social, economic and housing predictors"

geography:
  primary:
    name: "Census TIGER/Line Shapefiles"
    purpose: "FIPS matching, county boundaries, maps"

rural_urban:
  primary:
    name: "USDA ERS Rural-Urban Continuum Codes"
    purpose: "urban-rural county classification"

economy:
  sources:
    - name: "BLS LAUS"
      purpose: "unemployment, employment, labor force"
    - name: "BEA Regional GDP and Personal Income"
      purpose: "GDP, personal income, income growth"
    - name: "FRED / St. Louis Fed"
      purpose: "national macroeconomic indicators"

polling:
  primary:
    name: "FiveThirtyEight polling data"
    purpose: "state and national polls, polling averages, approval polls"

campaign_finance:
  primary:
    name: "Federal Election Commission"
    purpose: "candidate receipts, spending, committees, independent expenditures"
  secondary:
    name: "OpenSecrets / FollowTheMoney"
    purpose: "contextual and comparison source"
```

---

## 10. Končni rezultat projekta

Na koncu moraš imeti tri glavne izhode:

1. **Python model**, ki zna napovedati zmagovalca po državi ali okrožju.
2. **Reproducibilen podatkovni pipeline**, ki združi MEDSL, ACS, BLS, BEA, FRED, FiveThirtyEight in FEC.
3. **Znanstveni članek**, v katerem pokažeš:
   - kateri viri imajo največjo napovedno moč,
   - ali ankete izboljšajo zgodovinsko-demografski model,
   - ali financiranje kampanj doda kaj uporabnega,
   - kako dobro model napove volitve 2016, 2020 in 2024,
   - ali je model boljši na state-level ali county-level ravni.

Najbolj smiselna prva verzija modela je:

```text
county-level model:
MEDSL + ACS + USDA RUCC + BLS + BEA

state-level model:
MEDSL + ACS + BLS + BEA + FRED + FiveThirtyEight + FEC
```

To ti da dobro ravnotežje: county model bo imel veliko opazovanj, state model pa bo lahko bolje uporabil ankete in financiranje kampanj.

---

## 11. Povzetek uporabljenih virov

| Skupina podatkov | Primarni vir | Link |
|---|---|---|
| Volilni rezultati | MIT Election Data and Science Lab | <https://electionlab.mit.edu/data> |
| Precinct podatki | VEST / U.S. Elections Project | <https://www.electproject.org/election-data> |
| Metodološko ozadje precinct podatkov | Scientific Data članek | <https://www.nature.com/articles/s41597-022-01745-0> |
| Demografija | U.S. Census ACS 5-Year | <https://www.census.gov/data/developers/data-sets/acs-5year.html> |
| Geografija in FIPS | Census TIGER/Line | <https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html> |
| Urbanost/ruralnost | USDA ERS RUCC | <https://www.ers.usda.gov/data-products/rural-urban-continuum-codes> |
| Brezposelnost | BLS LAUS | <https://www.bls.gov/lau/> |
| GDP in osebni dohodek | BEA Regional GDP and Personal Income | <https://www.bea.gov/itable/regional-gdp-and-personal-income> |
| Makroekonomija | FRED / St. Louis Fed | <https://fred.stlouisfed.org/> |
| Ankete | FiveThirtyEight polling data | <https://github.com/fivethirtyeight/data/blob/master/polls/README.md> |
| Financiranje kampanj | FEC API | <https://api.open.fec.gov/developers/> |
| Dodatni vir financiranja | OpenSecrets / FollowTheMoney | <https://www.followthemoney.org/our-data/apis/documentation/> |
