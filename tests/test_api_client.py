"""Tests of the public-camera client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import httpx
import pytest
from scion_sdk.exceptions import RefusalError

from public_cameras_mcp.api_client import Api, FeedNotDecodable
from public_cameras_mcp.connector_contracts import LOCATIONS
from public_cameras_mcp.connector_sources import SOURCES

PKG = Path(__file__).resolve().parents[1] / "public_cameras_mcp"
RECORDED_WSDOT = (
    Path(__file__).resolve().parent / "fixtures" / "wsdot-cameras-recorded.bin"
)


def _response(body: bytes, content_type: str | None = None) -> httpx.Response:
    """The response the SDK-governed client hands back for one GET."""
    headers = {} if content_type is None else {"Content-Type": content_type}
    return httpx.Response(200, headers=headers, content=body)


WSDOT_DOCUMENT = {
    "features": [
        {
            "attributes": {
                "CameraID": 4163,
                "CameraTitle": "SR-167 / I-405 Interchange",
                "ImageURL": "https://images.wsdot.wa.gov/nw/04163.jpg",
            }
        }
    ]
}

DELDOT_DOCUMENT = {
    "videoCameras": [
        {
            "id": "DE-014",
            "title": "US 13 SB @ Reed Rd",
            "urls": {"m3u8s": "https://video.deldot.gov/live/de014/playlist.m3u8"},
        }
    ]
}

VEGVESSEN_DOCUMENT = {
    "features": [
        {
            "properties": {
                "cameraId": "010100001",
                "description": "E6 Vestbound over the Trondheimsleia bridge",
                "stillImageUrl": "https://kamera.atlas.vegvesen.no/api/images/010100001",
            }
        }
    ]
}


def _source_entries(sources: tuple[dict[str, Any], ...]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for declaration in sources:
        for value in declaration.values():
            if isinstance(value, list):
                entries.extend(entry for entry in value if isinstance(entry, dict))
    return entries


def _catalog_document(source: str) -> dict[str, Any]:
    return {
        "wsdot": WSDOT_DOCUMENT,
        "deldot": DELDOT_DOCUMENT,
        "vegvesen": VEGVESSEN_DOCUMENT,
    }[source]


# spec: CONN-PUBLIC-CAMERAS-MCP-R001
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001")
def test_the_camera_catalog_reads_its_document() -> None:
    http = MagicMock()
    http.get.return_value = _response(json.dumps(WSDOT_DOCUMENT).encode("utf-8"))
    api = Api(http)

    api.get_camera_catalog("wsdot")

    http.get.assert_called_once_with("/travelcenter/Cameras.json")

    companion = MagicMock()
    companion.get.return_value = _response(json.dumps(DELDOT_DOCUMENT).encode("utf-8"))
    Api(companion).get_camera_catalog("deldot")
    companion.get.assert_called_once_with(
        "https://tmc.deldot.gov/json/videocamera.json"
    )


# spec: CONN-PUBLIC-CAMERAS-MCP-R001
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001")
@pytest.mark.parametrize(
    "source",
    [
        "../etc/passwd",
        "WSDOT",
        "wsdot ",
        "",
        "wsdot/extra",
        "wsdot?x=1",
        "wsdot#frag",
        "camera",
    ],
)
def test_a_source_outside_the_landed_catalog_table_refuses(source: str) -> None:
    api = Api(MagicMock())
    with pytest.raises(RefusalError) as caught:
        api.get_camera_catalog(source)
    assert caught.value.reason == "UNKNOWN_SOURCE"
    with pytest.raises(RefusalError) as caught:
        api.get_camera_frame(source, "4163")
    assert caught.value.reason == "UNKNOWN_SOURCE"


# spec: CONN-PUBLIC-CAMERAS-MCP-R001
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001")
@pytest.mark.parametrize(
    "camera_id",
    [
        "../etc/passwd",
        "cam id",
        "",
        "cam/id",
        ".hidden",
        "id?x=1",
        "id#frag",
        "i" * 81,
        "cam1\n",
    ],
)
def test_a_camera_id_outside_the_character_set_refuses(camera_id: str) -> None:
    http = MagicMock()
    with pytest.raises(RefusalError) as caught:
        Api(http).get_camera_frame("wsdot", camera_id)
    assert caught.value.reason == "BAD_CAMERA_ID"
    http.get.assert_not_called()


# spec: CONN-PUBLIC-CAMERAS-MCP-R001
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001")
@pytest.mark.parametrize(
    ("source", "camera_id", "frame_url"),
    [
        ("wsdot", "4163", "https://images.wsdot.wa.gov/nw/04163.jpg"),
        ("deldot", "DE-014", "https://video.deldot.gov/live/de014/playlist.m3u8"),
        (
            "vegvesen",
            "010100001",
            "https://kamera.atlas.vegvesen.no/api/images/010100001",
        ),
    ],
)
def test_the_frame_read_returns_the_url_the_catalog_names(
    source: str, camera_id: str, frame_url: str
) -> None:
    http = MagicMock()
    http.get.return_value = _response(
        json.dumps(_catalog_document(source)).encode("utf-8")
    )

    assert Api(http).get_camera_frame(source, camera_id) == frame_url


# spec: CONN-PUBLIC-CAMERAS-MCP-R001
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001")
def test_a_camera_the_catalog_does_not_name_refuses() -> None:
    http = MagicMock()
    http.get.return_value = _response(json.dumps(WSDOT_DOCUMENT).encode("utf-8"))

    with pytest.raises(RefusalError) as caught:
        Api(http).get_camera_frame("wsdot", "999999")
    assert caught.value.reason == "UNKNOWN_CAMERA"


# spec: CONN-PUBLIC-CAMERAS-MCP-R001.1
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001.1")
def test_the_recorded_non_utf8_feed_refuses_by_name() -> None:
    # The recorded feed is the landed wsdot catalog as the server serves it:
    # no charset in the Content-Type and bytes that are not UTF-8.
    http = MagicMock()
    http.get.return_value = _response(RECORDED_WSDOT.read_bytes())

    with pytest.raises(FeedNotDecodable) as refusal:
        Api(http).get_camera_catalog("wsdot")

    assert refusal.value.code == "FEED_NOT_DECODABLE"
    assert "FEED_NOT_DECODABLE" in str(refusal.value)
    assert isinstance(refusal.value.__cause__, UnicodeDecodeError)
    # The named refusal never carries feed text.
    assert "Carlson" not in str(refusal.value)
    # The frame read decodes the same document and refuses the same way.
    with pytest.raises(FeedNotDecodable):
        Api(http).get_camera_frame("wsdot", "9840")


# spec: CONN-PUBLIC-CAMERAS-MCP-R001.1
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001.1")
def test_a_declared_charset_decodes_the_recorded_feed() -> None:
    http = MagicMock()
    http.get.return_value = _response(
        RECORDED_WSDOT.read_bytes(), "application/json; charset=windows-1252"
    )

    document = Api(http).get_camera_catalog("wsdot")
    frame_url = Api(http).get_camera_frame("wsdot", "9840")

    titles = [
        feature["attributes"]["CameraTitle"]
        for feature in document["features"]
        if "Carlson" in feature["attributes"]["CameraTitle"]
    ]
    assert "Ed Carlson Memorial – S Lewis County\xa0Airport East" in titles
    assert frame_url == "https://images.wsdot.wa.gov/airports/toledoeast.jpg"


# spec: CONN-PUBLIC-CAMERAS-MCP-R001.1
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001.1")
def test_an_unknown_declared_charset_refuses() -> None:
    http = MagicMock()
    http.get.return_value = _response(
        b'{"features": []}', "application/json; charset=not-a-real-charset"
    )

    with pytest.raises(FeedNotDecodable) as refusal:
        Api(http).get_camera_catalog("wsdot")

    assert isinstance(refusal.value.__cause__, LookupError)


# spec: CONN-PUBLIC-CAMERAS-MCP-R001.1
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001.1")
@pytest.mark.parametrize("content_type", [None, "application/json"])
def test_strict_utf8_decodes_a_feed_that_declares_no_charset(
    content_type: str | None,
) -> None:
    document = {"features": [{"attributes": {"CameraTitle": "Ærøbroen – Æ"}}]}
    http = MagicMock()
    http.get.return_value = _response(
        json.dumps(document, ensure_ascii=False).encode("utf-8"), content_type
    )

    assert Api(http).get_camera_catalog("wsdot") == document


# spec: CONN-PUBLIC-CAMERAS-MCP-R001.1
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R001.1")
def test_a_leading_byte_order_mark_is_ignored() -> None:
    document = {"features": []}
    http = MagicMock()
    http.get.return_value = _response(
        b"\xef\xbb\xbf" + json.dumps(document).encode("utf-8")
    )

    assert Api(http).get_camera_catalog("wsdot") == document


# spec: CONN-PUBLIC-CAMERAS-MCP-R002
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R002")
def test_the_declared_sources_map_onto_the_camera_class() -> None:
    entries = _source_entries(SOURCES)
    by_id = {entry["source_id"]: entry for entry in entries}

    assert set(by_id) == {
        "cameras_wsdot_catalog",
        "cameras_deldot_catalog",
        "cameras_vegvesen_catalog",
    }
    shapes = {
        "cameras_wsdot_catalog": (
            "features",
            "attributes.CameraID",
            "attributes.CameraTitle",
            {"registeredMark": "attributes.CameraID"},
        ),
        "cameras_deldot_catalog": (
            "videoCameras",
            "id",
            "title",
            {"registeredMark": "id"},
        ),
        "cameras_vegvesen_catalog": (
            "features",
            "properties.cameraId",
            "properties.description",
            {"registeredMark": "properties.cameraId"},
        ),
    }
    for source_id, (records_path, id_field, title_field, fields) in shapes.items():
        entry = by_id[source_id]
        assert entry["record_type"] == "Camera"
        assert entry["records_path"] == records_path
        assert entry["id_field"] == id_field
        assert entry["title_field"] == title_field
        assert entry["tool"] == "public_cameras_get_camera_catalog"
        assert entry["mapping"]["ontology_class"] == "Camera"
        assert entry["mapping"]["fields"] == fields


# spec: CONN-PUBLIC-CAMERAS-MCP-R003
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "public-cameras.ttl").read_text(encoding="utf-8")

    assert ":PublicCamerasSyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    for domain_class in (
        ":Camera a",
        ":CoverageVolume a",
        ":Aircraft a",
        ":Fix a",
        ":Track a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector redeclares {domain_class}"


# spec: CONN-PUBLIC-CAMERAS-MCP-R004
@pytest.mark.spec("CONN-PUBLIC-CAMERAS-MCP-R004")
def test_the_connector_never_tracks_a_person() -> None:
    for entry in _source_entries(SOURCES):
        assert "person" not in entry["record_type"].lower()
        assert "person" not in entry["mapping"]["ontology_class"].lower()
    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "public-cameras.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
