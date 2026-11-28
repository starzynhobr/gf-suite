from conftest import ESSENCIA, GEMA, PODER, RUGIDO
from gf_suite.bridge import Bridge
from gf_suite.core import remote_manifest
from gf_suite.services import Services


def make_bridge(pack_dir):
    services = Services(offline=True, pack=pack_dir)
    return Bridge(services), services


def test_contract_and_errors(pack_dir):
    bridge, _ = make_bridge(pack_dir)
    assert bridge.invoke("nope", "x")["error"]["code"] == "unknown_method"
    info = bridge.invoke("app", "info")
    assert info["ok"] and info["data"]["settings"]["theme"] == "dark"


def test_missing_pack(pack_dir):
    services = Services(offline=True, pack=pack_dir)
    services.game.set_pack(None)
    bridge = Bridge(services)
    assert bridge.invoke("craft", "catalog", [{}])["error"]["code"] == "datapack_missing"


def test_catalog_filters(pack_dir):
    bridge, _ = make_bridge(pack_dir)
    data = bridge.invoke("craft", "catalog", [{"qualities": [7]}])["data"]
    assert [row["id"] for row in data["items"]] == [RUGIDO]
    lineage_ronin = bridge.invoke("craft", "catalog", [{"lineages": [10]}])["data"]
    assert lineage_ronin["total"] == 0  # a Coroa (Ronin) não tem receita no cliente falso
    by_name = bridge.invoke("craft", "catalog", [{"query": "berserker"}])["data"]
    assert by_name["total"] == 1


def test_plan_and_state_roundtrip(pack_dir):
    bridge, _ = make_bridge(pack_dir)
    state = {"targets": [[RUGIDO, 1], ["x", 2]], "owned": {str(PODER): 30, "bad": "y"}}
    saved = bridge.invoke("craft", "save_state", [state])["data"]
    assert saved["targets"] == [[RUGIDO, 1]]
    assert bridge.invoke("craft", "load_state")["data"] == saved
    plan = bridge.invoke("craft", "plan", [saved])["data"]
    need = {row["item"]: row["need"] for row in plan["materials"]}
    assert need[GEMA] == 75 and need[PODER] == 81 and need[ESSENCIA] == 41


def test_item_details_and_icons(pack_dir):
    bridge, _ = make_bridge(pack_dir)
    detail = bridge.invoke("game", "items", [[17576]])["data"]["17576"]
    assert detail["classes"] == ["Ronin", "Mestre Dimensional"]
    icons = bridge.invoke("game", "icons", [[17576, RUGIDO]])["data"]
    assert icons == {"17576": None, str(RUGIDO): [0, 0, 0]}  # só o Rugido tem .dds no cliente falso
    sheet = bridge.invoke("game", "sheet", [0])["data"]
    assert sheet.startswith("file:///") and sheet.endswith("icons-00.webp")  # app: arquivo local, sem base64


def test_manifest_can_disable_tool(pack_dir):
    bridge, services = make_bridge(pack_dir)
    services._manifest = remote_manifest.parse(b'{"schema": 1, "disabled_features": ["craft"]}')
    assert bridge.invoke("craft", "catalog", [{}])["error"]["code"] == "disabled"
