"""The bag is a node (E.D., 23 Dec 2026; s3Dgraphy 1.6.0.dev233, FindsBagNode).

em-sacchetto-campo-2026 1.2.0 writes ON THE BAG: CONTENITORE names a
FindsBagNode `collected_from` the unit, found among THAT unit's bags (`among`,
SPEC §2.4) and one per record (`per_record`); CONTEGGI and OSSERVAZIONI hang on
it (`attaches_to: field:contenitore`). em-reperto-campo-2026 1.1.0 says the bag
a find comes from with the edge `taken_out_of`, the bag found among the bags of
the find's units and created `collected_from` the first of them.
"""
import copy
import json
from pathlib import Path

import pytest

from stratigraph_templates.compile import compile_template
from stratigraph_templates.loader import find_template
from stratigraph_templates.validate import validate_template

ROOT = Path(__file__).resolve().parents[1]
BAG = "em-sacchetto-campo-2026"
FIND = "em-reperto-campo-2026"


@pytest.fixture(scope="module")
def bag():
    return find_template(BAG)


@pytest.fixture(scope="module")
def find():
    return find_template(FIND)


@pytest.fixture(scope="module")
def bag_c(bag, reg, vocab):
    return compile_template(bag, reg, vocab)


@pytest.fixture(scope="module")
def find_c(find, reg, vocab):
    return compile_template(find, reg, vocab)


def _field(t, fid):
    return next(f for f in t.fields if f.id == fid)


def _said(t, reg):
    return " ".join(str(p) for p in validate_template(t, reg, strict=False))


# ── the snapshot has the bag ─────────────────────────────────────────────────

def test_the_snapshot_knows_the_bag():
    snap = json.loads((ROOT / "registry" / "s3dgraphy-snapshot.json").read_text(encoding="utf-8"))
    assert "FindsBagNode" in snap["node_types"]
    assert snap["node_classes"]["FindsBagNode"] == "finds_bag"
    for edge in ("collected_from", "taken_out_of"):
        assert edge in snap["edges"], edge


# ── the bag sheet ────────────────────────────────────────────────────────────

def test_the_bag_sheet_is_a_minor_version(bag, reg):
    assert bag.version == "1.2.2"  # 1.2.0 the minor; 1.2.1 (em-place-level 0.2.0) and 1.2.2 (dev253 qualia) the patches on it
    assert _said(bag, reg) == ""
    # the boxes of a 1.1.0 record are all still here, with their types
    old = json.loads((ROOT / "dist/schede" / BAG / "1.1.0.json").read_text(encoding="utf-8"))
    was = {f["id"]: f["type"] for f in old["visual"]["fields"]}
    now = {f.id: f.type for f in bag.fields}
    assert was == now


def test_the_container_is_the_bag_node(bag_c):
    e = bag_c["recipe"]["fields"]["contenitore"]
    assert e["verdict"] == "node" and e["each"] is False
    assert e["node"] == {"class": "FindsBagNode", "node_type": "finds_bag"}
    find = e["resolve"]["$node"]["find"]
    assert find["node_type"] == "finds_bag" and find["name"] == "$value"
    # found only among THIS unit's bags: the same number in two units is two bags
    assert find["among"] == {"edge_type": "collected_from", "source": "$node",
                             "target": "$unit"}
    emits = [s["emit"] for s in e["steps"]]
    assert emits[0]["op"] == "add_node" and e["steps"][0]["when"] == "created"
    assert emits[0]["node"] == {"id": "$node", "node_type": "finds_bag", "name": "$value"}
    assert emits[-1] == {"op": "add_edge", "edge_type": "collected_from",
                         "source": "$node", "target": "$unit"}
    assert e["edge"]["reverse"] == "filled_bag"
    assert e["edge"]["rdf"]["extension"].endswith("#collectedFrom")
    # another number is another bag of the same unit: the others stay
    assert e["per_record"] is True
    assert "into_rows_of" not in e


def test_the_counts_are_the_bags(bag_c):
    e = bag_c["recipe"]["fields"]["conteggi"]
    node = e["steps"][0]["emit"]["node"]
    assert "container" not in node["data"]
    assert (node["data"]["find_class"], node["data"]["find_part"]) == (
        "$item.find_class", "$item.find_part")
    assert e["steps"][1]["emit"] == {"op": "add_edge", "edge_type": "has_property",
                                     "source": "$field.contenitore.node", "target": "$prop"}
    assert e["after"] == ["contenitore"]
    assert set(e["property"]["row_element"]) == {"find_class", "find_part"}


