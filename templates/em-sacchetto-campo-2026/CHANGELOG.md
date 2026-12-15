# Changelog — em-sacchetto-campo-2026

## 1.1.0 — 2026-12-15

MICRO-DM3 (punto 3, E.D. 15 dic 2026): CONTENITORE passa da `none` con `blocked_on` a verdetto pieno (`property`, `property_name: container`). Il compilatore ora copia un campo del record come row_element sulle righe di una tabella ripetuta: CONTEGGI dichiara `row_element: {container: {from_field: contenitore}}` e ogni PropertyNode `finds_count` nasce con `data.container: $values.contenitore`, la stessa forma di `s3dgraphy.sampling.add_count`. La casella non ha passi suoi (`into_rows_of: conteggi`). MINOR: un record 1.0.0 si rilegge uguale; la 1.0.0 resta in dist/.

## 1.0.0 — 2026-12-15

Prima lettura (s3Dgraphy MICRO-DM1, decisioni di E.D. del 15 dic 2026, ore 15:25). Preparata in s3Dgraphy/.claude/wip/reports/DM1-per-templates/; compilata contro lo snapshot di s3Dgraphy con node datamodel 1.6.75, connections 1.6.71, qualia 1.6.27.
