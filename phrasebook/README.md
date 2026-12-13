# phrasebook/ — what can be asked in the field

The phrasebook is the one place that says what a person on an excavation can ask
a StratiGraph node to do, by voice or through an assistant. It sits beside
`vocabularies/` and `templates/` because it answers the same question as they do,
asked out loud. Decided by E.D. on 13 December 2026.

`phrasebook_version: 0.1.0` is declared in `tools.yaml`. Version 0.1 holds the 276
phrases of T7.3 that the partners have already read aloud.

| File | What it holds |
| --- | --- |
| `families.csv` | The twelve families of commands, F01–F12, with the tools of each and whether the family is `available`, `unavailable` (with the reason) or `not_a_tool`. |
| `tools.yaml` | The catalogue of the typed tools a node offers: fields and their types, closed values (from the vocabularies of this repository), the risk class, the readback sentence by language, the checks made before a proposal, and the generic operations the proposal is made of. |
| `phrases.csv` | The phrases, with the columns of the T7.3 table plus `tool` (the tool the phrase calls), `slots` (the fields of that tool), `status` (`proposed` or `verified`) and `verified_by` (the ORCID iD of whoever verified it). |

## How it travels

```
.venv/bin/stratigraph-templates phrasebook-build        # → dist/phrasebook/tools.json + phrases.json
.venv/bin/stratigraph-templates phrasebook-build --check
```

The build checks the three files against each other, against the reference sheet
(`iccd-us-2021`) and against the registry snapshot of s3Dgraphy, and writes the
catalogue with the terms of its closed vocabularies inside. StratiGraph Server
vendors `dist/phrasebook/` with its `sync-phrasebook.sh`, the same road the
compiled sheets take to StratiField.

## Two levels

The common phrasebook travels with this package. A node can keep its own phrases
for one excavation or one community in a local folder (`EM_PHRASEBOOK_DIR`, a
`phrases.csv` with the same columns). The node counts them and declares the
number; good local phrases come back here as proposals.

## Rules

- **No person's name and no audio in this repository** (rule of 30 November 2026).
  A phrase is text. Who read it aloud stays in the project's folders. One source
  file name carried a speaker's initials, which are written `<initials>` here.
- A phrase becomes `verified` only when a person who answers for it signs it with
  their ORCID iD. The build refuses a `verified` phrase without one.
- A readback is written in a language by a person who answers for that language.
  Today the readbacks are in English and Italian.
- No git tag without E.D.: everything stays on `main`.