def test_the_observations_are_the_bags(bag_c):
    e = bag_c["recipe"]["fields"]["osservazioni"]
    assert e["steps"][-1]["emit"]["source"] == "$field.contenitore.node"
    assert e["after"] == ["contenitore"]


def test_the_place_stays_on_the_unit(bag_c):
    for fid in ("localita", "area"):
        e = bag_c["recipe"]["fields"][fid]
        assert e["steps"][-1]["emit"]["source"] == "$unit"


# ── the find sheet ───────────────────────────────────────────────────────────

def test_the_find_is_taken_out_of_its_bag(find, find_c, reg):
    assert find.version == "1.1.2"  # 1.1.0 the minor; 1.1.1 (dev253 qualia) the patch on it
    assert _said(find, reg) == ""
    e = find_c["recipe"]["fields"]["dal_sacchetto"]
    assert e["verdict"] == "node"
    find_spec = e["resolve"]["$node"]["find"]
    assert find_spec["among"] == {"edge_type": "collected_from", "source": "$node",
                                  "target": "$field.unita.items"}
    emits = [(s["emit"], s.get("when")) for s in e["steps"]]
    assert emits[0][0]["op"] == "add_node" and emits[0][1] == "created"
    # a bag not there yet is created collected_from the first unit of UNITÀ
    assert emits[1] == ({"op": "add_edge", "edge_type": "collected_from",
                         "source": "$node", "target": "$among"}, "created")
    assert emits[2] == ({"op": "add_edge", "edge_type": "taken_out_of",
                         "source": "$unit", "target": "$node"}, None)
    assert e["edge"]["rdf"]["extension"].endswith("#takenOutOf")
    assert e["after"] == ["unita"]
    assert "per_record" not in e
    assert "from_container" not in json.dumps(find_c["recipe"])


# ── the published versions stay ──────────────────────────────────────────────

def test_the_published_versions_are_untouched():
    old = json.loads((ROOT / "dist/schede" / BAG / "1.1.0.json").read_text(encoding="utf-8"))
    assert old["recipe"]["fields"]["contenitore"]["verdict"] == "property"
    old = json.loads((ROOT / "dist/schede" / FIND / "1.0.1.json").read_text(encoding="utf-8"))
    assert old["recipe"]["fields"]["dal_sacchetto"]["property"]["property_type"] == "from_container"
    index = json.loads((ROOT / "dist/schede/index.json").read_text(encoding="utf-8"))
    assert index["schede"][BAG]["latest"] == "1.2.2"
    assert {"1.1.0", "1.2.0", "1.2.1", "1.2.2"} <= set(index["schede"][BAG]["versions"])
    assert index["schede"][FIND]["latest"] == "1.1.2"
    assert {"1.0.1", "1.1.0", "1.1.1", "1.1.2"} <= set(index["schede"][FIND]["versions"])


# ── what is refused ──────────────────────────────────────────────────────────

def test_among_is_for_a_node_box(bag, reg):
    t = copy.deepcopy(bag)
    _field(t, "osservazioni").graph.among = {"edge_type": "collected_from"}
    assert "graph.among is for a 'node' verdict" in _said(t, reg)


def test_among_of_self_is_the_boxs_own_edge(bag, reg):
    t = copy.deepcopy(bag)
    _field(t, "contenitore").graph.among = {"edge_type": "has_documentation"}
    assert "graph.among without 'of' names the box's own edge" in _said(t, reg)


def test_among_of_a_field_names_a_box_of_units(find, reg):
    t = copy.deepcopy(find)
    _field(t, "dal_sacchetto").graph.among = {"edge_type": "collected_from", "of": "oggetto"}
    assert "graph.among.of 'oggetto' is not a box citing units" in _said(t, reg)


def test_among_names_an_edge_of_the_datamodel(find, reg):
    t = copy.deepcopy(find)
    _field(t, "dal_sacchetto").graph.among = {"edge_type": "comes_from_bag", "of": "unita"}
    assert "graph.among edge type 'comes_from_bag' is not declared" in _said(t, reg)


def test_per_record_needs_among_the_units_own(find, reg):
    t = copy.deepcopy(find)
    _field(t, "dal_sacchetto").graph.per_record = True
    assert "graph.per_record" in _said(t, reg)


def test_attaches_to_a_field_names_a_node_box(bag, reg):
    t = copy.deepcopy(bag)
    _field(t, "osservazioni").graph.attaches_to = "field:us"
    assert "attaches_to 'field:us' names a box that writes no node" in _said(t, reg)
    t = copy.deepcopy(bag)
    _field(t, "osservazioni").graph.attaches_to = "field:sacchetto"
    assert "attaches_to 'field:sacchetto' names no field" in _said(t, reg)
