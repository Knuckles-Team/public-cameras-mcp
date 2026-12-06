"""Declared data sources: typed data the SDK reads with `load_declaration`.

The public-camera streams map onto the medulla geospatial-v1 vocabulary: one
catalogued camera becomes one :Camera (MEDULLA-GEOSPATIAL-R001; the mapping
contract's rule 2 — "assets are assets", and a public camera is :Camera)
through the `ontology_class` hint, never by re-declaring the class here. One
stream is declared per landed catalog, each with its own record shape: the
declared field carries the catalog mark (:registeredMark from the catalog's
camera id — the entity-resolution key); the camera's pose is a coarse
estimate (contract rule 3: :estimateKind estimated, the method named at
certification) and its viewshed :CoverageVolume is medulla math computed
natively in the engine — the connector computes nothing. Licence terms and
provenance ride the evidence spine (:sourceRef / artifacts) per the mapping
contract's rule 5: WSDOT's travel-information disclaimer (public "low
volume" feed), DelDOT's public traffic-camera streams via the DelDOT traffic
map, and Statens vegvesen's NLOD 2.0 (attribution required). Bounded sweeps
and durable receipts are the SDK source lifecycle (SCION-SOURCE-INGEST-R001);
the retention window for these slow-changing catalogs is a governed engine
fact (MEDULLA-GEOSPATIAL-R005) — the connector holds no retention code of
its own.
See CONN-PUBLIC-CAMERAS-MCP-R002 and the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="public_cameras_get_camera_catalog",
        source_id="cameras_wsdot_catalog",
        record_type="Camera",
        records_path="features",
        id_field="attributes.CameraID",
        title_field="attributes.CameraTitle",
        ontology_class="Camera",
        fields={"registeredMark": "attributes.CameraID"},
    ),
    source_meta(
        tool="public_cameras_get_camera_catalog",
        source_id="cameras_deldot_catalog",
        record_type="Camera",
        records_path="videoCameras",
        id_field="id",
        title_field="title",
        ontology_class="Camera",
        fields={"registeredMark": "id"},
    ),
    source_meta(
        tool="public_cameras_get_camera_catalog",
        source_id="cameras_vegvesen_catalog",
        record_type="Camera",
        records_path="features",
        id_field="properties.cameraId",
        title_field="properties.description",
        ontology_class="Camera",
        fields={"registeredMark": "properties.cameraId"},
    ),
)