"""An interpretation without a definition, and the synonyms of the modules.

E.D., 30 Nov 2026: «un'interpretazione senza definizione è accettata». In ICCD
US 2021 4.0.0 the INTERPRETAZIONE is the description of the PropertyNode
`definition`; without a definition it had nowhere to go and a reader refused
it. 4.1.0 (and es-ue-demo 0.3.0) declare `fallback_property: interpretation`:
without the host, a PropertyNode `interpretation` on the unit — the one
s3dgraphy.definition reads as the interpretation «when the definition has
none» — and, once the definition is there, the text moves onto it.

Not a `definition` with an empty value: s3dgraphy.definition reads a
description without a value as the DEFINITION (the EM writer that keeps the
value in the description), so the interpretation would be read as what the
unit is. The second test pins that reading, so the day it changes this choice
is looked at again.
"""
import copy

import pytest

from stratigraph_templates.compile import CompileError, compile_template
from stratigraph_templates.loader import find_template


@pytest.fixture(scope="module")
def iccd_compiled(reg, vocab):
    return compile_template(find_template("iccd-us-2021"), reg, vocab)


@pytest.mark.parametrize("tid,box,host", [("iccd-us-2021", "interpretazione", "definizione"),
                                          ("es-ue-demo-2026", "interpretacion", "definicion")])
def test_without_the_definition_the_interpretation_lands_on_the_unit(reg, vocab, tid, box, host):
    entry = compile_template(find_template(tid), reg, vocab)["recipe"]["fields"][box]
    # with a definition: unchanged, the description of its PropertyNode
    assert entry["steps"] == [{"emit": {"op": "update_field", "node_id": f"$field.{host}.prop",
                                        "field": "description", "value": "$value"}}]
    assert entry["after"] == [host]
    fb = entry["fallback"]
    assert fb["when"] == f"unresolved:$field.{host}.prop"
    assert fb["moves_to_host"] is True
    node = fb["steps"][0]["emit"]["node"]
    assert node["name"] == node["data"]["property_type"] == "interpretation"
    assert node["description"] == node["data"]["value"] == "$value"
    assert fb["steps"][1]["emit"] == {"op": "add_edge", "edge_type": "has_property",
                                      "source": "$unit", "target": "$prop"}
    assert fb["property"] == {"property_type": "interpretation", "registered_qualia": False}


def test_the_reader_this_choice_rests_on():
    """Why not an empty `definition`: s3Dgraphy would read it as the definition."""
    definition = pytest.importorskip("s3dgraphy.definition")
    unit = {"id": "U", "node_type": "US", "name": "US 1", "data": {}}
    empty_def = {"id": "P", "node_type": "property", "name": "definition",
                 "description": "forse una fossa di spoliazione",
                 "data": {"property_type": "definition", "value": ""}}
    read = definition.of_unit_emjson({"nodes": [unit, empty_def], "edges": [
        {"id": "e", "edge_type": "has_property", "source": "U", "target": "P"}]}, "U")
    assert read["value"] == "forse una fossa di spoliazione" and not read["interpretation"]
    interp = {"id": "P", "node_type": "property", "name": "interpretation",
              "description": "forse una fossa di spoliazione",
              "data": {"property_type": "interpretation", "value": "forse una fossa di spoliazione"}}
    read = definition.of_unit_emjson({"nodes": [unit, interp], "edges": [
        {"id": "e", "edge_type": "has_property", "source": "U", "target": "P"}]}, "U")
    assert read["value"] == "" and read["interpretation"] == "forse una fossa di spoliazione"
    assert read["interpretation_from"] == "legacy_property"


def test_a_fallback_needs_a_host(reg, vocab):
    t = copy.deepcopy(find_template("iccd-us-2021"))
    box = next(f for f in t.fields if f.id == "descrizione")
    box.graph.fallback_property = "interpretation"       # attaches to the unit: no host
    with pytest.raises(CompileError, match="fallback_property without attaches_to"):
        compile_template(t, reg, vocab)


def test_the_published_4_0_0_is_untouched(iccd_compiled):
    import json
    from pathlib import Path
    old = json.loads((Path(__file__).resolve().parents[1] / "dist/schede/iccd-us-2021/4.0.0.json")
                     .read_text(encoding="utf-8"))
    assert "fallback" not in old["recipe"]["fields"]["interpretazione"]
    # 5.0.0 (COLORE, the readings moist and dry), 6.0.0 (CAMPIONATURE) and
    # 6.0.1 (em-place-level 0.2.0) and 6.0.2 (dev253 qualia) keep the fallback
    assert iccd_compiled["header"]["version"] == "6.0.3"


# ── the synonyms (skos:altLabel) ─────────────────────────────────────────────

def test_the_synonyms_of_a_module_are_read(vocab):
    alt = vocab.alt_labels("em-us-definizione")
    base = "https://w3id.org/extendedmatrix/vocab/us-definizione/"
    assert alt[base + "strato-di-crollo"] == {"it": ["crollo"]}
    assert alt[base + "strato-di-cenere-vulcanica"] == {"it": ["cenere vulcanica"]}
    colore = vocab.alt_labels("em-us-colore")
    assert colore["https://w3id.org/extendedmatrix/vocab/us-colore/rosso"] == {"it": ["rossa"]}
    consistenza = vocab.alt_labels("em-us-consistenza")
    assert consistenza["https://w3id.org/extendedmatrix/vocab/us-consistenza/compatta"] == {"it": ["compatto"]}


def test_a_synonym_is_never_a_label_of_another_concept_of_its_module(vocab):
    """A synonym that is the label of a sibling would make a word mean two terms."""
    for sid in ("em-us-definizione", "em-us-colore", "em-us-consistenza",
                "em-us-stato-conservazione", "em-us-affidabilita"):
        labels = {}
        for uri, by_lang in vocab.concepts(sid).items():
            for lang, label in by_lang.items():
                labels.setdefault((lang, label.lower()), set()).add(uri)
        for uri, by_lang in vocab.alt_labels(sid).items():
            for lang, alts in by_lang.items():
                for a in alts:
                    assert labels.get((lang, a.lower()), {uri}) == {uri}, (sid, uri, a)


def test_a_declared_scheme_has_no_synonyms(vocab):
    assert vocab.alt_labels("iccd-us-definizione") == {}
