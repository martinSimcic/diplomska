"""Local web app for the election experiment and the 2028 forecast."""

import json
from argparse import ArgumentParser
from datetime import date, timedelta
from html import escape
from math import isfinite
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from src.forecast_2028 import (
    POLL_HALF_LIFE_DAYS,
    describe_victory_boundary,
    estimate_signals,
    forecast_electoral_college,
    victory_conditions,
)


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "outputs/tables/experiment_web.json"
ASSETS = {"/style.css": ("text/css", "style.css"), "/app.js": ("text/javascript", "app.js")}
SIGNALS = {
    "approval": ("Podpora predsedniku", 0, 100, 4.0),
    "gdp": ("Medletna rast realnega BDP", -100, 100, 0.6),
    "inflation": ("Medletna inflacija CPI", -100, 100, 0.45),
    "unemployment": ("Stopnja brezposelnosti", 0, 100, 0.35),
}
POLL_FIELDS = ("pollster", "poll_observed", "poll_released", "poll_dem", "poll_rep", "poll_sd")
FACTOR_FIELDS = ("factor", "factor_observed", "factor_released", "factor_value", "factor_sd", "factor_source")
MAX_ROWS = 24
MAX_FORM_BYTES = 48_000


def decimal(value, digits=2):
    return f"{value:.{digits}f}".replace(".", ",")


def pct(value):
    return f"{decimal(value * 100, 1)} %"


def number(raw, label, lower, upper):
    try:
        value = float(raw.replace(",", "."))
    except ValueError:
        raise ValueError(f"{label} mora biti število.") from None
    if not isfinite(value) or not lower <= value <= upper:
        raise ValueError(f"{label} mora biti med {lower:g} in {upper:g}.")
    return value


def entered_date(raw, label):
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise ValueError(f"Vnesi veljaven datum za polje {label}.") from None


def read_rows(form, names):
    columns = [form.get(name, []) for name in names]
    sizes = {len(column) for column in columns}
    if len(sizes) != 1 or max(sizes) > MAX_ROWS:
        raise ValueError(f"Preveri vrstice obrazca. Na razdelek lahko dodaš do {MAX_ROWS} meritev.")
    return [dict(zip(names, (value.strip() for value in row))) for row in zip(*columns)]


def read_observations(polls, factors):
    observations = []
    for row in polls:
        if not any(row.values()):
            continue
        pollster = row["pollster"]
        if not 0 < len(pollster) <= 80:
            raise ValueError("Vnesi ime izvajalca ankete z največ 80 znaki.")
        observed = entered_date(row["poll_observed"], "Konec anketiranja")
        released = entered_date(row["poll_released"], "Objava ankete")
        dem = number(row["poll_dem"], "Delež za D", 0, 100)
        rep = number(row["poll_rep"], "Delež za R", 0, 100)
        if not 0 < dem + rep <= 100:
            raise ValueError("Vsota anketnih deležev D in R mora biti večja od 0 in največ 100 %.")
        sd = number(row["poll_sd"], "Anketni standardni odklon", 0.01, 100) if row["poll_sd"] else 6.0
        observations.append((
            "poll_margin", f"user-{pollster.casefold()}-{observed}", observed.isoformat(),
            released.isoformat(), 100 * (dem - rep) / (dem + rep), sd, pollster,
        ))

    for row in factors:
        if not any(row[key] for key in FACTOR_FIELDS[1:]):
            continue
        signal = row["factor"]
        if signal not in SIGNALS:
            raise ValueError("Izberi veljaven politični dejavnik.")
        label, low, high, default_sd = SIGNALS[signal]
        observed = entered_date(row["factor_observed"], "Konec obdobja")
        released = entered_date(row["factor_released"], "Objava dejavnika")
        value = number(row["factor_value"], label, low, high)
        sd = number(row["factor_sd"], "Standardni odklon dejavnika", 0.01, 100) if row["factor_sd"] else default_sd
        source = row["factor_source"]
        if len(source) > 80:
            raise ValueError("Ime vira ima lahko največ 80 znakov.")
        if signal == "gdp":
            observation_id = f"{observed.year}-Q{(observed.month - 1) // 3 + 1}"
        elif signal == "approval":
            observation_id = f"user-{source.casefold()}-{observed}"
        else:
            observation_id = f"{observed:%Y-%m}"
        observations.append((
            signal, observation_id, observed.isoformat(), released.isoformat(), value, sd, source or "Uporabniški vnos",
        ))
    return observations


