# Confronto A/B: TEST_FITTIZIO_confronto_dati_insufficienti

> Si confrontano solo gli scenari eseguiti da entrambe le varianti con lo stesso compito e gli stessi criteri (stessa impronta). Un verdetto viene dato solo sul **completamento senza aiuto** e solo se le regole del piano sono rispettate. Tempi, errori e aiuti sono riportati separatamente: **non esiste un vincitore complessivo** né un punteggio combinato.

## Verdetto sul completamento senza aiuto

**Nessun verdetto: dati insufficienti.**

- solo 5 scenari appaiati; il piano ne richiede almeno 10
- 3 scenari esclusi su 8 pianificati (dati mancanti o criteri diversi); ammesso al massimo il 20%
- la differenza non è abbastanza netta: test dei segni p = 0.5000 > 0.05

Osservato finora (non è un verdetto): solo A ha completato senza aiuto in 2 scenari appaiati, solo B in 0.

## Dati usati

- Scenari pianificati: 8
- Appaiati (confrontabili): 5
- Esclusi: 3 (dati mancanti 2, criteri non equivalenti 1)
- Esecuzioni su scenari non pianificati (ignorate): 0

## Risultati per variante (misure separate)

| Misura | A | B |
|---|---:|---:|
| Completati senza aiuto (tutti i pianificati) | 7 | 4 |
| Completati senza aiuto (solo appaiati) | 5 | 3 |
| Completati con aiuto | 0 | 1 |
| Non completati | 0 | 1 |
| Mancanti / non registrati | 1 | 1 |
| Criteri non equivalenti | 0 | 1 |
| Aiuti, scenari appaiati (totale / mediana) | 0 / 0 | 3 / 0 |
| Errori, scenari appaiati (totale / mediana) | 1 / 0 | 6 / 1 |
| Tempo, scenari completati senza aiuto da entrambe (mediana s) (n = 3) | 47 | 38 |
| Più veloce in (stessi scenari) | 1 | 2 (pari 0) |

Solo dati descrittivi: nessun test, nessuna classifica, nessun punteggio combinato.

## Scenario per scenario

| Scenario | Impronta | A | B | Appaiato |
|---|---|---|---|---|
| TF-S01 | `42f03567be8a` | senza aiuto · aiuti 0 · err. 0 · 40 s | con aiuto · aiuti 1 · err. 1 · 55 s | sì |
| TF-S02 | `db32ff1e7449` | senza aiuto · aiuti 0 · err. 1 · 42 s | senza aiuto · aiuti 0 · err. 0 · 38 s | sì |
| TF-S03 | `19779509313f` | senza aiuto · aiuti 0 · err. 0 · 51 s | non completato · aiuti 2 · err. 3 · 90 s | sì |
| TF-S04 | `cfad4e6a80f3` | senza aiuto · aiuti 0 · err. 0 · 47 s | senza aiuto · aiuti 0 · err. 2 · 60 s | sì |
| TF-S05 | `4970f2b24d61` | senza aiuto · aiuti 0 · err. 0 · 39 s | mancante · nessuna esecuzione | no (dati mancanti) |
| TF-S06 | `af99021f66c0` | mancante · aiuti non registrati · err. 1 · 44 s | senza aiuto · aiuti 0 · err. 0 · 41 s | no (dati mancanti) |
| TF-S07 | `2f49fd9031b8` | senza aiuto · aiuti 0 · err. 0 · 45 s | criteri diversi · impronta 000000000000 diversa dal piano · aiuti 0 · err. 0 · 33 s | no (criteri non equivalenti) |
| TF-S08 | `7ffad4f1bf37` | senza aiuto · aiuti 0 · err. 0 · 50 s | senza aiuto · aiuti 0 · err. 0 · 36 s | sì |

Note:
- TF-S03 / B: TEST_FITTIZIO_nota_03
- TF-S07 / B: TEST_FITTIZIO_nota_07

## Integrità

- Regole: min_pairs = 10, max_excluded_share = 0.2, alpha = 0.05
- Piano: `plan.toml`, SHA-256 `5892f9c097eb32017693399c629869eff807c38cee1c14841d72753537957914`
- Esecuzioni: `runs.csv`, SHA-256 `538a55c7d2dd18838bccd4d5e89f1eeb0185926753a7b59496647186ea3f9cfe`
- Report generato da variant-judge 0.1.1. Nessuna data di generazione: stessi input, stessi byte.
