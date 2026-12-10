# CONN-PUBLIC-CAMERAS-MCP — Public Cameras connector

Owner: public-cameras-mcp.

## Outcome

The public-camera connector serves the state DOT and public-authority camera
catalog surface over MCP: one read tool per catalog operation, and the
declared ingest sources that map each catalogued camera onto the medulla
geospatial-v1 `:Camera` class — so public cameras enter the world model
through one vocabulary, with each source's licence and provenance on the
evidence spine, and with no person as a subject anywhere in the catalogs.

The landed catalog set is extensible and this spec names the landed feeds:
WSDOT (`data.wsdot.wa.gov/travelcenter/Cameras.json`, the primary catalog
whose host `PUBLIC_CAMERAS_BASE_URL` names), DelDOT
(`tmc.deldot.gov/json/videocamera.json`) and Statens vegvesen
(`ogckart-sn1.atlas.vegvesen.no`, the Norwegian road-camera OGC API feed).
A landing adds one row to the guarded catalog table and its declared source.

The connector serves the catalogs and the frame or stream URLs the catalogs
name; it never fetches, bundles or archives frames. A frame proxy is a separate surface and is out of this connector's scope.

## Caller chain

A caller reads a catalog through the served tool
`public_cameras_get_camera_catalog` and a camera's frame URL through
`public_cameras_get_camera_frame` (`public_cameras_mcp/api_client.py`); the
SDK serves one tool per `Api` method and the declared sources
(`public_cameras_mcp/connector_sources.py`) through `connector://resources`.
Ingestion rides the SDK source lifecycle (SCION-SOURCE-INGEST-R001: bounded
extract, durable receipts, checkpoint advance); the retention window for
these slow-changing catalogs is a governed engine fact (MEDULLA-GEOSPATIAL-R005)
— the connector holds no retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  streams map onto `:Camera`; a camera pose is a coarse estimate
  (`estimateKind` `estimated`, the method named at certification, rule 3) and
  the viewshed `CoverageVolume` is medulla math — Viewshed = medulla
  CoverageVolume math, computed natively in the engine; the connector
  computes nothing.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the source declarations and the
  `ontology_class` hints follow the geospatial live-feed family convention,
  with no hint outside the geospatial-v1 classes.

## Scope

In scope: the catalog operations, the source mappings, the prompts, skills and
ontology bookkeeping of the public-camera surface.
Out of scope: frame fetching and the frame proxy (a separate surface serves
frames; this surface names their URLs), face and plate data (plate
recognition is out of scope), server start, tests of SDK behavior, version
files, container rendering and gates (the SDK and pipelines own them); the
geospatial vocabulary itself (medulla); the viewshed math (the engine);
retention enforcement (the engine).

## Why a new spec

No spec in this repository owns the public-camera operations, and no connector
spec owns the DOT camera catalog surface. The geospatial vocabulary this
connector maps onto is owned by medulla (MEDULLA-GEOSPATIAL); the adapter
family convention is owned by scion-sdk (SCION-SOURCE-INGEST-R018). This
spec owns this connector's behavior against those contracts.

## User Scenarios & Testing

### User Story 1 - Read a camera catalog (Priority: P1)

An operator reads one landed camera catalog through the served tool.

**Acceptance Scenarios**:

1. **Given** the source `wsdot`, **When** the catalog tool runs, **Then** the reply is that catalog's document.
2. **Given** a source outside the landed catalog table, **When** the tool runs, **Then** it refuses before any request.

### User Story 2 - Read a camera frame URL (Priority: P1)

An operator asks which frame or stream URL a catalog names for one camera.

**Acceptance Scenarios**:

1. **Given** a landed source and a camera id the catalog names, **When** the frame tool runs, **Then** the reply is the URL the catalog names, and no frame is fetched.
2. **Given** a camera id outside the character set, **When** the frame tool runs, **Then** it refuses before any request.
3. **Given** a camera id the catalog does not name, **When** the frame tool runs, **Then** it refuses after the catalog read.

### User Story 3 - Ingest cameras (Priority: P1)

The SDK sweeps each declared source and lands each camera as a `Camera`.

**Acceptance Scenarios**:

1. **Given** the three declared sources, **When** the SDK loads them, **Then** each camera maps onto `Camera` with the catalog camera id as `registeredMark`.

### User Story 4 - Cameras, never people (Priority: P2)

A reviewer checks that no declaration models a person.

**Acceptance Scenarios**:

1. **Given** the sources, locations and ontology, **When** the check runs, **Then** none names a person class and no frame is stored.

### Edge Cases

- A source name is case sensitive, so `WSDOT` and `wsdot ` refuse.
- A camera id of 81 characters or more refuses.
- A camera id that starts with a dot refuses.
- A catalog whose records are not a list, or whose camera has no frame URL, refuses as an unknown camera.
- The camera id compares as text, so a numeric catalog id matches its text form.

## Assumptions

- The catalogs stay public documents that need no credential.
- The geospatial vocabulary stays owned by medulla and the sweep lifecycle by the SDK.
- Each catalog names its camera id and frame URL at the paths in the `CATALOGS` table.
