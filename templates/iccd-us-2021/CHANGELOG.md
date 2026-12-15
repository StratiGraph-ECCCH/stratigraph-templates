# ICCD US 2021 — the versions of this definition

The version of the DEFINITION (SPEC §1.1), not of the standard (`standard.version`
stays «2021»). Old versions stay in `dist/schede/iccd-us-2021/`: a record
compiled with one of them is read back with that one (SPEC §9.4).

## 6.0.0 — 15 December 2026 · the samples enter the graph

Decided by E.D. on 15 December 2026 (MICRO-DM3, point 2). CAMPIONATURE was
`none` with `blocked_on` «CRMsci S13_Sample — un campione di terreno non è un
Special Find» (EM_design_setaccio-US §1): s3Dgraphy now declares the
`SampleNode` (crmsci:S13, node datamodel 1.6.75) and the edge `sampled_from`
(connections 1.6.71–1.6.72, MICRO-DM1 and DM2). MAJOR: the value of
CAMPIONATURE goes from a text to a list, so a record 5.0.0 would read back
differently.

- **CAMPIONATURE is the list of the sample NUMBERS** taken from the unit
  (`type: record_ref_list`, `recorded_in: trench`: the number is written on the
  container when the sample is taken).
- **One SampleNode per row**, found by name or created (`verdict: node`,
  `node_type: SampleNode`), and the edge `sampled_from` from the sample to the
  unit (`direction: incoming`: the canonical edge leaves the sample). The same
  edge and the same name as the sheet `em-campione-2026`, which writes the rest
  of the sample (planned analysis, quantity, the taking): a US that says
  «FN26/M/14» and the sample sheet FN26/M/14 meet on one node.
- The datamodel admits `sampled_from` from a sample to a US and to a USN, the
  two node types this sheet's POSITIVA/NEGATIVA decides; in RDF the edge is
  em:sampledFrom, and the projection writes the taking as a crmsci:S2 (O3
  towards the unit).
- What the 5.0.0 text said beside the numbers (the analysis, the weight) has
  no box here any more: it goes on the sample sheet. The example
  `examples/us-3014-demo.yaml` moves its two samples to numbers and says so.
- The blocked fields are two: `ente_responsabile`, `ufficio_mic` (SPEC §2.2
  says so, in English and in Italian).

**For StratiField** (and EMStudio): CAMPIONATURE is a LIST of sample numbers;
reading back, a SampleNode with `sampled_from` towards the unit goes to a row
with its name. A record 5.0.0 is read with 5.0.0 (SPEC §9.4).

## 5.0.0 — 4 December 2026 · the colour read moist or dry

Decided by E.D. on 4 December 2026 (MICRO il colore letto umido o asciutto):
the condition a colour was read in is a field of the PropertyNode — form (b)
of the report «i suggerimenti, i vocabolari e l'interpretazione», decision 3.
There stays ONE quale `color`; no `color_moist` / `color_dry`. MAJOR: the
value of COLORE goes from one term to a list, so a record 4.1.0 would read
back differently.

- **COLORE is a list of readings** (`type: term_list`, `repeatable: true`):
  each row a value (a term of iccd-us-colore / em-us-colore, or a Munsell
  reading as a word) and its condition, `reading_condition: moist | dry`, a
  concept key of the new module **em-reading-condition** 0.1.0
  (ExtendedMatrix/vocabularies; «umido» / «asciutto», with «bagnato»,
  «secco», «allo stato umido», «allo stato asciutto» as altLabels).
- **One PropertyNode `color` per row**, carrying `data.reading_condition`
  (s3Dgraphy node datamodel 1.6.58, qualia 1.6.22): the new binding key
  `row_element: {reading_condition: {scheme: em-reading-condition}}` (SPEC
  §2.4). The recipe puts `reading_condition: $item.reading_condition` in the
  node's data and says it in `property.row_element`. The moist and the dry
  colour of one unit are two nodes a reader tells apart; the s3Dgraphy merger
  never merges them.
- `template.vocabularies` gains em-reading-condition.
- The printed sheet shows the condition beside each value: «bruno chiaro
  (10YR 6/3) (asciutto)».
- A row without a condition is a colour whose condition is not said: no key
  is written.
- This closes the «Not done» of 4.1.0 below.

