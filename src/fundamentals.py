"""Priprava nacionalnih kazalnikov in demografskih podatkov po državah."""

from io import BytesIO
import re
from zipfile import ZipFile

import pandas as pd


MACRO_SOURCES = {
    "real_gdp_growth_yoy_pct": ("routputMvQd.xlsx", 4),
    "cpi_inflation_yoy_pct": ("pcpiMvMd.xlsx", 12),
    "unemployment_rate_pct": ("rucQvMd.xlsx", None),
}

STATE_CODES = dict(zip(
    "01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split(),
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
    strict=True,
))


def _read_vintage_sheet(path):
    # V metapodatkih delovnega zvezka BDP je ura zapisana s presledkom.
    # Popravek velja samo za kopijo v pomnilniku. Izvirnik ostane nespremenjen.
    if path.name != "routputMvQd.xlsx":
        return pd.read_excel(path, engine="openpyxl")
    data = BytesIO()
    with ZipFile(path) as original, ZipFile(data, "w") as copy:
        for name in original.namelist():
            value = original.read(name)
            if name == "docProps/core.xml":
                value = re.sub(rb"T (\d):", rb"T0\1:", value)
            copy.writestr(name, value)
    return pd.read_excel(data, engine="openpyxl")


def _vintage_date(label):
    match = re.fullmatch(r"[A-Z]+(\d{2})([MQ])(\d{1,2})", str(label))
    if not match:
        raise ValueError(f"Neznana oznaka izdaje: {label}")
    year, frequency, period = match.groups()
    year = 1900 + int(year) if int(year) >= 65 else 2000 + int(year)
    if frequency == "Q":
        return pd.Timestamp(year, 3 * int(period) - 1, 15)
    return pd.Timestamp(year, int(period), 1) + pd.offsets.MonthEnd()


def _observation_period(label, freq):
    year, period = str(label).split(":")
    month = 3 * int(period.replace("Q", "")) - 2 if freq == "Q" else int(period)
    return pd.Timestamp(int(year), month, 1)


def prepare_macro(raw, cutoffs):
    """Vzemi zadnjo varno dostopno izdajo za vsak kazalnik in presečni dan."""
    snapshots = []
    latest = []
    for indicator, (name, lag) in MACRO_SOURCES.items():
        table = _read_vintage_sheet(raw / name)
        freq = "Q" if lag == 4 else "M"
        table.index = pd.DatetimeIndex(table.pop("DATE").map(lambda value: _observation_period(value, freq)))
        if table.index.has_duplicates or not table.index.is_monotonic_increasing:
            raise ValueError(f"Nepričakovana časovna os v {name}.")
        vintages = sorted((_vintage_date(col), col) for col in table)

        def transform(column):
            levels = pd.to_numeric(table[column], errors="raise")
            if lag is None:
                return levels
            return 100 * (levels / levels.shift(lag) - 1)

        date, column = vintages[-1]
        series = transform(column).dropna()
        latest.extend({"indicator": indicator, "period_start": period.date(), "value": value,
                       "vintage_label": column, "source_file": name}
                      for period, value in series.items() if period.year >= 1990)
        for target_year, cutoff in cutoffs.items():
            available_on, column = max(item for item in vintages if item[0] <= cutoff)
            series = transform(column).dropna()
            # Pri mesečnih izdajah je uporabljeni konec meseca konservativna meja.
            period, value = series.index[-1], series.iloc[-1]
            if period >= available_on:
                raise ValueError(f"Obdobje ni pred izdajo: {column} {period}")
            snapshots.append({"target_year": target_year, "cutoff_date": cutoff.date(),
                              "geo": "US", "indicator": indicator, "period_start": period.date(),
                              "value": value, "unit": "percent", "vintage_label": column,
                              "vintage_available_by": available_on.date(), "source_file": name})
    return pd.DataFrame(snapshots), pd.DataFrame(latest)


def prepare_approval(raw):
    polls = pd.read_csv(raw / "approval_ucsb_extract.csv")
    for column in ["field_start", "field_end"]:
        polls[column] = pd.to_datetime(polls[column], format="%m/%d/%Y", errors="raise")
    keys = ["president_id", "field_start", "field_end", "pollster", "approval_pct"]
    if (polls.duplicated(keys).any() or not polls["approval_pct"].between(0, 100).all()
            or not polls["disapproval_pct"].between(0, 100).all()
            or (polls["field_end"] < polls["field_start"]).any()):
        raise ValueError("Neveljavni datumi ali deleži v arhivu anket.")
    polls["geo"] = "US"
    polls["population"] = "national_adults"
    polls["published_on"] = pd.NaT
    return polls.sort_values(["field_end", "field_start", "pollster"]).reset_index(drop=True)


def prepare_demographics(raw):
    census = pd.read_csv(raw / "census_1999_extract.csv")
    # V izvirniku so države z D.C. razvrščene po abecedi, enako kot kode FIPS.
    if census["state_name"].tolist() != sorted(census["state_name"]) or len(census) != 51:
        raise ValueError("Nepričakovan seznam držav v tabeli 1999.")
    census = census.assign(state=list(STATE_CODES.values()), reference_year=1999,
                           available_on="2000-08-30", source="Census PEP 1999")
    # Leto 2011 je skupna objavna letnica uporabljenih popisnih poročil.
    census_2010 = pd.read_csv(raw / "census_2010_extract.csv").assign(
        reference_year=2010, available_on="2011-12-31", source="2010 Decennial Census"
    )
    acs_source = pd.read_json(raw / "acs_2024.json", typ="series")
    if acs_source["release"]["id"] != "acs2024_1yr":
        raise ValueError("Pričakovana je izdaja ACS 2024 1-year.")
    records = []
    for geoid, tables in acs_source["data"].items():
        race = tables["B03002"]["estimate"]
        age = tables["B01002"]["estimate"]
        records.append({"state": STATE_CODES[geoid[-2:]], "reference_year": 2024,
                        "available_on": "2025-09-11", "source": "ACS 2024 1-year via Census Reporter",
                        "population": int(race["B03002001"]), "median_age": age["B01002001"],
                        "white_non_hispanic": int(race["B03002003"]),
                        "hispanic_total": int(race["B03002012"])})
    columns = ["state", "reference_year", "available_on", "source", "population", "median_age",
               "white_non_hispanic", "hispanic_total"]
    result = pd.concat([census[columns], census_2010[columns], pd.DataFrame(records)[columns]], ignore_index=True)
    for year, rows in result.groupby("reference_year"):
        if len(rows) != 51 or set(rows["state"]) != set(STATE_CODES.values()):
            raise ValueError(f"Nepopolna pokritost demografije za {year}.")
    for count, share in [("white_non_hispanic", "white_non_hispanic_share"),
                         ("hispanic_total", "hispanic_share")]:
        result[share] = result[count] / result["population"]
        if not result[share].between(0, 1).all():
            raise ValueError(f"Neveljaven delež: {share}")
    return result.sort_values(["reference_year", "state"]).reset_index(drop=True)
