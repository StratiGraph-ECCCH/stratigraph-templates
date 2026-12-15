"""Il frasario: che cosa si può chiedere sul campo, e gli strumenti che rispondono.

Le regole difese qui sono di E.D., 13 dicembre 2026 (NIGHT MCP2): il frasario
vive in questo repository accanto a schede e vocabolari; ogni strumento porta
campi tipizzati, valori chiusi presi dai vocabolari di qui, una classe di
rischio e la frase di rilettura per lingua; F05 e F06 sono dichiarati e non
disponibili, con la ragione; nessun nome di persona, nessun audio; una frase
verificata porta l'ORCID di chi la verifica.
"""

from __future__ import annotations

import copy
import json

import pytest

from stratigraph_templates import phrasebook as pb
from stratigraph_templates.vocab import Vocabularies


@pytest.fixture(scope="module")
def book():
    return pb.load()


@pytest.fixture(scope="module")
def ambient():
    snapshot = json.loads(pb.SNAPSHOT_PATH.read_text(encoding="utf-8"))
    vocab = Vocabularies.load()
    return {"snapshot": snapshot, "sheets": pb._latest_sheets(),
            "schemes": vocab.scheme_ids(), "vocab": vocab}


def problems_of(book, ambient):
    return pb.check(book, snapshot=ambient["snapshot"], sheets=ambient["sheets"],
                    known_schemes=ambient["schemes"])


def test_il_frasario_sta_in_piedi(book, ambient):
    assert problems_of(book, ambient) == []


def test_la_versione_e_dichiarata_nel_file(book):
    assert book["catalogue"]["phrasebook_version"] == "0.1.0"


def test_la_base_sono_le_276_frasi_lette_dai_colleghi(book):
    assert len(book["phrases"]) == 276
    cols = set(book["phrases"][0])
    assert {"tool", "slots", "status", "verified_by"} <= cols
    assert {"phrase_id", "language", "text", "primary_family", "intents"} <= cols


def test_le_dodici_famiglie_e_chi_non_e_disponibile_dice_perche(book):
    fam = {f["family_id"]: f for f in book["families"]}
    assert sorted(fam) == [f"F{i:02d}" for i in range(1, 13)]
    # F05 e F06 erano dichiarate e non disponibili finché il datamodel non le
    # ha avute (DM1) e il server non ha avuto gli strumenti (NIGHT MCP4, E.D.,
    # 15 dic 2026): da allora sono disponibili come le altre.
    assert fam["F09"]["status"] == fam["F12"]["status"] == "not_a_tool"
    for fid in ("F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F10", "F11"):
        assert fam[fid]["status"] == "available", fid
    for uno in fam.values():
        if uno["status"] in ("unavailable", "not_a_tool"):
            assert uno["reason_en"] and uno["reason_it"], uno["family_id"]


def test_ogni_strumento_dice_rischio_e_rilettura_in_due_lingue(book):
    for tool in book["catalogue"]["tools"]:
        assert tool["risk"] in pb.RISKS
        assert set(tool["readback"]) >= {"en", "it"}


def test_le_operazioni_delicate_sono_delicate(book):
    risk = {t["name"]: t["risk"] for t in book["catalogue"]["tools"]}
    for name in ("delete_unit", "remove_relation", "correct_value"):
        assert risk[name] == "delicate", name
    for name in ("open_unit", "query_units", "missing_fields",
                 "operations_from_recording"):
        assert risk[name] == "read", name


def test_nessun_nome_di_persona_nel_frasario(book):
    text = json.dumps(book, ensure_ascii=False)
    assert "JGS" not in text
    assert "<initials>" in text


def test_una_frase_verificata_senza_orcid_si_rifiuta(book, ambient):
    other = copy.deepcopy(book)
    other["phrases"][0]["status"] = "verified"
    other["phrases"][0]["verified_by"] = ""
    assert any("ORCID" in p for p in problems_of(other, ambient))
    other["phrases"][0]["verified_by"] = "0000-0002-1825-0097"
    assert not any("ORCID" in p for p in problems_of(other, ambient))


def test_uno_strumento_che_la_scheda_non_sa_scrivere_si_rifiuta(book, ambient):
    other = copy.deepcopy(book)
    other["catalogue"]["tools"][0]["sheet_fields"] = ["una_casella_che_non_c_e"]
    assert any("una_casella_che_non_c_e" in p for p in problems_of(other, ambient))


def test_un_arco_che_s3dgraphy_non_dichiara_si_rifiuta(book, ambient):
    other = copy.deepcopy(book)
    other["catalogue"]["relations"][0]["edge_type"] = "sta_sopra"
    assert any("sta_sopra" in p for p in problems_of(other, ambient))


def test_la_frase_che_chiama_uno_strumento_inesistente_si_rifiuta(book, ambient):
    other = copy.deepcopy(book)
    other["phrases"][0]["tool"] = "scava_da_solo"
    assert any("scava_da_solo" in p for p in problems_of(other, ambient))


def test_il_catalogo_compilato_porta_dentro_i_termini(book, ambient):
    told, phrases = pb.compile_book(book, vocab=ambient["vocab"], sheets=ambient["sheets"])
    assert told["format"] == pb.FORMAT and told["digest"].startswith("sha256:")
    colour = told["vocabularies"]["iccd-us-colore"]
    assert colour["answered_by"] == "em-us-colore" and len(colour["terms"]) > 5
    assert all(t["labels"].get("it") for t in colour["terms"])
    assert told["phrases"]["count"] == len(phrases) == 276
    create = next(t for t in told["tools"] if t["name"] == "create_unit")
    assert create["sheets"] == ["iccd-us-2021"]


def test_il_compilato_in_dist_e_quello_di_adesso(book, ambient):
    """dist/phrasebook è quello che il server copia: se qualcuno cambia il
    frasario e non lo ricompila, il server servirebbe un frasario vecchio."""
    told, _ = pb.compile_book(book, vocab=ambient["vocab"], sheets=ambient["sheets"])
    on_disk = json.loads((pb.DIST_DIR / "tools.json").read_text(encoding="utf-8"))
    assert on_disk["digest"] == told["digest"]