**For StratiField** (and EMStudio): a COLORE value is now a LIST. The phrase
kit's A28 («… allo stato umido è …; allo stato asciutto è …») gives two rows,
each with its condition, and two PropertyNodes `color`; reading back, a
PropertyNode `color` goes to the row of its `data.reading_condition`. A
record 4.1.0 (one term) is read with 4.1.0 (SPEC §9.4); a reader that migrates
it makes it a list of one row without a condition.

The snapshot of the datamodel was re-taken from the s3Dgraphy checkout next
door (node datamodel 1.6.58, qualia 1.6.22), not from PyPI: no s3dgraphy dev
with them is published yet.

## 4.1.0 — 4 December 2026 · an interpretation without a definition

Decided by E.D. on 30 November 2026: an interpretation without a definition is
accepted. MINOR: a record 4.0.0 reads back the same; what 4.0.0 refused now
lands.

- **INTERPRETAZIONE** keeps its place when there is a definition: the
  description of the PropertyNode `definition` (4.0.0, unchanged).
- **Without a definition** (`fallback_property: interpretation`, SPEC §2.6)
  it writes a PropertyNode `interpretation` on the unit, its text in
  `description` and `data.value`: the node s3Dgraphy (`s3dgraphy.definition`)
  already reads as the interpretation «when the definition has none». The
  recipe says it in the entry's `fallback` (`when:
  unresolved:$field.definizione.prop`, `moves_to_host: true`): when the
  definition is written, the text moves onto its description and that node
  is removed.
- **Why not a `definition` with an empty value**, which would keep one node:
  s3dgraphy.definition reads a description without a value as the
  DEFINITION (the EM writer keeps the value in the description), so the
  interpretation would be read as what the unit is. Changing that reader is
  a decision for s3Dgraphy, not taken here.
- The provisional modules em-us-definizione, em-us-colore, em-us-consistenza
  and em-us-affidabilita are 0.1.1 (their `skos:altLabel`): the header of the
  compiled sheet names their version, so it changes with them.
- **Not done: the colour read moist and dry.** COLORE stays one term. The
  datamodel has one quale for it (`color`) and nothing on a PropertyNode that
  says the state of the sample a reading was taken on; two `color`
  PropertyNodes without a discriminant would be the «undecided» SPEC §2.4
  forbids. It needs, in s3Dgraphy, either two qualia (`color_moist`,
  `color_dry`, as the elevation qualia tell QUOTE's rows apart) or a node
  element of PropertyNode for the reading condition; then COLORE becomes a
  list of readings that `accepts` them, like QUOTE.

**For StratiField** (and EMStudio): execute `fallback` when
`$field.definizione.prop` does not resolve, instead of refusing; when the
definition is written and the unit carries the fallback node, move its text
onto the definition's description and remove it.

## 4.0.0 — 17 November 2026 · the definition is the property

Correction of E.D. on 17 November 2026 (MICRO-K-DEFINIZIONE-E-PASSI §A), which
withdraws the reading of MICRO-J §C. MAJOR: a record 3.0.0 would read
differently — DEFINIZIONE and INTERPRETAZIONE land elsewhere.

- **DEFINIZIONE** is the immediate explanation of what the unit is
  («fondazione in opera cementizia»): type `text`, the VALUE of the PropertyNode
  `definition` (as in the EM GraphML templates, 99 in TempluMare v10), with its
  chain. It was the term of the node element `data.definition` (1.0.1–3.0.0),
  now deprecated in s3Dgraphy (nodes 1.6.48). A term of iccd-us-definizione
  (em-us-definizione provisionally) MAY classify it on the same PropertyNode
  (`concept_scheme`, `data.concept`): one thing, labelled (SPEC §2.6).
- **INTERPRETAZIONE** is the DESCRIPTION of that same PropertyNode
  (`attaches_to: property:definition`, `property_name: description`): an
  `update_field` on the node DEFINIZIONE mints, after it. It was a PropertyNode
  `interpretation` of its own (1.0.0–3.0.0), still read back.
- **DESCRIZIONE** does not change: the unit's own description.
- Recipe numbers unchanged (`add_node` 36, `add_edge` 50, `update_field` 5,
  open 0): DEFINIZIONE now mints, INTERPRETAZIONE now updates.

**For StratiField** (not touched): its executor must resolve
`$field.definizione.prop` for INTERPRETAZIONE (the PropertyNode DEFINIZIONE
minted, or the unit's existing `definition`) and refuse INTERPRETAZIONE without
a definition; its reader (`values_from_graph`) reads DEFINIZIONE from the value
of the PropertyNode `definition` (the element `data.definition` only when there
is none), INTERPRETAZIONE from its description when it differs from the value,
else from an old PropertyNode `interpretation`.

## 3.0.0 — 17 November 2026 · the sheet says where it writes

Decided by E.D. on 17 November 2026 (MICRO-J-SCHEDA-SPEC-VOCABOLARI §B), on the
seven proposals that EMStudio's «Scheda» left after reading TempluMare v10
(MICRO-G-SCHEDE §11). MAJOR: a record 2.0.1 would read differently — verdicts
changed (AMBIENTE), boxes now land where they landed nowhere (ANNO, the dates),
the responsibles hang on the acts and not on the unit.

- **MISURE** declares the qualia it accepts (`accepts`): the ten dimensional
  qualia of the datamodel (height, width, depth, diameter, length, thickness,
  weight, volume, area, circumference). **QUOTE** declares the eight elevation
  qualia. A PropertyNode `height` is MISURE's without a sign. (SPEC §2.4)
- **FASE is the sub-epoch of PERIODO** (`sub_epoch_of: periodo`): PERIODO reads
  the parent epoch, FASE the child (`has_sub_epoch`). With FASE written the unit
  has_first_epoch the phase; the period is reached through has_sub_epoch.
- **The context boxes** are told apart by the place type the datamodel already
  has, LocationNodeGroup `kind` + `level` (`where`): LOCALITÀ
  `{toponym, sito}`, AREA / SAGGIO / SETTORE / QUADRATO `{study, <level>}`.
  **AMBIENTE** moves from FunctionalUnitNodeGroup (`is_in_functional_unit`) to
  a LocationNodeGroup `{functional, ambiente}` (`is_in_location`): a room is a
  place that answers «where» — the datamodel's own words for kind functional,
  and pyArchInit's `ambient` — while IDENTIFICATIVO keeps the Functional Unit
  alone. The level names are the module em-place-level.
- **The acts are defined** (`anchors`, SPEC §2.5): excavation (ANNO,
  RESPONSABILE SCIENTIFICO), field recording (DATA RILEVAMENTO, RESPONSABILE
  COMPILAZIONE), revision (DATA RIELABORAZIONE, RESPONSABILE RIELABORAZIONE).
  Each is an ActivityNodeGroup with `data.act_kind` (em-documentation-act),
  `data.act_start` and `has_author`; the unit is_in_activity of it. ANNO and the
  two dates are `act_start` of their act (they were `campaign_year`,
  `field_recording_date`, `revision_date` on anchors nobody defined, and landed
  nowhere); the three responsibles are authors of the act, not of the unit.
  The excavation act is shared by the units of one year.
- **Documents and finds are cited by name** (`find`): PIANTE, PROSPETTI,
  SEZIONI, FOTOGRAFIE `[name, url]` — a D.nn is found, never created by the
  sheet; a path still creates its document; RIFERIMENTI TABELLE MATERIALI
  `[name]`.
- **The record status** lands on the unit (`record_status`, SPEC §5):
  `data.record_status` = from_field | revised (em-record-status).
- The vocabularies list names em-place-level, em-documentation-act and
  em-record-status, so a reader vendors their labels.
- Nothing changes in the visual half: same boxes, labels, sheet.

## 2.0.1 — 1 October 2026

The definition does not change by a line; the compiled form does: the RDF
extension of an edge carries its guard (`riferimenti_tabelle_materiali`, AP21i
only into a US). PATCH.

## 2.0.0 — 28 September 2026

The nature of the formation (`formazione_natura`) passes from the unregistered
property name `formation_mode` to the datamodel's qualia `origin_type`
[natural, artificial]. MAJOR.

## 1.0.2 — 27 September 2026

The five vocabulary boxes CARRY CONCEPTS: the iccd-us-* schemes stay the norm,
only declared, and the em-us-* modules answer for them provisionally (SPEC §3.2).
PATCH.

## 1.0.1 — 21 October 2026

DEFINIZIONE becomes the node element `definition` (it was `vocabulary` without
a qualia: a required box that entered the graph by no door).

## 1.0.0 — 17 October 2026

The reading measured by the audit (a4b5365), the first a program compiles and
consumes.
