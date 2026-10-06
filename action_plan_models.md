# Action plan v3: statistični model za napoved zmagovalca ameriških predsedniških volitev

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

Za naprednejši precinct-level **VEST / U.S. Elections Project**, ki vsebuje povezave do podatkov o precinct mejah in statewide election results. Članek v *Scientific Data* poudarja, da so precinct-level podatki redki in metodološko zahtevni, ker so ameriške volitve decentralizirane in jih poročajo posamezne zvezne države.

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

Pri county-level modelu ACS 5-year podatke, ki so znani **pred volilnim dnem**, da se izognemo *data leakage*. 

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

Kot dodatni vir **OpenSecrets / FollowTheMoney**, predvsem za primerjalno preverjanje ali širši kontekst, vendar naj bo FEC primarni vir za reproducibilen znanstveni model.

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

Iz vseh navedenih virov naslednje skupine spremenljivk.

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

## 5. Podrobnejši načrt statističnih modelov v Pythonu

Modeliranje narejeno postopno. Namen ni dobiti najvišjo natančnost, ampak tudi pokazati, **koliko dodatne napovedne vrednosti prinese vsak vir podatkov**. Zato implementiramo več skupin modelov: od zelo enostavnega baseline modela do naprednejšega ansambla.

Glavna Python orodja:

| Namen | Knjižnice |
|---|---|
| obdelava podatkov | `pandas`, `numpy`, `polars` opcijsko |
| statistično modeliranje | `statsmodels`, `scikit-learn` |
| regularizirani modeli | `scikit-learn` |
| drevesni modeli | `scikit-learn`, `xgboost`, `lightgbm` |
| Bayesovski modeli | `pymc`, `bambi`, `arviz` |
| interpretacija modelov | `shap`, `permutation_importance`, `eli5` opcijsko |
| validacija in metrike | `scikit-learn`, lastne funkcije |
| vizualizacija | `matplotlib`, `seaborn`, `plotly` opcijsko |

Priporočena ciljna pristopa sta dva:

1. **klasifikacija zmagovalca**, kjer model napove `winner`,
2. **regresija volilnega deleža ali razlike**, kjer model napove `dem_margin` ali `two_party_dem_share`, zmagovalca pa izračunaš iz predznaka napovedane razlike.

Za znanstveni članek je bolje implementirati oba pristopa, ker boš lahko primerjal, ali je stabilnejše neposredno napovedovati zmagovalca ali najprej napovedati volilni delež.

---

### 5.1 Ciljne spremenljivke

V podatkovni tabeli pripravi vsaj naslednje ciljne spremenljivke:

```text
winner_dem = 1, če zmaga demokratski kandidat; 0, če zmaga republikanski kandidat

dem_margin = dem_two_party_share - rep_two_party_share

dem_two_party_share = dem_votes / (dem_votes + rep_votes)

turnout_rate = total_votes / voting_eligible_population
```

Za večino modelov uporabimo:

```text
X = zgodovinski rezultati + demografija + ekonomija + ankete + financiranje

y_classification = winner_dem

y_regression = dem_margin ali dem_two_party_share
```

---

### 5.2 Model 0: naivni zgodovinski baseline

To je najpreprostejši model in služi kot minimalna primerjalna točka.

**Ideja:** okrožje ali zvezna država bo glasovala za isto stranko kot na prejšnjih volitvah.

```text
predicted_winner_t = winner_{t-1}
```

V Pythonu ga lahko implementiraš kot preprosto pravilo:

```python
df["pred_winner_baseline"] = df["previous_winner"]
```

Ta model je pomemben, ker ameriške zvezne države in okrožja pogosto kažejo močno politično stabilnost. Če naprednejši modeli ne premagajo tega baseline modela, potem dodatni podatki niso prispevali dovolj napovedne vrednosti.

**Vhodne spremenljivke:**

```text
previous_winner
previous_margin
previous_dem_share
```

**Metrike:**

```text
accuracy
balanced_accuracy
Brier score, če baseline pretvoriš v verjetnosti
```

---

### 5.3 Model 1: uniform swing model

Ta model je zelo uporaben pri volilnih napovedih, ker predpostavi, da se nacionalni premik med strankama delno prenese na posamezne države ali okrožja.

**Ideja:** če se demokratski kandidat nacionalno izboljša za 3 odstotne točke glede na prejšnje volitve, se podoben premik delno pozna tudi v posameznih enotah.

```text
predicted_margin_{i,t} = previous_margin_{i,t-1} + national_swing_t
```

