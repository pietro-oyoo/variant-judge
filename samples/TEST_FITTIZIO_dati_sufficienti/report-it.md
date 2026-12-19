# Confronto A/B: TEST_FITTIZIO_confronto_dati_sufficienti

> Si confrontano solo gli scenari eseguiti da entrambe le varianti con lo stesso compito e gli stessi criteri (stessa impronta). Un verdetto viene dato solo sul **completamento senza aiuto** e solo se le regole del piano sono rispettate. Tempi, errori e aiuti sono riportati separatamente: **non esiste un vincitore complessivo** né un punteggio combinato.

## Verdetto sul completamento senza aiuto

**A** ha completato più scenari senza aiuto: solo A in 8 scenari appaiati, solo B in 1 (test dei segni esatto a due code, p = 0.0391). Non dice nulla su tempi, errori o aiuti: vedere i risultati separati.

## Dati usati

- Scenari pianificati: 14
- Appaiati (confrontabili): 14
- Esclusi: 0 (dati mancanti 0, criteri non equivalenti 0)
- Esecuzioni su scenari non pianificati (ignorate): 0

## Risultati per variante (misure separate)

| Misura | A | B |
|---|---:|---:|
| Completati senza aiuto (tutti i pianificati) | 12 | 5 |
| Completati senza aiuto (solo appaiati) | 12 | 5 |
| Completati con aiuto | 1 | 6 |
| Non completati | 1 | 3 |
| Mancanti / non registrati | 0 | 0 |
| Criteri non equivalenti | 0 | 0 |
| Aiuti, scenari appaiati (totale / mediana) | 3 / 0 | 12 / 1 |
| Errori, scenari appaiati (totale / mediana) | 10 / 0 | 19 / 1 |
| Tempo, scenari completati senza aiuto da entrambe (mediana s) (n = 4) | 53.5 | 35.5 |
| Più veloce in (stessi scenari) | 0 | 4 (pari 0) |

Solo dati descrittivi: nessun test, nessuna classifica, nessun punteggio combinato.

## Scenario per scenario

| Scenario | Impronta | A | B | Appaiato |
|---|---|---|---|---|
| TF-S01 | `42f03567be8a` | senza aiuto · aiuti 0 · err. 0 · 40 s | senza aiuto · aiuti 0 · err. 0 · 31 s | sì |
| TF-S02 | `db32ff1e7449` | senza aiuto · aiuti 0 · err. 1 · 44 s | con aiuto · aiuti 1 · err. 1 · 37 s | sì |
| TF-S03 | `19779509313f` | senza aiuto · aiuti 0 · err. 0 · 52 s | senza aiuto · aiuti 0 · err. 1 · 35 s | sì |
| TF-S04 | `cfad4e6a80f3` | senza aiuto · aiuti 0 · err. 0 · 47 s | non completato · aiuti 1 · err. 3 · 90 s | sì |
| TF-S05 | `4970f2b24d61` | senza aiuto · aiuti 0 · err. 2 · 61 s | senza aiuto · aiuti 0 · err. 1 · 42 s | sì |
| TF-S06 | `af99021f66c0` | senza aiuto · aiuti 0 · err. 0 · 39 s | con aiuto · aiuti 2 · err. 2 · 48 s | sì |
| TF-S07 | `2f49fd9031b8` | senza aiuto · aiuti 0 · err. 1 · 58 s | con aiuto · aiuti 1 · err. 2 · 45 s | sì |
| TF-S08 | `7ffad4f1bf37` | senza aiuto · aiuti 0 · err. 0 · 43 s | non completato · aiuti 0 · err. 2 · 95 s | sì |
| TF-S09 | `31028dc4013a` | senza aiuto · aiuti 0 · err. 0 · 49 s | con aiuto · aiuti 1 · err. 1 · 40 s | sì |
| TF-S10 | `b80964488520` | senza aiuto · aiuti 0 · err. 0 · 55 s | senza aiuto · aiuti 0 · err. 0 · 36 s | sì |
| TF-S11 | `52f96a9e720d` | senza aiuto · aiuti 0 · err. 1 · 46 s | con aiuto · aiuti 2 · err. 1 · 51 s | sì |
| TF-S12 | `96854e4b0234` | senza aiuto · aiuti 0 · err. 0 · 50 s | con aiuto · aiuti 1 · err. 0 · 39 s | sì |
| TF-S13 | `17bc3a2f7a7c` | con aiuto · aiuti 1 · err. 2 · 80 s | senza aiuto · aiuti 0 · err. 1 · 44 s | sì |
| TF-S14 | `2fdeb4f7012f` | non completato · aiuti 2 · err. 3 · 120 s | non completato · aiuti 3 · err. 4 · 130 s | sì |

Note:
- TF-S04 / B: TEST_FITTIZIO_nota_04
- TF-S08 / B: TEST_FITTIZIO_nota_08
- TF-S14 / A: TEST_FITTIZIO_nota_14
- TF-S14 / B: TEST_FITTIZIO_nota_14

## Integrità

- Regole: min_pairs = 10, max_excluded_share = 0.2, alpha = 0.05
- Piano: `plan.toml`, SHA-256 `8fc2bd8dfd7884af69c578cf27ec18e708ecc5d814542d090dd78126a0430e9e`
- Esecuzioni: `runs.csv`, SHA-256 `e24622eee8b1ebbb04418ecb20ff428fca65cf23b70affd0058f20ecaa36a56a`
- Report generato da variant-judge 0.1.1. Nessuna data di generazione: stessi input, stessi byte.
