# Volilni eksperiment in napoved 2028

Aplikacija prikaže raziskovalno vprašanje, metode in zgodovinske rezultate
modelov M0–M3. Interaktivna napoved uporablja obe izbrani različici M3 iz
drugega notebooka.

## Zagon

Iz korenske mape projekta zaženi:

```powershell
.venv\Scripts\python.exe -m web_app.app
```

Odpri [lokalno aplikacijo](http://127.0.0.1:8050).

## Posodobitev napovedi

Izberi datum preseka in dodaj eno ali več nacionalnih predsedniških anket
ali političnih meritev. Za anketo vnesi odstotka podpore demokratom in
republikancem, datum konca merjenja in datum objave. Za politično meritev
izberi kazalnik ter vnesi vrednost, datum konca merjenja ali obdobja in datum
objave. Če standardni odklon pustiš prazen, model uporabi izhodiščno
vrednost za to vrsto meritve.

Meritve, objavljene po preseku, se izločijo iz izračuna. Nacionalne ankete
utežimo po datumu konca merjenja s 30-dnevno razpolovno dobo. Za druge
kazalnike uporabimo zadnjo dostopno meritev, vključno z zadnjo objavljeno
revizijo za isto obdobje. Izpis prikazuje
verjetnosti zmage, mediane elektorskih glasov in napovedi po državah.
**Ponastavi** ponovno prikaže izhodiščno napoved. Vnosi veljajo za
trenutni izračun v obrazcu.

## Podatki iz notebooka

Aplikacija naloži `outputs/tables/experiment_web.json`. Če se spremenijo
podatki ali izračuni v notebooku, lahko ta izvoz znova pripraviš z ukazom:

```powershell
.venv\Scripts\python.exe -m web_app.export_experiment
```

Izvoz izvede notebook v pomnilniku in traja nekaj minut. Po izvozu znova
zaženi aplikacijo.