kjer je:

```text
national_swing_t = national_margin_polling_t - national_margin_previous_election
```

Če nimaš anket za zgodnejša leta, lahko nacionalni swing izračunaš iz dejanskih nacionalnih rezultatov samo za retrospektivno analizo. Za pravo napoved pa uporabi samo ankete, ki so bile znane pred volitvami.

**Vhodne spremenljivke:**

```text
previous_margin
national_poll_margin
national_previous_margin
```

**Python implementacija:**

```python
df["national_swing"] = df["national_poll_margin"] - df["national_previous_margin"]
df["pred_margin_uniform_swing"] = df["previous_margin"] + df["national_swing"]
df["pred_winner_uniform_swing"] = (df["pred_margin_uniform_swing"] > 0).astype(int)
```

**Namen v članku:** pokažeš, ali lahko enostaven politično smiseln model tekmuje z bolj kompleksnimi statističnimi modeli.

---

### 5.4 Model 2: logistična regresija za zmagovalca

Logistična regresija je prvi pravi statistični klasifikacijski model. Uporabi jo za napoved verjetnosti, da v določeni državi ali okrožju zmaga demokratski kandidat.

```text
P(winner_dem = 1) = logistic(β0 + β1 previous_margin + β2 college_pct + β3 unemployment + ...)
```

Model vrne verjetnost:

```text
0.73 pomeni približno 73 % verjetnost demokratske zmage
```

**Priporočena Python implementacija:**

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression

numeric_features = [
    "previous_margin",
    "college_pct",
    "median_income",
    "unemployment_rate",
    "poverty_rate",
    "population_density",
]

categorical_features = ["region", "rural_urban_code"]

preprocess = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)

model = Pipeline(
    steps=[
        ("preprocess", preprocess),
        ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced")),
    ]
)

model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]
pred = (proba >= 0.5).astype(int)
```

**Zakaj je pomembna:**

- je interpretabilna,
- daje verjetnosti,
- omogoča razlago smeri vpliva posamezne spremenljivke,
- je primerna kot osrednji model za znanstveni članek.

**Kaj poročaj v članku:**

```text
koeficienti
standardne napake, če uporabiš statsmodels
odds ratios
Brier score
log loss
kalibracijo verjetnosti
```

Za interpretacijo koeficientov lahko dodatno uporabiš `statsmodels`:

```python
import statsmodels.api as sm

X_sm = sm.add_constant(X_numeric)
logit_model = sm.Logit(y, X_sm).fit()
print(logit_model.summary())
```

---

### 5.5 Model 3: regularizirana logistična regresija

Ko dodaš veliko demografskih, ekonomskih, anketnih in finančnih spremenljivk, lahko pride do multikolinearnosti in prenaučenosti. Zato uporabi regularizacijo.

Implementiraj tri različice:

| Model | Namen |
|---|---|
| Ridge logistic regression | zmanjša nestabilnost koeficientov |
| Lasso logistic regression | izbere manjše število pomembnih spremenljivk |
| Elastic Net logistic regression | kombinacija Ridge in Lasso pristopa |

**Python implementacija:**

```python
from sklearn.linear_model import LogisticRegressionCV

elastic_logit = LogisticRegressionCV(
    Cs=20,
    penalty="elasticnet",
    solver="saga",
    l1_ratios=[0.1, 0.5, 0.9],
    scoring="neg_log_loss",
    max_iter=5000,
    class_weight="balanced",
    cv=5,
)
```

Pri časovnih podatkih pazi, da običajni `cv=5` ni idealen. Za končne rezultate raje uporabi lastno časovno validacijo, kjer treniraš na preteklih volitvah in testiraš na kasnejših.

**Namen v članku:** pokažeš, katere spremenljivke ostanejo pomembne, ko model kaznuje preveliko kompleksnost.

---

### 5.6 Model 4: linearna, Ridge, Lasso in Elastic Net regresija za volilno razliko

Namesto neposredne klasifikacije lahko napoveduješ `dem_margin`.

```text
predicted_dem_margin = β0 + β1 previous_margin + β2 demographics + β3 economy + β4 polls + β5 finance
```

Zmagovalca nato določiš tako:

```text
če predicted_dem_margin > 0, napovej demokratsko zmago
če predicted_dem_margin < 0, napovej republikansko zmago
```

**Modeli za implementacijo:**

| Model | Python razred | Namen |
|---|---|---|
| OLS | `statsmodels.OLS` ali `LinearRegression` | interpretabilen osnovni model |
| Ridge | `RidgeCV` | stabilna regresija pri koreliranih spremenljivkah |
| Lasso | `LassoCV` | izbira spremenljivk |
| Elastic Net | `ElasticNetCV` | kompromis med Ridge in Lasso |

**Primer implementacije:**

```python
from sklearn.linear_model import RidgeCV, LassoCV, ElasticNetCV

