"""A field of the record copied as a row element (E.D., 15 Dec 2026, MICRO-DM3 point 3).

The bag (em-sacchetto-campo-2026 1.1.0) writes its CONTAINER once and every
count carries it: `row_element: {container: {from_field: contenitore}}` on
CONTEGGI (SPEC §2.4). Each PropertyNode `finds_count` is created with
`data.container: $values.contenitore`, beside `find_class` and `find_part` —
the shape of s3dgraphy.sampling.add_count (finds_count@container|class|part).
The CONTENITORE box writes nothing of its own: its entry says `into_rows_of`.
"""
import copy
import json
from pathlib import Path

import pytest

from stratigraph_templates.compile import compile_template
from stratigraph_templates.loader import TemplateSyntaxError, find_template, parse_template
from stratigraph_templates.validate import blocked_fields, validate_template

ROOT = Path(__file__).resolve().parents[1]
BAG = "em-sacchetto-campo-2026"


#: the 1.1.0 definition, kept as a fixture: from 1.2.0 the bag is a node
#: (E.D., 23 Dec 2026) and CONTENITORE no longer uses `from_field` — the
#: mechanism stays, and these tests read it where it was first used
BAG_1_1_0 = ROOT / "tests" / "fixtures" / "em-sacchetto-campo-2026-1.1.0.yaml"


@pytest.fixture(scope="module")
def bag():
    return find_template(str(BAG_1_1_0))


@pytest.fixture(scope="module")
def compiled(bag, reg, vocab):
    return compile_template(bag, reg, vocab)


def _field(t, fid):
    return next(f for f in t.fields if f.id == fid)


def _said(t, reg):
    return " ".join(str(p) for p in validate_template(t, reg, strict=False))


# ── the definition ───────────────────────────────────────────────────────────

def test_the_container_is_no_longer_blocked(bag, reg):
    assert bag.version == "1.1.0"
    assert blocked_fields(bag) == []
    f = _field(bag, "contenitore")
    assert f.graph.verdict == "property" and f.graph.property_name == "container"
    assert f.graph.blocked_on is None
    rows = _field(bag, "conteggi").graph
    assert rows.row_element == {"find_class": "em-find-class", "find_part": "em-find-part"}
    assert rows.row_element_from == {"container": "contenitore"}
    assert _said(bag, reg) == ""


# ── the recipe ───────────────────────────────────────────────────────────────

def test_every_count_carries_the_container(compiled):
    e = compiled["recipe"]["fields"]["conteggi"]
    assert e["each"] is True
    data = e["steps"][0]["emit"]["node"]["data"]
    assert data["container"] == "$values.contenitore"
    assert (data["find_class"], data["find_part"]) == ("$item.find_class", "$item.find_part")
    assert e["property"]["row_element"]["container"] == {
        "from_field": "contenitore", "em_json": "data.container", "from": "$values.contenitore"}
    # the two scheme elements are unchanged
    assert e["property"]["row_element"]["find_class"]["scheme"] == "em-find-class"


def test_the_container_box_writes_nothing_of_its_own(compiled):
    e = compiled["recipe"]["fields"]["contenitore"]
    assert e["verdict"] == "property" and e["steps"] == [] and e["each"] is False
    assert e["into_rows_of"] == {"field": "conteggi", "element": "container",
                                 "em_json": "data.container", "declared_on": "PropertyNode",
                                 "from": "$values.contenitore"}
    assert "blocked_on" not in e
    assert compiled["recipe"]["open"] == [o for o in compiled["recipe"]["open"]
                                          if o.get("field") != "contenitore"]


def test_the_element_is_the_datamodels():
    snap = json.loads((ROOT / "registry" / "s3dgraphy-snapshot.json").read_text(encoding="utf-8"))
    el = snap["node_elements"]["container"]
    assert el["em_json"] == "data.container" and "PropertyNode" in el["applies_to"]


def test_the_published_1_0_0_is_untouched():
    old = json.loads((ROOT / "dist/schede" / BAG / "1.0.0.json").read_text(encoding="utf-8"))
    f = old["recipe"]["fields"]
    assert f["contenitore"]["verdict"] == "none" and "blocked_on" in f["contenitore"]
    assert "container" not in f["conteggi"]["steps"][0]["emit"]["node"]["data"]
    index = json.loads((ROOT / "dist/schede/index.json").read_text(encoding="utf-8"))
    assert "1.1.0" in index["schede"][BAG]["versions"]


# ── what is refused ──────────────────────────────────────────────────────────

def _with_from(bag, **rows):
    t = copy.deepcopy(bag)
    _field(t, "conteggi").graph.row_element_from = rows
    return t


def test_a_field_that_does_not_exist_is_refused(bag, reg):
    said = _said(_with_from(bag, container="sacchetto"), reg)
    assert "from_field 'sacchetto' is not another field of this definition" in said


def test_a_list_field_is_refused(bag, reg):
    t = _with_from(bag, container="contenitore")
    _field(t, "contenitore").repeatable = True
    assert "is a list; a row takes ONE value" in _said(t, reg)


def test_the_source_must_say_where_its_value_lands(bag, reg):
    t = copy.deepcopy(bag)
    _field(t, "contenitore").graph.property_name = "bag_number"
    assert "must say where its value lands" in _said(t, reg)


def test_an_element_the_datamodel_does_not_have_is_refused(bag, reg):
    t = _with_from(bag, bag_number="contenitore")
    assert "row_element 'bag_number' is not a node element of PropertyNode" in _said(t, reg)


def test_on_a_single_value_box_it_is_refused(bag, reg):
    t = copy.deepcopy(bag)
    _field(t, "conteggi").type = "text"
    _field(t, "conteggi").repeatable = False
    assert "graph.row_element is for a list box" in _said(t, reg)


def test_the_syntax_refuses_a_scheme_and_a_field_together():
    doc = {"template": {
        "id": "x-2026", "version": "0.1.0",
        "standard": {"authority": "X", "code": "X", "version": "2026", "kind": "field_model",
                     "title": {"en": "x"}, "source": "x", "license": "CC BY 4.0"},
        "source_language": "en", "languages": ["en"],
        "identity": {"human_key": {"fields": ["n"], "pattern": "{n}"},
                     "uid": {"policy": "minted_by_creator", "opaque": True,
                             "display": "on_request", "derive_from_human_key": False},
                     "deduplication": "by_human_key_in_context"},
        "paragraphs": [{"id": "p", "labels": {"en": "p"}, "fields": ["n", "q"]}],
        "fields": [
            {"id": "n", "labels": {"en": "n"}, "type": "identifier",
             "graph": {"verdict": "identity"}},
            {"id": "q", "labels": {"en": "q"}, "type": "quantity_list", "repeatable": True,
             "graph": {"verdict": "property", "qualia": "finds_count",
                       "row_element": {"container": {"from_field": "n", "scheme": "s"}}}},
        ]}}
    with pytest.raises(TemplateSyntaxError, match="both a scheme and from_field"):
        parse_template(doc)