def field(label, name, row, kind="text", attributes=""):
    value = escape(row.get(name, ""), quote=True)
    return f'<label>{label}<input type="{kind}" name="{name}" value="{value}" {attributes}></label>'


def poll_row(row):
    return f"""<div class="observation">
      <div class="row-title"><strong>Anketa</strong><button class="remove" type="button" data-remove aria-label="Odstrani anketo">Odstrani</button></div>
      <div class="fields">
      {field("Izvajalec", "pollster", row, attributes='maxlength="80"')}
      {field("Konec anketiranja", "poll_observed", row, "date")}
      {field("Datum objave", "poll_released", row, "date")}
      {field("Podpora D (%)", "poll_dem", row, "number", 'step="any" min="0" max="100"')}
      {field("Podpora R (%)", "poll_rep", row, "number", 'step="any" min="0" max="100"')}
      {field("Standardni odklon", "poll_sd", row, "number", 'step="any" min="0.01" max="100" placeholder="6"')}
      </div></div>"""


def factor_row(row):
    options = "".join(
        f'<option value="{name}"{" selected" if name == row.get("factor") else ""}>{label}</option>'
        for name, (label, _, _, _) in SIGNALS.items()
    )
    return f"""<div class="observation">
      <div class="row-title"><strong>Politična meritev</strong><button class="remove" type="button" data-remove aria-label="Odstrani politično meritev">Odstrani</button></div>
      <div class="fields">
      <label>Kazalnik<select name="factor">{options}</select></label>
      {field("Konec obdobja ali merjenja", "factor_observed", row, "date")}
      {field("Datum objave", "factor_released", row, "date")}
      {field("Vrednost (%)", "factor_value", row, "number", 'step="any" min="-100" max="100"')}
      {field("Standardni odklon", "factor_sd", row, "number", 'step="any" min="0.01" max="100" placeholder="Privzeto po kazalniku"')}
      {field("Vir (neobvezno)", "factor_source", row, attributes='maxlength="80"')}
      </div></div>"""


def history_tables(history):
    best_mae = min(row["state_mae"] for row in history["metrics"])
    metrics = []
    for row in history["metrics"]:
        highlighted = ' class="best"' if row["state_mae"] == best_mae else ""
        metrics.append(f"""<tr{highlighted}><th scope="row">{escape(row["model"])}</th>
          <td>{row["winners_correct"]} / 7</td><td>{decimal(row["state_mae"])}</td>
          <td>{decimal(row["state_rmse"])}</td><td>{decimal(row["electoral_mae"])}</td></tr>""")
    winners = history["winners"]
    headings = "".join(f'<th scope="col">{escape(name)}</th>' for name in winners)
    winners_rows = []
    error_rows = []
    party = {"Demokratski kandidat": "D", "Republikanski kandidat": "R"}
    for values in history["cycle_mae"]:
        year = str(values["year"])
        actual = history["actual_winners"][year]
        choices = "".join(
            f'<td class="{"correct" if forecast[year] == actual else "miss"}">{party.get(forecast[year], "–")}</td>'
            for forecast in winners.values()
        )
        errors = "".join(f"<td>{decimal(values[model])}</td>" for model in winners)
        winners_rows.append(f'<tr><th scope="row">{year}</th><td>{party[actual]}</td>{choices}</tr>')
        error_rows.append(f'<tr><th scope="row">{year}</th>{errors}</tr>')
    return f"""<div class="scroll"><table>
      <caption>Rezultati za vseh sedem volilnih ciklov</caption>
      <thead><tr><th scope="col">Model</th><th scope="col">Pravilni zmagovalci</th>
      <th scope="col">MAE po državah (o. t.)</th><th scope="col">RMSE (o. t.)</th>
      <th scope="col">MAE elektorjev na kandidata</th></tr></thead>
      <tbody>{"".join(metrics)}</tbody></table></div>
      <details><summary>Napovedani zmagovalci po ciklih</summary>
      <p>D označuje demokratskega kandidata, R republikanskega.</p>
      <div class="scroll"><table><thead><tr><th scope="col">Leto</th><th scope="col">Dejanski izid</th>
      {headings}</tr></thead><tbody>{"".join(winners_rows)}</tbody></table></div></details>
      <details><summary>MAE po državah za vsak cikel</summary><div class="scroll"><table>
      <thead><tr><th scope="col">Leto</th>{headings}</tr></thead>
      <tbody>{"".join(error_rows)}</tbody></table></div></details>"""


