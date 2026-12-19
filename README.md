# Variant Judge

A Claude Code skill and an optional local CLI for **A/B comparisons on identical scenarios**. It keeps every measure separate and refuses to name a winner when the data are not enough.

- **Identical scenarios.** Each scenario's task and criteria get a fingerprint. A run recorded with a different fingerprint is *not equivalent* and is excluded, never compared.
- **Separate outcomes per run:** completed without help, completed with help, not completed, missing (no run, or completion/help not recorded), criteria not equivalent.
- **One verdict at most, on one measure:** completion without help, on paired scenarios, with an exact two-sided sign test, and only if the plan's rules are met (minimum paired scenarios, maximum share excluded, significance threshold). Otherwise: **"No verdict: insufficient data"**, with the reasons.
- **Time, errors and help** are reported per variant as descriptive figures. There is no combined score and no overall winner (the JSON field `overall_winner` is always `null`).

## Quick start

```bash
python -m variant_judge demo --out vj-demo
```

Two artificial comparisons (`TEST_FITTIZIO_...` only) are written, with Italian and English reports and JSON; the same files are in [`samples/`](samples/):

- `TEST_FITTIZIO_dati_insufficienti`: 8 scenarios, 5 comparable → **no verdict** (too few pairs, too many excluded, difference not clear).
- `TEST_FITTIZIO_dati_sufficienti`: 14 paired scenarios → verdict on completion without help for **A** (p = 0.039), while **B is faster** where both completed: the report keeps the two facts apart.

Your own comparison:

```bash
python -m variant_judge template > plan.toml               # define scenarios and rules
python -m variant_judge fingerprint plan.toml > runs.csv    # one row per scenario and variant, with fingerprints
# fill in completed / aids / errors / time_s for each run, leave empty what was not recorded
python -m variant_judge judge plan.toml runs.csv --out report.md --json report.json --lang en
```

Requires Python 3.11+, no other dependencies. Optional install: `pip install .` gives a `variant-judge` command.

## Inputs

`plan.toml`: `title`, `variants` (exactly two labels), optional `[rules]` (`min_pairs` default 10, minimum 6; `max_excluded_share` default 0.2; `alpha` default 0.05), and `[[scenario]]` tables with `id`, `task` and `criteria` (list). The fingerprint is the first 12 hex digits of the SHA-256 of the task and criteria (order matters; the id does not).

`runs.csv`: columns `scenario, variant, fingerprint, completed, aids, errors, time_s, notes`. `completed` is yes/no (also `si`/`sì`, `true`/`false`, `1`/`0`) or empty if not recorded; `aids` is the number of times help was given (0 = without help); `errors` a count; `time_s` seconds. One run per scenario and variant (a second one is an error in v0.1). Runs on scenarios not in the plan are listed and ignored.

Each column name may appear only once: a file with, say, two `completed` columns is refused (exit `2`) instead of letting one value silently replace the other.

JSON report: per-variant figures are under `separate_results.<label>` (`faster_in` is the number of timed scenarios where that variant was faster); counters that belong to no variant are separate fields, e.g. `time_pairs.ties` for equal times. Variant labels are never mixed with counter names, so any label (even `tie`) is safe. Since 0.1.1 this is also true internally; in 0.1.0 a variant labelled `tie` shared its count with the ties (see [CHANGELOG.md](CHANGELOG.md)).

Exit codes for `judge`: `0` verdict reached, `1` no verdict (insufficient data), `2` input error. Reports carry no generation date: the same inputs give the same bytes.

## Claude Code skill

`.claude/skills/variant-judge/SKILL.md` tells Claude Code how to run a fair A/B comparison with or without the CLI: freeze scenarios and criteria before the runs, record help and errors as they happen, never fill gaps by guessing, and report each measure separately.

## Limits

See [LIMITS.md](LIMITS.md). In short: the sign test ignores the size of differences and assumes independent scenarios; one run per scenario and variant; the tool judges the records it is given, not how they were collected.

## Development

```bash
python -m unittest discover -s tests -t .
```

---

## Guida rapida (italiano)

Variant Judge confronta due varianti (A e B) **sugli stessi scenari**: ogni scenario ha un'impronta del compito e dei criteri, e un'esecuzione registrata con criteri diversi viene esclusa, non confrontata. Distingue completamento senza aiuto, con aiuto, non completato, dati mancanti e criteri non equivalenti. Dà al massimo **un verdetto, solo sul completamento senza aiuto**, solo se ci sono abbastanza scenari appaiati e la differenza è netta (test dei segni). Altrimenti scrive **"Nessun verdetto: dati insufficienti"** con i motivi. Tempi, errori e aiuti restano separati: nessun punteggio combinato, nessun vincitore complessivo.

```bash
python -m variant_judge demo --out demo-confronto
python -m variant_judge template > plan.toml
python -m variant_judge fingerprint plan.toml > runs.csv
python -m variant_judge judge plan.toml runs.csv --out report.md --json report.json
```

In `runs.csv` ogni colonna può comparire una sola volta (intestazioni duplicate: errore, uscita 2). Nel JSON i dati di ciascuna variante stanno in `separate_results.<etichetta>`, i pareggi di tempo nel campo separato `time_pairs.ties`: qualunque etichetta, anche `tie`, è sicura. Modifiche in [CHANGELOG.md](CHANGELOG.md).

Limiti in [LIMITS.md](LIMITS.md).

## License

MIT, © 2026 Studio OYOO. See [LICENSE](LICENSE).
