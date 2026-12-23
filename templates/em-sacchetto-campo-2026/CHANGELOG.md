# Changelog — em-sacchetto-campo-2026

## 1.2.0 — 2026-12-23

MICRO «il sacchetto nodo in StratiField» (E.D. 23 dic 2026, dopo s3Dgraphy 1.6.0.dev233): il sacchetto è un nodo. CONTENITORE passa da `property` (`data.container` su ogni conteggio) a `node`: un `FindsBagNode` col numero del cartellino come nome, `collected_from` l'unità, cercato fra i sacchetti di quell'unità (`among: {edge_type: collected_from}`) e uno per record (`per_record: true`: un altro numero è un altro sacchetto, gli altri restano). CONTEGGI e OSSERVAZIONI si agganciano al sacchetto (`attaches_to: field:contenitore`): ogni `finds_count` è una proprietà del sacchetto con `data.find_class` e `data.find_part`, senza `data.container`. MINOR: caselle, tipi e valori di un record 1.1.0 restano e si rileggono uguali; cambia dove atterrano. Una stanza scritta con la 1.1.0 si porta al modello nuovo con `s3dgraphy.api.migrate_bags`. La 1.1.0 resta in dist/.

## 1.1.0 — 2026-12-15

MICRO-DM3 (punto 3, E.D. 15 dic 2026): CONTENITORE passa da `none` con `blocked_on` a verdetto pieno (`property`, `property_name: container`). Il compilatore ora copia un campo del record come row_element sulle righe di una tabella ripetuta: CONTEGGI dichiara `row_element: {container: {from_field: contenitore}}` e ogni PropertyNode `finds_count` nasce con `data.container: $values.contenitore`, la stessa forma di `s3dgraphy.sampling.add_count`. La casella non ha passi suoi (`into_rows_of: conteggi`). MINOR: un record 1.0.0 si rilegge uguale; la 1.0.0 resta in dist/.

## 1.0.0 — 2026-12-15

Prima lettura (s3Dgraphy MICRO-DM1, decisioni di E.D. del 15 dic 2026, ore 15:25). Preparata in s3Dgraphy/.claude/wip/reports/DM1-per-templates/; compilata contro lo snapshot di s3Dgraphy con node datamodel 1.6.75, connections 1.6.71, qualia 1.6.27.
