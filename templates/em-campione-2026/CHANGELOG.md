# Changelog — em-campione-2026

## 1.0.1 — 2026-12-15

MICRO-DM3 (punto 2): il `pattern` del nome passa da «Campione {numero}» a «{numero}». È il nome che `s3dgraphy.sampling.add_sample` dà al SampleNode (name = number) e quello che la casella CAMPIONATURE della US ICCD 6.0.0 cita: così la US e questa scheda trovano lo stesso nodo invece di farne due. PATCH: campi, tipi e verdetti non cambiano, un record 1.0.0 si rilegge uguale; la 1.0.0 resta in dist/ per chi l'avesse letta.

## 1.0.0 — 2026-12-15

Prima lettura (s3Dgraphy MICRO-DM1, decisioni di E.D. del 15 dic 2026, ore 15:25). Preparata in s3Dgraphy/.claude/wip/reports/DM1-per-templates/; compilata contro lo snapshot di s3Dgraphy con node datamodel 1.6.75, connections 1.6.72, qualia 1.6.27. Con il MICRO-DM2 (decisione di E.D. del 15 dic 2026, ore 16:55), prima della pubblicazione: il campo `unita` si chiama «unità, taglio o reperto di provenienza» e la nota dice che `sampled_from` ammette anche SF e RSF, non le unità virtuali.
