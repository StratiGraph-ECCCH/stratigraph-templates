"""THE PHRASEBOOK: what can be asked in the field, and the tools that answer it.

Decided by E.D. on 13 December 2026 (NIGHT MCP2). The phrasebook lives HERE,
beside the sheets and the vocabularies, because this repository is the one place
that says what can be recorded on an excavation — and what can be *said* is the
same question asked out loud. Three files in ``phrasebook/``:

* ``families.csv`` — the twelve families of commands (F01–F12), with the tools
  of each and whether the family is available, unavailable (and why) or not a
  tool at all;
* ``tools.yaml`` — the catalogue of the typed tools a StratiGraph node offers to
  an assistant: fields, closed values, risk, readback by language, checks, and
  the generic operations a proposal is made of;
* ``phrases.csv`` — the phrases of T7.3 (v0.1: the 276 the partners read), each
  with the tool it calls, the slots of that tool, and whether a person has
  verified it (``status``: proposed | verified; ``verified_by``: an ORCID iD).

``stratigraph-templates phrasebook-build`` checks the three against each other,
against the reference sheet and against the registry snapshot of s3Dgraphy, and
writes ``dist/phrasebook/``: ``tools.json`` (the catalogue with the TERMS of its
closed vocabularies inside, so that a reader needs neither rdflib nor this
repository) and ``phrases.json``. The server vendors that folder with its
``sync-phrasebook.sh`` — the same road the compiled sheets take to StratiField.

Rule of 30 November 2026, kept here: no person's name and no audio in this
repository. A phrase is text; who read it aloud stays in the project's folders.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from .registry import REPO_ROOT, SNAPSHOT_PATH

PHRASEBOOK_DIR = REPO_ROOT / "phrasebook"
DIST_DIR = REPO_ROOT / "dist" / "phrasebook"
SCHEDE_DIST = REPO_ROOT / "dist" / "schede"

FORMAT = "stratigraph-templates/phrasebook"
FORMAT_VERSION = "1"

RISKS = ("read", "normal", "delicate")
TOOL_STATUS = ("available", "unavailable")
FAMILY_STATUS = ("available", "unavailable", "not_a_tool")
PHRASE_STATUS = ("proposed", "verified")
FIELD_TYPES = ("text", "longtext", "integer", "number", "choice", "term",
               "unit_ref", "object_ref")
LISTS = ("unit_kinds", "relations", "quantities", "correctable")
#: the languages a readback is written in today; a tool missing one is refused
READBACK_LANGUAGES = ("en", "it")
DIRECTIONS = ("forward", "swap", "symmetric")
OPS = ("add_node", "update_field", "remove_node", "add_edge", "remove_edge")

_ORCID = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
_VERSION = re.compile(r"^\d+\.\d+\.\d+$")


class PhrasebookError(ValueError):
    """The phrasebook does not hold together. Carries every problem found."""

    def __init__(self, problems: List[str]):
        super().__init__("the phrasebook does not hold together:\n  "
                         + "\n  ".join(problems))
        self.problems = problems


# ── reading ─────────────────────────────────────────────────────────────────

def _csv(path: Path) -> List[Dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load(root: Path = PHRASEBOOK_DIR) -> Dict[str, Any]:
    catalogue = yaml.safe_load((root / "tools.yaml").read_text(encoding="utf-8"))
    return {"catalogue": catalogue,
            "families": _csv(root / "families.csv"),
            "phrases": _csv(root / "phrases.csv")}


def _orcid_ok(value: str) -> bool:
    """The ISO 7064 11,2 check digit, as `app/accredited.py` of the server."""
    if not _ORCID.match(value or ""):
        return False
    digits = value.replace("-", "")
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    check = (12 - total % 11) % 11
    return digits[-1] == ("X" if check == 10 else str(check))


def _sheet_fields(sheet: Dict[str, Any]) -> set:
    """Every box id a compiled sheet declares (anything with an id and a type)."""
    found: set = set()

    def walk(x: Any) -> None:
        if isinstance(x, dict):
            if isinstance(x.get("id"), str) and "type" in x:
                found.add(x["id"])
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(sheet.get("visual"))
    found.update((sheet.get("recipe") or {}).get("fields") or {})
    return found


def _latest_sheets(schede_dir: Path = SCHEDE_DIST) -> Dict[str, Tuple[str, Dict[str, Any]]]:
    """``{sheet id: (version, compiled doc)}`` — the newest version of each."""
    index_path = schede_dir / "index.json"
    if not index_path.is_file():
        return {}
    index = json.loads(index_path.read_text(encoding="utf-8"))
    out: Dict[str, Tuple[str, Dict[str, Any]]] = {}
    for sid, entry in (index.get("schede") or {}).items():
        versions = entry.get("versions") or {}
        if not versions:
            continue
        newest = sorted(versions, key=lambda v: tuple(int(p) for p in v.split(".")
                                                      if p.isdigit()))[-1]
        doc = json.loads((schede_dir / versions[newest]["path"]).read_text(encoding="utf-8"))
        out[sid] = (newest, doc)
    return out


# ── checking ────────────────────────────────────────────────────────────────

def check(book: Dict[str, Any], *, snapshot: Optional[Dict[str, Any]] = None,
          sheets: Optional[Dict[str, Tuple[str, Dict[str, Any]]]] = None,
          known_schemes: Optional[set] = None) -> List[str]:
    """Every problem, as a sentence. An empty list is a phrasebook that holds."""
    problems: List[str] = []
    cat = book["catalogue"] or {}
    version = str(cat.get("phrasebook_version") or "")
    if not _VERSION.match(version):
        problems.append(f"phrasebook_version {version!r} is written 0.1.0")

    families = {f["family_id"]: f for f in book["families"]}
    for fid, fam in families.items():
        if fam.get("status") not in FAMILY_STATUS:
            problems.append(f"family {fid}: status is one of {FAMILY_STATUS}")
        if fam.get("status") in ("unavailable", "not_a_tool") and not (
                fam.get("reason_en") and fam.get("reason_it")):
            problems.append(f"family {fid}: a family that is not available says why, "
                            f"in en and it")

    node_types = set((snapshot or {}).get("node_types") or [])
    edge_types = set((snapshot or {}).get("edge_types") or [])
    for label, node_type in (cat.get("unit_kinds") or {}).items():
        if node_types and node_type not in node_types:
            problems.append(f"unit_kinds: {label} → {node_type}, which s3Dgraphy does not declare")
    rel_ids = set()
    for rel in cat.get("relations") or []:
        rel_ids.add(rel.get("id"))
        if rel.get("direction") not in DIRECTIONS:
            problems.append(f"relation {rel.get('id')}: direction is one of {DIRECTIONS}")
        if edge_types and rel.get("edge_type") not in edge_types:
            problems.append(f"relation {rel.get('id')}: {rel.get('edge_type')} is not an "
                            f"edge type of s3Dgraphy")
        for lang in READBACK_LANGUAGES:
            if not rel.get(lang):
                problems.append(f"relation {rel.get('id')}: no words in {lang}")
    correctable = {c["id"]: c for c in cat.get("correctable") or []}
    for c in correctable.values():
        if c.get("scheme") and known_schemes is not None and c["scheme"] not in known_schemes:
            problems.append(f"correctable {c['id']}: scheme {c['scheme']} is not in vocabularies/")

    ref_sheet = str(cat.get("reference_sheet") or "")
    ref_fields: Optional[set] = None
    if sheets is not None:
        if ref_sheet not in sheets:
            problems.append(f"reference_sheet {ref_sheet!r} is not compiled in dist/schede")
        else:
            ref_fields = _sheet_fields(sheets[ref_sheet][1])

    names = set()
    tool_names = set()
    for tool in cat.get("tools") or []:
        name = str(tool.get("name") or "")
        where = f"tool {name or '?'}"
        if not re.match(r"^[a-z][a-z0-9_]{2,47}$", name):
            problems.append(f"{where}: a name is snake_case, 3 to 48 characters")
        if name in names:
            problems.append(f"{where}: twice in the catalogue")
        names.add(name)
        tool_names.add(name)
        if tool.get("family") not in families:
            problems.append(f"{where}: family {tool.get('family')!r} is not in families.csv")
        if tool.get("status") not in TOOL_STATUS:
            problems.append(f"{where}: status is one of {TOOL_STATUS}")
        if tool.get("status") == "unavailable":
            reason = tool.get("reason") or {}
            if not all(reason.get(lang) for lang in READBACK_LANGUAGES):
                problems.append(f"{where}: an unavailable tool says why, in "
                                f"{', '.join(READBACK_LANGUAGES)}")
        if tool.get("risk") not in RISKS:
            problems.append(f"{where}: risk is one of {RISKS}")
        if tool.get("escalates") not in (None, "on_overwrite"):
            problems.append(f"{where}: escalates is on_overwrite or absent")
        for op in tool.get("emits") or []:
            if op not in OPS:
                problems.append(f"{where}: emits {op!r}, not a generic operation ({OPS})")
        if tool.get("risk") == "read" and tool.get("emits"):
            problems.append(f"{where}: a read tool emits no operation")
        for lang in READBACK_LANGUAGES:
            if lang not in (tool.get("readback") or {}):
                problems.append(f"{where}: no readback in {lang}")
            if lang not in (tool.get("summary") or {}):
                problems.append(f"{where}: no summary in {lang}")
        for field in tool.get("fields") or []:
            fname = field.get("name")
            if field.get("type") not in FIELD_TYPES:
                problems.append(f"{where}.{fname}: type is one of {FIELD_TYPES}")
            if field.get("type") == "choice" and not (field.get("from") in LISTS
                                                      or field.get("values")):
                problems.append(f"{where}.{fname}: a choice names `from:` one of {LISTS} "
                                f"or lists its `values:`")
            if field.get("type") == "term":
                scheme = field.get("scheme")
                if not scheme:
                    problems.append(f"{where}.{fname}: a term names its `scheme:`")
                elif known_schemes is not None and scheme not in known_schemes:
                    problems.append(f"{where}.{fname}: scheme {scheme} is not in vocabularies/")
            if field.get("correctable") and field["correctable"] not in correctable:
                problems.append(f"{where}.{fname}: correctable {field['correctable']!r} "
                                f"is not in the list")
        # ON WHICH SHEET ITS BOXES LIVE. The reference sheet by default — most
        # tools write into the record of a unit — and `sheet:` when a tool
        # writes into another one, or into more than one: a tool for a find, or
        # for the counts of a bag, names boxes that a unit's record does not
        # have (E.D., 15 Dec 2026). Which sheets those are is said in the
        # definitions, never here.
        if sheets is not None and tool.get("status") == "available":
            declared = tool.get("sheet") or ref_sheet
            wanted_sheets = [declared] if isinstance(declared, str) else list(declared)
            allowed: set = set()
            for sid in wanted_sheets:
                if sid not in sheets:
                    problems.append(f"{where}: sheet {sid!r} is not compiled in dist/schede")
                else:
                    allowed |= _sheet_fields(sheets[sid][1])
            if allowed:
                missing = [f for f in tool.get("sheet_fields") or [] if f not in allowed]
                if missing:
                    problems.append(f"{where}: {' and '.join(wanted_sheets)} has no box "
                                    f"{', '.join(missing)}")

    for fam in families.values():
        for tname in (fam.get("tools") or "").split():
            if tname not in tool_names:
                problems.append(f"family {fam['family_id']}: tool {tname} is not in the catalogue")

    seen = set()
    for row in book["phrases"]:
        # ONE PHRASE, SEVERAL READINGS: the same id in the same language is the
        # same phrase translated by two partners (S1/it from two speakers of
        # CS01), and both stay. The same text twice is a copy, and is refused.
        key = (row.get("phrase_id"), row.get("language"), row.get("text"))
        where = f"phrase {key[0]}/{key[1]}"
        if key in seen:
            problems.append(f"{where}: the same text twice")
        seen.add(key)
        if row.get("status") not in PHRASE_STATUS:
            problems.append(f"{where}: status is one of {PHRASE_STATUS}")
        if row.get("status") == "verified" and not _orcid_ok(row.get("verified_by") or ""):
            problems.append(f"{where}: a verified phrase names who verified it (an ORCID iD "
                            f"with its check digit)")
        if row.get("verified_by") and not _orcid_ok(row["verified_by"]):
            problems.append(f"{where}: verified_by {row['verified_by']!r} is not an ORCID iD")
        for tname in (row.get("tool") or "").split("|"):
            if tname and tname not in tool_names:
                problems.append(f"{where}: tool {tname} is not in the catalogue")
        fam = row.get("primary_family") or ""
        if fam and fam not in families:
            problems.append(f"{where}: family {fam} is not in families.csv")
    return problems


# ── compiling ───────────────────────────────────────────────────────────────

def _terms(vocab: Any, scheme: str) -> Dict[str, Any]:
    """The terms a closed field accepts, read from the scheme that answers for it
    (the provisional module, while the authority has not published)."""
    effective = vocab.effective(scheme)
    concepts = vocab.concepts(effective)
    alts = vocab.alt_labels(effective) if hasattr(vocab, "alt_labels") else {}
    return {"scheme": scheme, "answered_by": effective,
            "terms": [{"concept": uri, "labels": dict(sorted(labels.items())),
                       "alt": alts.get(uri, {})}
                      for uri, labels in sorted(concepts.items())]}


def compile_book(book: Dict[str, Any], *, vocab: Any = None,
                 sheets: Optional[Dict[str, Tuple[str, Dict[str, Any]]]] = None
                 ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """``(tools.json, phrases.json)`` — self-sufficient: the terms are inside."""
    cat = json.loads(json.dumps(book["catalogue"]))      # a copy, plain types
    vocabularies: Dict[str, Any] = {}

    def term_block(scheme: str) -> None:
        if scheme and scheme not in vocabularies and vocab is not None:
            vocabularies[scheme] = _terms(vocab, scheme)

    for c in cat.get("correctable") or []:
        term_block(c.get("scheme") or "")
    for tool in cat.get("tools") or []:
        for field in tool.get("fields") or []:
            if field.get("type") == "term":
                term_block(field.get("scheme") or "")
        # on which compiled sheets this tool can be offered: those with every box
        if sheets is not None:
            wanted = tool.get("sheet_fields") or []
            tool["sheets"] = sorted(sid for sid, (_v, doc) in sheets.items()
                                    if all(f in _sheet_fields(doc) for f in wanted))

    families = []
    for fam in book["families"]:
        families.append({"id": fam["family_id"], "name": fam["family"],
                         "mode": fam.get("mode") or "",
                         "intents": (fam.get("intents") or "").split(),
                         "tools": (fam.get("tools") or "").split(),
                         "status": fam.get("status") or "",
                         "reason": {"en": fam.get("reason_en") or "",
                                    "it": fam.get("reason_it") or ""},
                         "languages": (fam.get("languages") or "").split()})

    phrases = [{"id": row["phrase_id"], "language": row["language"], "text": row["text"],
                "family": row.get("primary_family") or "",
                "intents": [i for i in (row.get("intents") or "").split("|") if i],
                "tool": [t for t in (row.get("tool") or "").split("|") if t],
                "status": row.get("status") or "proposed",
                "verified_by": row.get("verified_by") or ""}
               for row in book["phrases"]]
    languages = sorted({p["language"] for p in phrases})

    body = {"phrasebook_version": str(cat.get("phrasebook_version")),
            "reference_sheet": cat.get("reference_sheet"),
            "unit_kinds": cat.get("unit_kinds") or {},
            "relations": cat.get("relations") or [],
            "quantities": cat.get("quantities") or [],
            "correctable": cat.get("correctable") or [],
            "vocabularies": vocabularies,
            "families": families,
            "tools": cat.get("tools") or [],
            "phrases": {"count": len(phrases), "languages": languages,
                        "verified": sum(1 for p in phrases if p["status"] == "verified")}}
    digest = "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False)
                                        .encode("utf-8")).hexdigest()
    tools_json = {"format": FORMAT, "format_version": FORMAT_VERSION,
                  "digest": digest, **body}
    return tools_json, phrases


def build(out: Path = DIST_DIR, root: Path = PHRASEBOOK_DIR) -> Dict[str, Any]:
    """Check, then write ``tools.json`` and ``phrases.json`` into ``out``.

    Raises :class:`PhrasebookError` with every problem; nothing is written then.
    """
    from .vocab import Vocabularies

    book = load(root)
    snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    sheets = _latest_sheets()
    vocab = Vocabularies.load()
    problems = check(book, snapshot=snapshot, sheets=sheets,
                     known_schemes=vocab.scheme_ids())
    if problems:
        raise PhrasebookError(problems)
    tools_json, phrases = compile_book(book, vocab=vocab, sheets=sheets)
    out.mkdir(parents=True, exist_ok=True)
    (out / "tools.json").write_text(json.dumps(tools_json, ensure_ascii=False, indent=1,
                                               sort_keys=False) + "\n", encoding="utf-8")
    (out / "phrases.json").write_text(json.dumps(phrases, ensure_ascii=False, indent=1)
                                      + "\n", encoding="utf-8")
    return tools_json
