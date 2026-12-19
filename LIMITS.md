# Variant Judge 0.1.1 - Limits / Limiti

## English

- **The sign test is coarse.** It uses only the scenarios where exactly one variant completed without help; it ignores how big differences are and treats every scenario as independent and equally important. With few discordant scenarios no verdict is possible (at least 6 one-sided ones are needed for p ≤ 0.05).
- **One verdict measure only.** Completion without help is the only measure tested. Time, errors and help are descriptive: medians and counts, no confidence intervals.
- **One run per scenario and variant.** Repeated trials are refused in v0.1 rather than averaged.
- **Multiple comparisons are not corrected.** Running many A/B comparisons and reporting the one that reaches p ≤ 0.05 inflates false positives; the tool cannot see that.
- **Garbage in, garbage out.** The tool judges the records it receives. It cannot tell whether help was recorded honestly, whether scenarios were run in the same conditions, or whether the order of runs favoured one variant.
- **The fingerprint covers task text and criteria only**, not other conditions (environment, person, time of day). Equal fingerprints do not prove equal conditions.
- **Time is compared only on scenarios both variants completed without help**, to avoid comparing a finished run with an abandoned one; the number of such scenarios is shown and can be small.
- Tested on Linux with Python 3.11 and 3.13.

## Italiano

- **Il test dei segni è grossolano:** usa solo gli scenari in cui una sola variante ha completato senza aiuto, ignora l'entità delle differenze e considera gli scenari indipendenti e di pari peso. Con pochi scenari discordanti non è possibile alcun verdetto (ne servono almeno 6 tutti a favore della stessa variante per p ≤ 0,05).
- **Un solo indicatore con verdetto:** il completamento senza aiuto. Tempi, errori e aiuti sono solo descrittivi.
- **Una sola esecuzione per scenario e variante:** le ripetizioni vengono rifiutate, non mediate.
- **Nessuna correzione per confronti multipli:** ripetere molti confronti e riportare solo quello "significativo" gonfia i falsi positivi.
- **Lo strumento giudica i dati che riceve:** non può sapere se gli aiuti sono stati registrati onestamente o se le condizioni erano uguali.
- **L'impronta copre solo compito e criteri**, non le altre condizioni (ambiente, persona, momento).
- **I tempi si confrontano solo sugli scenari completati senza aiuto da entrambe**; il loro numero è indicato e può essere piccolo.
- Provato su Linux con Python 3.11 e 3.13.