def render_victory_conditions(conditions):
    labels = {"poll_margin": "Anketna razlika D–R", **{name: info[0] for name, info in SIGNALS.items()}}
    variants = []
    for model, result in conditions.items():
        poll = result["signals"]["poll_margin"]
        rows = []
        for signal, values in result["signals"].items():
            unit = "o. t." if signal == "poll_margin" else "%"
            d_condition = describe_victory_boundary(values["D"], unit)
            r_condition = describe_victory_boundary(values["R"], unit)
            low, high = values["range"]
            rows.append(f"""<tr><th scope="row">{labels[signal]}</th>
              <td>{decimal(values["mean"])} {unit}</td><td>{low} do {high} {unit}</td>
              <td>{d_condition}</td><td>{r_condition}</td>
              <td>{decimal(values["step"], 1)}</td>
              <td>{decimal(values["change"]["D"])}</td><td>{decimal(values["change"]["R"])}</td></tr>""")
        joint = "".join(
            f'<tr><th scope="row">{decimal(row["gdp"])} %</th>'
            f'<td>{describe_victory_boundary(row["D"], "o. t.")}</td>'
            f'<td>{describe_victory_boundary(row["R"], "o. t.")}</td></tr>'
            for row in result["poll_and_gdp"]
        )
        incumbent = result["incumbent"][True]
        variants.append(f"""<div class="victory-variant">
          <h4>{escape(model)}</h4>
          <dl><div><dt>Demokrati</dt><dd>{describe_victory_boundary(poll["D"], "o. t.")}</dd></div>
          <div><dt>Republikanci</dt><dd>{describe_victory_boundary(poll["R"], "o. t.")}</dd></div></dl>
          <details><summary>Vpliv drugih dejavnikov pri {escape(model)}</summary>
          <div class="scroll"><table><caption>Posamezne spremembe</caption><thead><tr>
          <th scope="col">Kazalnik</th><th scope="col">Sedanja ocena</th><th scope="col">Preverjeni razpon</th>
          <th scope="col">D nad 50 %</th><th scope="col">R nad 50 %</th>
          <th scope="col">Sprememba vhoda (o. t.)</th><th scope="col">Sprememba P(D) (o. t.)</th>
          <th scope="col">Sprememba P(R) (o. t.)</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
          <div class="scroll"><table><caption>Skupna sprememba rasti BDP in anketne razlike D–R</caption>
          <thead><tr><th scope="col">Medletna rast BDP</th><th scope="col">Anketni prag za D</th>
          <th scope="col">Anketni prag za R</th></tr></thead><tbody>{joint}</tbody></table></div>
          <p>V hipotetičnem scenariju, v katerem predsednik ponovno kandidira, je verjetnost zmage D
          {pct(incumbent["D"])} in R {pct(incumbent["R"])}.</p></details></div>""")
    return f"""<div id="pogoji-zmage" class="victory-conditions">
      <h3>Pogoji zmage</h3>
      <p>Praga v nacionalni anketni razliki D–R kažeta, kdaj ima stranka več kot 50 % možnosti
      za elektorsko večino. Praga veljata za časovno uteženo povprečje anket. Pozitivna
      razlika pomeni prednost demokratov. Ostali vhodi in njihova negotovost ustrezajo
      ocenam za izbrani presek. Med pragovoma lahko nobena
      stranka ne preseže 50 %.</p>
      {"".join(variants)}</div>"""