ridge = RidgeCV(alphas=[0.01, 0.1, 1, 10, 100])
lasso = LassoCV(alphas=None, max_iter=10000)
elastic = ElasticNetCV(l1_ratio=[0.1, 0.5, 0.9], max_iter=10000)
```

**Metrike:**

```text
MAE za dem_margin
RMSE za dem_margin
accuracy za zmagovalca, izpeljanega iz predznaka napovedi
Brier score, če razliko pretvoriš v verjetnost
```

Za pretvorbo napovedane razlike v verjetnost lahko uporabiš logistično transformacijo ali dodatni kalibracijski model.

---

### 5.7 Model 5: multinivojski oziroma hierarhični model

Ta model je metodološko zelo primeren za ameriške volitve, ker so podatki naravno hierarhični:

```text
okrožja so znotraj zveznih držav
zvezne države so znotraj regij
volitve se ponavljajo skozi leta
```

Hierarhični model omogoča, da ima vsaka zvezna država svoj osnovni politični nagib, hkrati pa se informacije delijo med državami.

Primer modela za `dem_margin`:

```text
dem_margin_{county,state,year} = βX + state_random_effect + year_random_effect + error
```

Primer modela za zmagovalca:

```text
winner_dem ~ Bernoulli(p)
logit(p) = βX + state_random_effect + year_random_effect
```

**Priporočena Python implementacija:**

Za lažji začetek uporabi `bambi`, ki je prijaznejši vmesnik nad `pymc`:

```python
import bambi as bmb
import arviz as az

model = bmb.Model(
    "dem_margin ~ previous_margin + college_pct + unemployment_rate + poll_margin + (1|state_fips) + (1|year)",
    data=train_df,
)

results = model.fit(draws=1000, tune=1000, chains=4)
az.summary(results)
```

Za logistično različico:

```python
model = bmb.Model(
    "winner_dem ~ previous_margin + college_pct + unemployment_rate + poll_margin + (1|state_fips) + (1|year)",
    data=train_df,
    family="bernoulli",
)
```

**Prednosti:**

- bolje modelira razlike med državami,
- dobro deluje pri manjšem številu opazovanj na state-level ravni,
- omogoča intervale negotovosti,
- zelo primeren za znanstveni članek.

**Slabosti:**

- počasnejši,
- zahtevnejši za razlago,
- zahteva več preverjanja konvergence.

**Kaj poročaj:**

```text
posterior mean
credible intervals
state random effects
posterior predictive checks
calibration of predicted probabilities
```

---

### 5.8 Model 6: modeli z anketami kot časovno odvisnim signalom

Ankete naj ne bodo samo ena statična spremenljivka. Pripravi več različic modela glede na oddaljenost od volilnega dne.

Za vsak presečni datum ustvari ločen dataset:

```text
T-60 dni
T-30 dni
T-14 dni
T-7 dni
T-1 dan
```

Za vsak presečni datum izračunaj:

```text
latest_poll_margin
weighted_poll_average
poll_count
average_poll_age
polling_volatility
national_poll_margin
state_poll_margin
```

Model nato treniraj večkrat:

```text
Model brez anket
Model z anketami T-60
Model z anketami T-30
Model z anketami T-14
Model z anketami T-7
Model z anketami T-1
```

**Namen:** pokažeš, kako se napovedna moč izboljšuje, ko se približuje volilni dan.

V članku lahko narediš graf:

```text
x-axis: število dni do volitev
y-axis: Brier score ali accuracy
```

---

### 5.9 Model 7: drevesni modeli in gradient boosting

Drevesni modeli so manj interpretabilni, vendar pogosto dobro ujamejo nelinearne odnose. Pri volitvah je to koristno, ker učinek neke spremenljivke ni nujno linearen. Na primer: višja izobrazba ima lahko drugačen učinek v urbanih kot v ruralnih okrožjih.

Implementiraj:

| Model | Python razred | Namen |
|---|---|---|
| Random Forest | `RandomForestClassifier` / `RandomForestRegressor` | robusten nelinearen baseline |
| Gradient Boosting | `HistGradientBoostingClassifier` | močan model v `scikit-learn` |
| XGBoost | `XGBClassifier` / `XGBRegressor` | pogosto zelo močan tabularni model |
| LightGBM | `LGBMClassifier` / `LGBMRegressor` | učinkovit pri večjih tabelah |

**Primer implementacije:**

```python
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier

