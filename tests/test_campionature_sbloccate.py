"""CAMPIONATURE enters the graph (E.D., 15 Dec 2026, MICRO-DM3 point 2).

ICCD US 2021 6.0.0: the box was `none` with `blocked_on` «CRMsci S13_Sample».
s3Dgraphy now declares the SampleNode (crmsci:S13, nodes 1.6.75) and the edge
`sampled_from` (connections 1.6.71–1.6.72). Each row of CAMPIONATURE is a
sample NUMBER: a SampleNode found by name or created, with `sampled_from` from
the sample to the unit — the same node and edge the sheet em-campione-2026
writes, so a US and a sample sheet that say the same number meet on one node.
"""
import json
from pathlib import Path

import pytest

from stratigraph_templates.compile import compile_template
from stratigraph_templates.loader import find_template, load_record
from stratigraph_templates.validate import blocked_fields

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist" / "schede"


@pytest.fixture(scope="module")
def iccd():
    return find_template("iccd-us-2021")


@pytest.fixture(scope="module")
def compiled(iccd, reg, vocab):
    return compile_template(iccd, reg, vocab)


def test_campionature_is_no_longer_blocked(iccd):
    f = iccd.field("campionature")
    assert iccd.version == "6.0.3"  # 6.0.1 (em-place-level 0.2.0) and 6.0.2 (dev253 qualia) keep it
    assert "campionature" not in blocked_fields(iccd)
    assert f.graph.blocked_on is None
    assert f.type == "record_ref_list" and f.repeatable
    assert f.graph.verdict == "node" and f.graph.node_type == "SampleNode"
    assert (f.graph.edge_type, f.graph.direction) == ("sampled_from", "incoming")


def test_each_number_is_a_sample_found_or_created_and_tied_to_the_unit(compiled):
    e = compiled["recipe"]["fields"]["campionature"]
    assert e["verdict"] == "node" and e["each"] is True
    assert e["node"] == {"class": "SampleNode", "node_type": "sample"}
    assert e["resolve"]["$node"] == {"find": {"node_type": "sample", "name": "$item"},
                                     "create": True}
    add_node, add_edge = (s["emit"] for s in e["steps"])
    assert add_node == {"op": "add_node",
                        "node": {"id": "$node", "node_type": "sample", "name": "$item"}}
    assert e["steps"][0]["when"] == "created"
    # the canonical edge leaves the sample and enters the unit
    assert add_edge == {"op": "add_edge", "edge_type": "sampled_from",
                        "source": "$node", "target": "$unit"}
    assert e["edge"]["canonical"] is True
    assert e["edge"]["rdf"]["extension"].endswith("#sampledFrom")


def test_the_us_and_the_sample_sheet_meet_on_the_same_node_and_edge(compiled, reg, vocab):
    sample = compile_template(find_template("em-campione-2026"), reg, vocab)
    unita = sample["recipe"]["fields"]["unita"]
    # the sample sheet: the record IS the SampleNode, its units are the targets
    assert sample["recipe"]["unit"]["node_type"]["table"]["campione"]["class"] == "SampleNode"
    edge = unita["steps"][-1]["emit"]
    assert edge["edge_type"] == "sampled_from" and edge["source"] == "$unit"
    us = compiled["recipe"]["fields"]["campionature"]
    assert us["edge"]["rdf"] == unita["edge"]["rdf"]
    # both name the sample by its bare number, as s3dgraphy.sampling.add_sample
    # does (name = number): the US by the row, the sample sheet by its pattern
    assert sample["recipe"]["unit"]["name"] == {"pattern": "{numero}", "unit_field": "numero"}
    assert us["resolve"]["$node"]["find"]["name"] == "$item"


def test_the_snapshot_knows_the_sample_and_its_edge():
    snap = json.loads((ROOT / "registry" / "s3dgraphy-snapshot.json").read_text(encoding="utf-8"))
    assert "SampleNode" in snap["node_types"] and snap["node_classes"]["SampleNode"] == "sample"
    assert snap["edges"]["sampled_from"]["rdf"]["extension"].endswith("#sampledFrom")


def test_the_example_lists_sample_numbers(iccd):
    rec = load_record(ROOT / "examples" / "us-3014-demo.yaml")
    assert rec.template_version == "6.0.0"
    assert rec.values["campionature"] == ["FN26/M/14", "FN26/C/22"]


def test_the_5_0_0_stays_blocked_for_whoever_reads_a_5_0_0_record():
    old = json.loads((DIST / "iccd-us-2021" / "5.0.0.json").read_text(encoding="utf-8"))
    e = old["recipe"]["fields"]["campionature"]
    assert e["verdict"] == "none" and e["steps"] == []
    assert "S13_Sample" in e["blocked_on"]["needs"]
    index = json.loads((DIST / "index.json").read_text(encoding="utf-8"))
    assert index["schede"]["iccd-us-2021"]["latest"] == "6.0.3"
    assert {"5.0.0", "6.0.0", "6.0.1", "6.0.2", "6.0.3"} <= set(index["schede"]["iccd-us-2021"]["versions"])