def forecast_results(results, estimates, cutoff, excluded, conditions):
    cards = []
    for name, result in results.items():
        dem, rep, tie = (result[key] for key in ("dem_win", "rep_win", "tie"))
        low, median, high = result["electors"]
        cards.append(f"""<article class="result-card">
          <h3>{escape(name)}</h3>
          <div class="probabilities"><div class="dem"><strong>{pct(dem)}</strong><span>Demokrati</span></div>
          <div class="rep"><strong>{pct(rep)}</strong><span>Republikanci</span></div></div>
          <div class="probability-bar" aria-hidden="true"><span class="dem" style="width:{dem * 100:.3f}%"></span>
          <span class="tie" style="width:{tie * 100:.3f}%"></span><span class="rep" style="width:{rep * 100:.3f}%"></span></div>
          <dl><div><dt>Mediana elektorjev D : R</dt><dd>{median} : {538 - median}</dd></div>
          <div><dt>80 % interval elektorjev D</dt><dd>{low}–{high}</dd></div>
          <div><dt>Verjetnost izenačenja</dt><dd>{pct(tie)}</dd></div></dl></article>""")
    state_headings = "".join(f'<th scope="col">{escape(name)}</th>' for name in results)
    first = next(iter(results.values()))["states"]
    state_rows = []
    for state in sorted(first):
        state_results = "".join(f"<td>{pct(result['states'][state])}</td>" for result in results.values())
        state_rows.append(f'<tr><th scope="row">{state}</th>{state_results}</tr>')
    signal_labels = {"poll_margin": "Anketna razlika D–R", **{name: info[0] for name, info in SIGNALS.items()}}
    signal_rows = "".join(
        f'<tr><th scope="row">{signal_labels[name]}</th><td>{value["measurements"]}</td>'
        f'<td>{decimal(value["mean"])}</td><td>{decimal(value["election_sd"])}</td></tr>'
        for name, value in estimates.items()
    )
    omitted = f'<p class="notice">Meritve po preseku, izločene iz izračuna: {excluded}.</p>' if excluded else ""
    return f"""<div class="forecast-output" aria-live="polite">
      <h3 class="cutoff">Presek {cutoff:%d. %m. %Y}</h3>{omitted}
      <div class="result-cards">{"".join(cards)}</div>
      {render_victory_conditions(conditions)}
      <details><summary>Verjetnost demokratske zmage po državah</summary>
      <div class="scroll"><table><thead><tr><th scope="col">Država</th>{state_headings}</tr></thead>
      <tbody>{"".join(state_rows)}</tbody></table></div></details>
      <details><summary>Posodobljene nacionalne ocene</summary>
      <div class="scroll"><table><thead><tr><th scope="col">Kazalnik</th><th scope="col">Meritve</th>
      <th scope="col">Sredina</th><th scope="col">SD za dan volitev</th></tr></thead>
      <tbody>{signal_rows}</tbody></table></div></details></div>"""