rf = RandomForestClassifier(
    n_estimators=500,
    max_depth=None,
    min_samples_leaf=5,
    random_state=42,
    class_weight="balanced_subsample",
)

gb = HistGradientBoostingClassifier(
    max_iter=500,
    learning_rate=0.03,
    max_leaf_nodes=31,
    random_state=42,
)
```

**Kaj meri:**

```text
ali nelinearni modeli izboljšajo napoved
katere interakcije so pomembne
ali kompleksnost povzroča overfitting
```

Za razlago uporabi:

```python
from sklearn.inspection import permutation_importance
```

ali paket `shap` za bolj napredno razlago.

---

### 5.10 Model 8: ansambel oziroma stacking model

Končni model naj združuje več modelov. Na primer:

```text
logistična regresija
regularizirana regresija
random forest
gradient boosting
polling-only model
uniform swing model
```

Ansambel lahko narediš na dva načina:

#### Enostavno povprečenje

```text
final_probability = average(probabilities_from_all_models)
```

#### Stacking

Pri stackingu napovedi osnovnih modelov uporabiš kot vhod v meta-model.

```python
from sklearn.ensemble import StackingClassifier
from sklearn.linear_model import LogisticRegression

stack = StackingClassifier(
    estimators=[
        ("logit", logit_model),
        ("rf", rf_model),
        ("gb", gb_model),
    ],
    final_estimator=LogisticRegression(max_iter=2000),
    stack_method="predict_proba",
)
```

Pri časovnih volilnih podatkih moraš biti pri stackingu zelo previden: meta-model ne sme videti napovedi iz prihodnjih volitev. Zato stacking raje implementiraj šele po osnovnih modelih in z ročno časovno validacijo.

**Namen:** preveriš, ali kombinacija modelov izboljša stabilnost in kalibracijo.

---

### 5.11 Kalibracija verjetnosti

Ker želiš napovedovati verjetnosti, ni dovolj, da model pravilno napove zmagovalca. Pomembno je tudi, ali so napovedane verjetnosti realistične.

Primer:

```text
Če model desetkrat napove 70 % verjetnost demokratske zmage, bi se morala demokratska zmaga zgoditi približno sedemkrat.
```

Uporabi:

```python
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
```

Metode:

| Metoda | Namen |
|---|---|
| Platt scaling | logistična kalibracija |
| Isotonic regression | fleksibilnejša nelinearna kalibracija |
| calibration curve | vizualni pregled |
| Brier score | numerična mera kalibracije |

Kalibracijo vedno uči samo na podatkih, ki so pred testnimi volitvami.

---

### 5.12 Primerjalna tabela modelov za članek

V članek vključi tabelo, podobno tej:

| Oznaka | Model | Cilj | Viri | Glavni namen |
|---|---|---|---|---|
| M0 | Previous winner baseline | winner | MEDSL | minimalna primerjava |
| M1 | Uniform swing | margin/winner | MEDSL + ankete | politično smiseln baseline |
| M2 | Logistic regression | winner | MEDSL + ACS + ekonomija | interpretabilen statistični model |
| M3 | Elastic Net logistic regression | winner | vsi strukturirani podatki | izbor spremenljivk in regularizacija |
| M4 | Ridge/Lasso/Elastic Net regression | dem_margin | MEDSL + ACS + ekonomija + ankete | napoved volilne razlike |
| M5 | Hierarchical Bayesian model | winner/margin | MEDSL + ACS + state/year effects | modeliranje državnih in časovnih razlik |
| M6 | Polling time-cutoff models | winner/margin | FiveThirtyEight + ostali podatki | vpliv približevanja volilnemu dnevu |
| M7 | Random Forest / Gradient Boosting | winner/margin | vsi viri | nelinearni odnosi in interakcije |
| M8 | Ensemble / stacking | probability | napovedi osnovnih modelov | končna napoved |

---

### 5.13 Priporočeni vrstni red implementacije v Pythonu

Ne začni z najkompleksnejšim modelom. Predlagani vrstni red je:

1. **Previous winner baseline**
2. **Previous margin baseline**
3. **Uniform swing model**
4. **Logistična regresija**
5. **Ridge/Lasso/Elastic Net za `dem_margin`**
6. **Regularizirana logistična regresija**
7. **Random Forest in Gradient Boosting**
8. **Modeli z anketnimi preseki T-60, T-30, T-14, T-7, T-1**
9. **Hierarhični Bayesovski model**
10. **Ansambel / stacking**
11. **Kalibracija verjetnosti**
12. **Končna primerjava modelov in priprava tabel za članek**

Ta vrstni red je dober, ker boš pri vsakem koraku vedel, ali dodatna kompleksnost dejansko izboljša rezultate.

---

### 5.14 Predlagana struktura kode za modele

V mapi `src/models/` pripravi datoteke:

```text
src/models/
├── baseline.py
├── uniform_swing.py
├── logistic.py
├── regularized.py
├── margin_regression.py
├── tree_models.py
├── hierarchical.py
├── polling_models.py
├── ensemble.py
└── calibration.py
```

Primer odgovornosti posameznih datotek:

| Datoteka | Vsebina |
|---|---|
| `baseline.py` | previous winner, previous margin baseline |
| `uniform_swing.py` | nacionalni swing in state/county swing modeli |
| `logistic.py` | navadna logistična regresija |
| `regularized.py` | Ridge, Lasso, Elastic Net logistični modeli |
| `margin_regression.py` | OLS, Ridge, Lasso, Elastic Net za `dem_margin` |
| `tree_models.py` | Random Forest, Gradient Boosting, XGBoost, LightGBM |
| `hierarchical.py` | PyMC/Bambi hierarhični modeli |
| `polling_models.py` | modeli po presečnih datumih anket |
| `ensemble.py` | povprečenje modelov in stacking |
| `calibration.py` | Brier score, calibration curves, Platt/isotonic calibration |

Za vsak model naredi enotno funkcijo:

```python
def fit_model(train_df, feature_cols, target_col):
    ...
    return fitted_model


