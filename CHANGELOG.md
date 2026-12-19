# Changelog / Modifiche

## 0.1.1 - 2026-12-19

Fixes from the independent review of 0.1.0. / Correzioni dalla revisione indipendente della 0.1.0.

- **Duplicate CSV headers are refused.** In 0.1.0 a `runs.csv` with a column name twice (e.g. two `completed` columns) was accepted and the second value silently replaced the first. Now the file is refused with exit `2` and a message naming the duplicated columns and their positions.
  *Intestazioni CSV duplicate rifiutate:* prima la seconda colonna sovrascriveva la prima senza avviso; ora errore chiaro (uscita 2) con nomi e posizioni.
- **A variant labelled `tie` no longer shares the time-ties counter.** In 0.1.0 the "faster in" counts and the time ties were kept in one dictionary keyed by variant label plus `"tie"`, so a variant labelled `tie` merged its wins with the ties (wrong numbers in the report and in `separate_results.tie.faster_in` / `time_pairs.ties`). Now ties are a separate counter.
  JSON format: field names and shape are unchanged (`separate_results.<label>.faster_in`, `time_pairs.ties`); only the values are now correct for every label. No field was added or removed.
  *Una variante chiamata `tie` non condivide più il contatore dei pareggi:* formato JSON invariato nei nomi e nella struttura; cambiano solo i valori, ora corretti per qualunque etichetta.
- Version 0.1.1 in reports and JSON (`"version"`); the demo outputs are otherwise byte-identical to 0.1.0.

## 0.1.0 - 2026-12-19

First version.