def render(snapshot, cutoff_value, polls, factors, outcome, error):
    config = snapshot["forecast"]
    history = snapshot["history"]
    max_cutoff = date.fromisoformat(config["election_day"]) - timedelta(days=1)
    polls_html = "".join(poll_row(row) for row in polls)
    factors_html = "".join(factor_row(row) for row in factors)
    output = forecast_results(*outcome)
    issue = f'<p class="error" role="alert">{escape(error)}</p>' if error else ""
    simulations = f'{config["simulation_count"]:,}'.replace(",", " ")
    source_names = {"yougov": "YouGov", "emerson": "Emerson", "ipsos": "Washington Post/Ipsos"}
    source_links = {}
    for signal, key, _, _, _, _, source in config["observations"]:
        label = source_names.get(key.split("-")[0], "Anketna razlika" if signal == "poll_margin" else SIGNALS[signal][0])
        source_links.setdefault(source, label)
    sources = " · ".join(f'<a href="{escape(url, quote=True)}">{escape(label)}</a>' for url, label in source_links.items())
    model_rows = []
    for model in config["models"]:
        midterm, poll, economy, approval, incumbent = model["weights"]
        weights = "".join(f"<td>{weight} %</td>" for weight in (midterm, 100 - midterm, poll, economy, approval, incumbent))
        model_rows.append(f'<tr><th scope="row">{escape(model["name"])}</th>{weights}</tr>')
    return f"""<!doctype html>
<html lang="sl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ameriške predsedniške volitve · Volilni eksperiment</title>
<link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script></head>
<body>
<header class="masthead"><div class="container">
  <nav aria-label="Glavna navigacija"><a class="brand" href="/">Volilni eksperiment</a>
  <div><a href="#eksperiment">Eksperiment</a><a href="#napoved">Napoved 2028</a></div></nav>
  <div class="hero"><p class="eyebrow">Predsedniške volitve v ZDA</p>
  <h1>Od vmesnih volitev<br>do Bele hiše</h1>
  <p>Koliko nam rezultati vmesnih volitev povedo o naslednjem predsedniškem izidu?</p>
  <a class="hero-link" href="#napoved">Preizkusi napoved za 2028 <span aria-hidden="true">↓</span></a></div>
</div></header>
<main class="container">
<section id="eksperiment" aria-labelledby="experiment-title">
  <p class="eyebrow">2000–2024 · 7 ciklov · 50 zveznih držav</p>
  <h2 id="experiment-title">Zasnova in rezultati eksperimenta</h2>
  <div class="experiment-copy">
  <div><h3>Raziskovalno vprašanje</h3><p>Preverjamo, ali nagib iz vmesnih volitev v predstavniški dom pomaga napovedati razliko D–R po državah in izid elektorskega kolegija.</p></div>
  <div><h3>Metoda</h3><p>Državni nagib je odmik dvostrankarske razlike države od nacionalne razlike na istih volitvah. Pri zgodovinskih napovedih uporabimo pravočasne nacionalne ankete iz zadnjih 14 dni. Državne napovedi primerjamo z izidi in za vsak cikel simuliramo elektorski kolegij.</p></div>
  </div>
  <dl class="model-list">
  <div><dt>M0</dt><dd>Nacionalne ankete in politični dejavniki.</dd></div>
  <div><dt>M1</dt><dd>Ankete in nagib iz prejšnjih predsedniških volitev.</dd></div>
  <div><dt>M2</dt><dd>Ankete in nagib iz vmesnih volitev.</dd></div>
  <div><dt>M3</dt><dd>Ankete, politični dejavniki in oba nagiba.</dd></div>
  </dl>
  {history_tables(history)}
  <details><summary>Uteži obeh različic M3</summary><div class="scroll"><table>
  <thead><tr><th scope="col">Različica</th><th scope="col">Vmesni nagib</th>
  <th scope="col">Predsedniški nagib</th><th scope="col">Anketna prednost</th>
  <th scope="col">Gospodarstvo</th><th scope="col">Podpora predsedniku</th>
  <th scope="col">Ponovna kandidatura</th></tr></thead><tbody>{"".join(model_rows)}</tbody></table></div></details>
  <p class="note">MAE je povprečna absolutna napaka. M1 je po državah natančnejši od M2.
  Pri M3 je {history["perfect_count"]} od {history["grid_size"]} preizkušenih kombinacij pravilno napovedalo vseh sedem zmagovalcev.
  Obe prikazani različici M3 sta bili izbrani in ovrednoteni na istih sedmih volitvah.</p>
</section>
<section id="napoved" aria-labelledby="forecast-title">
  <p class="eyebrow">Časovno utežene ankete · elektorski kolegij</p>
  <h2 id="forecast-title">Napoved predsedniških volitev 2028</h2>
  <p class="section-intro">Dodaj nacionalne ankete in politične meritve. Datum preseka določa, katere objave so modelu že na voljo. Čas merjenja in negotovost vplivata na posodobljeno oceno.</p>
  <div class="forecast-layout">
  <form action="/#napoved" method="post">
    {issue}
    {field("Datum preseka", "cutoff", {"cutoff": cutoff_value}, "date", f'min="{config["prior_date"]}" max="{max_cutoff}" required')}
    <fieldset><legend>Nacionalne predsedniške ankete</legend>
    <p>Vpiši objavljena deleža za D in R. Model ju preračuna med opredeljenimi za ti stranki.</p>
    <div id="poll-rows" data-row-list>{polls_html}</div>
    <button class="secondary" type="button" data-add="poll">+ Dodaj anketo</button></fieldset>
    <fieldset><legend>Politični dejavniki</legend>
    <p>Pri reviziji gospodarskega kazalnika ohrani obdobje in vnesi nov datum objave.</p>
    <div id="factor-rows" data-row-list>{factors_html}</div>
    <button class="secondary" type="button" data-add="factor">+ Dodaj politično meritev</button></fieldset>
    <p class="note">Standardni odklon je neobvezen. Prazne vrstice se preskočijo.</p>
    <div class="actions"><button type="submit">Preračunaj napoved</button><a href="/#napoved">Ponastavi</a></div>
    <noscript><p>Za dodajanje vrstic omogoči JavaScript.</p></noscript>
  </form>
  {output}</div>
  <details class="forecast-notes"><summary>Kako deluje napoved in kateri podatki so vključeni?</summary>
  <p>Nacionalne ankete utežimo po datumu konca merjenja. Utež ankete se razpolovi za vsakih {POLL_HALF_LIFE_DAYS} dni starosti glede na novejšo anketo. Za podporo predsedniku in gospodarske kazalnike uporabimo zadnjo dostopno meritev. Obe različici M3 uporabita iste ocene in {simulations} simulacij elektorskega kolegija. Vmesni nagib temelji na začasnem zajemu izidov leta 2026, predsedniški pa na izidih leta 2024. V osnovnem scenariju je predsednik republikanec in ne kandidira ponovno.</p>
  <p>Viri začetnih meritev · {sources}</p></details>
</section>
</main>
<template id="poll-template">{poll_row({})}</template>
<template id="factor-template">{factor_row({})}</template>
</body></html>"""