def predict_model(model, test_df):
    ...
    return predictions
```

Tako boš lahko vse modele primerjal v istem evalvacijskem okvirju.

---

### 5.15 Osrednja raziskovalna primerjava modelov

Končni empirični del naj odgovori na vprašanja:

1. Ali zgodovinski rezultati sami zadostujejo za dobro napoved?
2. Koliko demografija izboljša baseline?
3. Ali ekonomski kazalci dodajo napovedno vrednost?
4. Koliko napoved izboljšajo ankete?
5. Ali financiranje kampanj izboljša model, ko že vključimo ankete?
6. Ali so nelinearni modeli boljši od interpretabilnih modelov?
7. Ali so verjetnosti dobro kalibrirane?
8. Ali model bolje deluje na state-level ali county-level ravni?

Najpomembnejša tabela v članku naj bo primerjava modelov po volilnih letih:

| Model | Test year | Accuracy | Brier score | Log loss | MAE margin | Electoral College accuracy |
|---|---:|---:|---:|---:|---:|---:|
| M0 Baseline | 2016 | ... | ... | ... | ... | ... |
| M2 Logistic | 2016 | ... | ... | ... | ... | ... |
| M5 Hierarchical | 2016 | ... | ... | ... | ... | ... |
| M8 Ensemble | 2016 | ... | ... | ... | ... | ... |
| M0 Baseline | 2020 | ... | ... | ... | ... | ... |
| M2 Logistic | 2020 | ... | ... | ... | ... | ... |
| M5 Hierarchical | 2020 | ... | ... | ... | ... | ... |
| M8 Ensemble | 2020 | ... | ... | ... | ... | ... |
| M0 Baseline | 2024 | ... | ... | ... | ... | ... |
| M2 Logistic | 2024 | ... | ... | ... | ... | ... |
| M5 Hierarchical | 2024 | ... | ... | ... | ... | ... |
| M8 Ensemble | 2024 | ... | ... | ... | ... | ... |

Tako boš imel jasno, reproducibilno in znanstveno uporabno primerjavo.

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
│   ├── 05_logistic_and_regularized_models.ipynb
│   ├── 06_tree_and_boosting_models.ipynb
│   ├── 07_hierarchical_bayesian_models.ipynb
│   ├── 08_ensemble_and_calibration.ipynb
│   └── 09_results_for_paper.ipynb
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
│   │   ├── baseline.py
│   │   ├── uniform_swing.py
│   │   ├── logistic.py
│   │   ├── regularized.py
│   │   ├── margin_regression.py
│   │   ├── tree_models.py
│   │   ├── hierarchical.py
│   │   ├── polling_models.py
│   │   ├── ensemble.py
│   │   └── calibration.py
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
