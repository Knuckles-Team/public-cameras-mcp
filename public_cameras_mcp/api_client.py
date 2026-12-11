"""The public-camera catalog operations. The SDK serves one MCP tool per public method.

State DOT and public-authority camera catalogs publish their camera lists as
keyless JSON documents, one feed per catalog, each catalog on its own host:

- WSDOT (data.wsdot.wa.gov) serves the Washington State travel-center camera
  catalog as a GeoJSON feature document — the primary catalog whose host
  ``PUBLIC_CAMERAS_BASE_URL`` names;
- DelDOT (tmc.deldot.gov) serves the Delaware traffic-camera catalog as a
  JSON document of active cameras with their official HLS stream links;
- Statens vegvesen (ogckart-sn1.atlas.vegvesen.no) serves the Norwegian
  road-camera catalog as an OGC API GeoJSON feature document.

The catalogs are public documents — read-only, no authentication, no write
path. The catalog set is extensible: a landing adds one row to the guarded
catalog table below and its declared source in
:mod:`public_cameras_mcp.connector_sources`; the spec names the landed feeds.
Each camera becomes one :Camera fact of the medulla geospatial-v1 vocabulary
through the declared source mapping; the connector never redeclares a domain
class (CONN-PUBLIC-CAMERAS-MCP-R001/R002). The surface serves the catalogs
and the frame or stream URLs the catalogs name — it never fetches, bundles
or archives frames (the God's Eye View frame proxy is a separate surface,
out of this connector's scope).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from scion_sdk.exceptions import RefusalError

# A camera id as the landed catalogs spell it: alphanumerics with dots,
# underscores and hyphens, bounded in length. The character set is the
# id-injection guard: nothing outside it reaches a lookup or a URL.
_CAMERA_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")


@dataclass(frozen=True)
class _Catalog:
    """One landed camera catalog: its URL and the record paths of its shape.

    ``host`` is empty for the primary catalog, whose host the
    ``PUBLIC_CAMERAS_BASE_URL`` setting names; the Api prefixes the
    per-source hosts for every other catalog from this table.
    """

    host: str
    path: str
    records_path: str
    id_field: str
    title_field: str
    frame_field: str

    def url(self) -> str:
        return f"{self.host}{self.path}"


# The landed catalog table: the only source names the surface accepts and
# the only hosts the Api ever dials. The table IS the path-injection guard:
# a source name outside it refuses before any request is made.
CATALOGS = {
    "wsdot": _Catalog(
        host="",
        path="/travelcenter/Cameras.json",
        records_path="features",
        id_field="attributes.CameraID",
        title_field="attributes.CameraTitle",
        frame_field="attributes.ImageURL",
    ),
    "deldot": _Catalog(
        host="https://tmc.deldot.gov",
        path="/json/videocamera.json",
        records_path="videoCameras",
        id_field="id",
        title_field="title",
        frame_field="urls.m3u8s",
    ),
    "vegvesen": _Catalog(
        host="https://ogckart-sn1.atlas.vegvesen.no",
        path="/ogc/features/v1/collections/datex_3_1:CctvSimple/items"
        "?f=application/geo%2Bjson&limit=5000",
        records_path="features",
        id_field="properties.cameraId",
        title_field="properties.description",
        frame_field="properties.stillImageUrl",
    ),
}


def _at(record: Any, path: str) -> Any:
    """The value a dotted record path names, or None when any step is missing."""
    value = record
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


class Api:
    """One method per public-camera catalog operation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def _catalog(self, source: str) -> _Catalog:
        catalog = CATALOGS.get(source)
        if catalog is None:
            raise RefusalError(
                "UNKNOWN_SOURCE",
                f"source {source!r} is not a landed public-camera catalog "
                f"(landed: {', '.join(sorted(CATALOGS))})",
            )
        return catalog

    def get_camera_catalog(self, source: str) -> dict[str, Any]:
        """GET the catalog document: read one landed public-camera catalog.

        `source` names a landed catalog (for example wsdot, deldot,
        vegvesen). Read-only: the catalogs are public documents; a source
        outside the landed catalog table refuses before any request.
        """
        return self._http.get(self._catalog(source).url()).json()

    def get_camera_frame(self, source: str, camera_id: str) -> str:
        """Read the frame or stream URL one catalog names for one camera.

        `source` names a landed catalog and `camera_id` the camera within
        it; the answer is the frame or stream URL the catalog document
        itself names for that camera — the connector serves the URL and
        never fetches, bundles or archives frames. A source outside the
        landed catalog table, or an id outside the camera-id character
        set, refuses before any request; a camera the catalog does not
        name refuses after the read.
        """
        catalog = self._catalog(source)
        if not _CAMERA_ID.fullmatch(camera_id):
            raise RefusalError(
                "BAD_CAMERA_ID", f"camera id {camera_id!r} is not a catalog camera id"
            )
        document = self._http.get(catalog.url()).json()
        records = _at(document, catalog.records_path)
        if isinstance(records, list):
            for record in records:
                mark = _at(record, catalog.id_field)
                if mark is not None and str(mark) == camera_id:
                    url = _at(record, catalog.frame_field)
                    if isinstance(url, str) and url.strip():
                        return url
        raise RefusalError(
            "UNKNOWN_CAMERA",
            f"the {source} catalog names no camera with id {camera_id!r}",
        )