def create_app(snapshot):
    config = snapshot["forecast"]
    default_cutoff = date.fromisoformat(config["cutoff"])
    baseline_estimates, _, baseline_excluded = estimate_signals(config, default_cutoff)
    baseline = (
        forecast_electoral_college(config, baseline_estimates), baseline_estimates,
        default_cutoff, baseline_excluded, victory_conditions(config, baseline_estimates),
    )
    assets = {
        route: (mime, Path(__file__).with_name(filename).read_bytes())
        for route, (mime, filename) in ASSETS.items()
    }

    def app(environ, start_response):
        path, method = environ["PATH_INFO"], environ["REQUEST_METHOD"]
        if path in assets and method == "GET":
            mime, content = assets[path]
            start_response("200 OK", [("Content-Type", f"{mime}; charset=utf-8")])
            return [content]
        if path != "/":
            start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
            return ["Stran ni na voljo.".encode()]
        if method not in {"GET", "POST"}:
            start_response("405 Method Not Allowed", [("Allow", "GET, POST")])
            return [b""]

        outcome, error = baseline, ""
        polls, factors = [{}], []
        cutoff_value = config["cutoff"]
        if method == "POST":
            try:
                length = int(environ.get("CONTENT_LENGTH") or "0")
                if not 0 < length <= MAX_FORM_BYTES:
                    raise ValueError("Vnos je prazen ali presega največjo velikost obrazca.")
                data = environ["wsgi.input"].read(length).decode("utf-8")
                max_fields = 1 + MAX_ROWS * (len(POLL_FIELDS) + len(FACTOR_FIELDS))
                fields = parse_qs(data, keep_blank_values=True, max_num_fields=max_fields)
                cutoff_value = fields.get("cutoff", [""])[0]
                polls = read_rows(fields, POLL_FIELDS)
                factors = read_rows(fields, FACTOR_FIELDS)
                cutoff = entered_date(cutoff_value, "Datum preseka")
                observations = read_observations(polls, factors)
                if cutoff != default_cutoff or observations:
                    estimates, _, excluded = estimate_signals(config, cutoff, observations)
                    outcome = (
                        forecast_electoral_college(config, estimates), estimates, cutoff, excluded,
                        victory_conditions(config, estimates),
                    )
            except ValueError as problem:
                error = str(problem)
        start_response("400 Bad Request" if error else "200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [render(snapshot, cutoff_value, polls, factors, outcome, error).encode("utf-8")]

    return app


if __name__ == "__main__":
    parser = ArgumentParser(description="Volilni eksperiment in napoved 2028")
    parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args()
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    with make_server("127.0.0.1", args.port, create_app(snapshot)) as server:
        print(f"Aplikacija: http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()
