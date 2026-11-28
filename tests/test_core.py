import json
from datetime import date

from gf_suite.core import contributors, release_notes, remote_manifest
from gf_suite.core.links import allowed_link, pick_text
from gf_suite.core.settings import Settings
from gf_suite.core.updater import release_from_json, should_offer
from gf_suite.core.versions import is_newer, is_prerelease, parse_version


def test_versions_order():
    order = ["0.1.0-beta.1", "0.1.0-beta.2", "0.1.0-rc.1", "0.1.0", "0.1.1"]
    assert sorted(order, key=parse_version) == order
    assert is_prerelease("0.2.0-beta.3") and not is_prerelease("0.2.0")
    assert is_newer("0.1.0", "0.1.0-beta.9")


def test_manifest_filters_and_disable():
    payload = {
        "schema": 1,
        "min_version": "0.2.0",
        "disabled_features": ["craft.export"],
        "tool_config": {"craft": {"x": 1}, "bad": 3},
        "messages": [
            {"id": "a", "text": {"pt_BR": "Olá"}, "channel": "beta"},
            {"id": "b", "text": "Velho", "until": "2020-01-01"},
            {"id": "c", "text": {"en-US": "Hi"}, "url": "https://evil.example/x"},
        ],
    }
    manifest = remote_manifest.parse(json.dumps(payload).encode())
    assert manifest.needs_update("0.1.0-beta.1")
    assert manifest.is_disabled("craft.export") and not manifest.is_disabled("craft")
    assert manifest.tool_config == {"craft": {"x": 1}}
    ids = [m.id for m in manifest.messages_for("0.1.0", beta=False, today=date(2026, 1, 1))]
    assert ids == ["c"]
    assert manifest.messages[2].url is None
    assert manifest.messages[0].text("pt-BR") == "Olá"


def test_manifest_rejects_unknown_schema():
    assert remote_manifest.parse(b'{"schema": 2}') is None
    assert remote_manifest.parse(b"not json") is None


def test_whole_tool_disable():
    manifest = remote_manifest.parse(b'{"schema": 1, "disabled_features": ["craft"]}')
    assert manifest.is_disabled("craft.plan")


def test_links():
    assert allowed_link("https://stzlabs.com/x")
    assert allowed_link("https://discord.com/invite/abc")
    assert allowed_link("http://stzlabs.com") is None
    assert allowed_link("https://stzlabs.com.evil.io") is None
    assert pick_text({"en_US": "Hi", "pt_BR": "Oi"}, "es-ES") == "Oi"


def test_contributors_validation():
    people = contributors.validate([
        {"name": "Ana", "color": "red", "tags": ["ideas", "hack"], "items": [{"text": "x", "version": "0.1.0", "tool": "craft"}]},
        {"anonymous": True, "items": [{"text": {"en_US": "y"}}]},
        {"name": ""},
    ])
    assert people[0]["color"] == contributors.NEUTRAL_COLOR and people[0]["tags"] == ["ideas"]
    assert people[0]["items"][0] == {"text": {"pt-BR": "x"}, "version": "0.1.0", "tool": "craft"}
    assert people[1]["name"] == "" and people[1]["anonymous"]
    assert len(people) == 2


def test_contributors_refresh(tmp_path):
    settings = Settings(tmp_path / "s.json")
    assert contributors.refresh(settings, 2, fetcher=lambda: [{"name": "Bia", "color": "#112233"}])
    assert not contributors.refresh(settings, 2, fetcher=list)
    assert contributors.load(settings)[0]["name"] == "Bia"


def test_release_notes_since():
    notes = release_notes.parse(json.dumps({
        "version": "0.2.0",
        "notes": {"pt_BR": {"new": [["A", "a"]]}},
        "history": [
            {"version": "0.2.0-beta.1", "notes": {"pt-BR": {"new": [["B", "b"]]}}},
            {"version": "0.1.0", "notes": {"pt-BR": {"fixed": [["C", "c"]]}}},
        ],
    }).encode())
    assert [r.version for r in notes.since("0.1.0")] == ["0.2.0"]
    assert [r.version for r in notes.since("0.1.0-beta.1")] == ["0.2.0", "0.2.0-beta.1", "0.1.0"]
    assert release_notes.payload(notes, "pt-BR", None)["releases"][0]["sections"]["new"] == [["A", "a"]]


def test_release_asset_lookup():
    data = {
        "tag_name": "v0.2.0",
        "assets": [{"name": "GF-Suite-Setup-0.2.0.exe", "browser_download_url": "u", "digest": "sha256:ABC"}],
    }
    info = release_from_json(data)
    assert info.version == "0.2.0" and info.sha256 == "abc"
    assert release_from_json({"tag_name": "v1", "assets": []}) is None
    assert should_offer("0.2.0", "0.2.0", manual=True) and not should_offer("0.2.0", "0.2.0", manual=False)


def test_settings_tool_store(tmp_path):
    settings = Settings(tmp_path / "s.json")
    settings.tool("craft").set("state", {"a": 1})
    reloaded = Settings(tmp_path / "s.json")
    assert reloaded.tool("craft").get("state") == {"a": 1}
    assert reloaded.get("theme") == "dark"
