"""The colour read moist or dry (E.D., 4 Dec 2026, MICRO il colore letto umido o asciutto).

ICCD US 2021 5.0.0: COLORE is a list of readings, each a value and the
condition of the sample it was read in. ONE quale `color` stays; each row is a
PropertyNode `color` carrying `data.reading_condition` (s3Dgraphy nodes 1.6.58),
the key of a concept of em-reading-condition — the discriminant the new
binding key `row_element` declares (SPEC §2.4).
"""
import copy
import json
from pathlib import Path

import pytest

from stratigraph_templates.compile import compile_template
from stratigraph_templates.loader import find_template, load_record
from stratigraph_templates.render import sheet_html
from stratigraph_templates.validate import validate_template

ROOT = Path(__file__).resolve().parents[1]
RC = "https://w3id.org/extendedmatrix/vocab/reading-condition/"


@pytest.fixture(scope="module")
def iccd():
    return find_template("iccd-us-2021")


def _colore(t):
    return next(f for f in t.fields if f.id == "colore")


def test_COLORE_is_a_list_of_readings_with_their_condition(iccd):
    f = _colore(iccd)
    assert iccd.version in ("5.0.0", "6.0.0", "6.0.1", "6.0.2", "6.0.3")  # 6.0.0 (CAMPIONATURE), 6.0.1 (em-place-level 0.2.0) and 6.0.2 (dev253 qualia) keep it
    assert f.type == "term_list" and f.repeatable
    assert f.graph.verdict == "vocabulary" and f.graph.qualia == "color"
    # one quale, the condition its row element
    assert not f.graph.accepts
    assert f.graph.row_element == {"reading_condition": "em-reading-condition"}
    assert "em-reading-condition" in iccd.vocabularies


def test_the_recipe_writes_one_color_per_row_with_its_condition(iccd, reg, vocab):
    entry = compile_template(iccd, reg, vocab)["recipe"]["fields"]["colore"]
    assert entry["each"] is True
    node = entry["steps"][0]["emit"]["node"]
    assert node["name"] == "color"
    assert node["data"] == {"property_type": "color",
                            "reading_condition": "$item.reading_condition"}
    assert entry["property"]["row_element"] == {"reading_condition": {
        "scheme": "em-reading-condition", "em_json": "data.reading_condition",
        "from": "$item.reading_condition"}}


def test_the_element_is_the_datamodels():
    snap = json.loads((ROOT / "registry" / "s3dgraphy-snapshot.json").read_text(encoding="utf-8"))
    el = snap["node_elements"]["reading_condition"]
    assert el["em_json"] == "data.reading_condition"
    assert "PropertyNode" in el["applies_to"]
    def _v(s):  # numeric, not string: "1.6.110" comes after "1.6.58"
        return tuple(int(x) for x in s.split("."))
    assert _v(snap["node_datamodel_version"]) >= (1, 6, 58) and _v(snap["qualia_version"]) >= (1, 6, 22)


def test_the_module_says_moist_and_dry_with_the_words_of_the_voice(vocab):
    concepts = vocab.concepts("em-reading-condition")
    assert concepts == {RC + "moist": {"it": "umido", "en": "moist"},
                        RC + "dry": {"it": "asciutto", "en": "dry"}}
    alt = vocab.alt_labels("em-reading-condition")
    assert {"allo stato umido", "bagnato"} <= set(alt[RC + "moist"]["it"])
    assert {"allo stato asciutto", "secco"} <= set(alt[RC + "dry"]["it"])


def _with(t, **graph):
    t = copy.deepcopy(t)
    f = _colore(t)
    for k, v in graph.items():
        setattr(f.graph, k, v)
    return t


def test_a_row_element_the_datamodel_does_not_have_is_refused(iccd, reg):
    t = _with(iccd, row_element={"humidity": "em-reading-condition"})
    said = " ".join(str(p) for p in validate_template(t, reg, strict=False))
    assert "row_element 'humidity' is not a node element of PropertyNode" in said


def test_a_row_element_whose_scheme_is_not_declared_is_refused(iccd, reg):
    t = _with(iccd, row_element={"reading_condition": "em-umido"})
    said = " ".join(str(p) for p in validate_template(t, reg, strict=False))
    assert "scheme 'em-umido' is not in template.vocabularies" in said


def test_a_row_element_on_a_single_term_is_refused(iccd, reg):
    t = copy.deepcopy(iccd)
    _colore(t).type = "term"
    said = " ".join(str(p) for p in validate_template(t, reg, strict=False))
    assert "graph.row_element is for a list box" in said


def test_the_sheet_prints_the_condition_beside_the_value(iccd, vocab):
    rec = load_record(ROOT / "examples" / "us-3014-demo.yaml")
    assert "bruno chiaro (10YR 6/3) (asciutto)" in sheet_html(iccd, rec, "it", vocab=vocab)
    assert "bruno chiaro (10YR 6/3) (dry)" in sheet_html(iccd, rec, "en", vocab=vocab)


def test_the_published_4_1_0_is_untouched():
    old = json.loads((ROOT / "dist/schede/iccd-us-2021/4.1.0.json").read_text(encoding="utf-8"))
    entry = old["recipe"]["fields"]["colore"]
    assert entry["each"] is False and "row_element" not in entry["property"]
