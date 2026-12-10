# CONN-PUBLIC-CAMERAS-MCP — Plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).
Component: Connector
Code: ../../public_cameras_mcp/api_client.py ../../public_cameras_mcp/connector_sources.py ../../tests/

## Summary

The connector serves two read tools over the public camera catalogs and declares three ingest sources that map each camera onto `Camera`. A fleet agent reaches it through arbora. The runtime owner is `scion-sdk`, whose `Connector` and `client_factory` this package reuses.

## Technical Context

- **Language/Version**: Python 3.12–3.14
- **Primary Dependencies**: `scion-sdk`
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest over a mocked client; the SDK plugin covers SDK behavior
- **Target Platform**: Linux containers built by the pipelines images
- **Project Type**: connector (MCP server)
- **Performance Goals**: one document read per call
- **Constraints**: no credential; read-only; no frame fetching; no retention code
- **Scale/Scope**: two tools, three sources, one bookkeeping ontology

## Constitution Check

- One owner per concept: pass. The connector owns calls and mappings; medulla owns the vocabulary.
- Connectors depend on the SDK only: pass.
- No ratchets: pass. No row adds a suppression.

## Project Structure

```text
public_cameras_mcp/__init__.py            existing  Connector declaration
public_cameras_mcp/api_client.py          existing  catalog table, reads and guards
public_cameras_mcp/auth.py                existing  client from SDK components
public_cameras_mcp/connector_contracts.py existing  tool use, links, locations, roles
public_cameras_mcp/connector_sources.py   existing  declared ingest sources
public_cameras_mcp/ontology/              existing  bookkeeping ontology
tests/test_api_client.py                  existing  bound tests
```

## Phase 0: Research

No unknowns. [research.md](research.md) grounds each caller, contract and cross-repo row.

## Phase 1: Design

- **Owner:** public-cameras-mcp owns every row; `scion-sdk` owns the runtime and ingest lifecycle.
- **Cohesion:** one method per catalog operation; the source declarations are data.
- **Dependency direction:** the package depends on `scion-sdk` only.
- **Interface depth:** None. The tools reuse the SDK `Connector` registration; the `CATALOGS` table is the one data seam.
- **Special cases:** a source outside the table or a camera id outside the character set refuses before any request.
- **State:** none.
- **Environment:** Python 3.12–3.14; the tests mock the HTTP client and open no socket.

## Phase 2: Task approach

`tasks.md` holds one task line per requirement row: the tools, the sources, the ontology, then the ethics check.

## Complexity Tracking

None. No row adds a suppression, an exception or a second client.

## Build contract

The repository pre-commit hooks apply. The offline suite has no live-network dependency, and each row has a bound test that runs.

## Production caller chain

1. A fleet agent reaches the server through arbora over MCP.
2. The `Connector` in `public_cameras_mcp/__init__.py` serves `Api.get_camera_catalog` and `Api.get_camera_frame` as tools.
3. The SDK source lifecycle reads `SOURCES` and calls the catalog tool for each sweep.

## Cross-repo seams

- `MEDULLA-GEOSPATIAL-R001`: the streams map onto `Camera` ([contract](contracts/geospatial-event-mapping.md)).
- `SCION-SOURCE-INGEST-R018`: the sources follow the live-feed convention ([contract](contracts/geospatial-live-feed.md)).

## Architecture

`public_cameras_mcp/api_client.py` holds one method per catalog operation
with the landed-catalog-table guard on the source and the camera-id
character-set guard on the id. `public_cameras_mcp/auth.py` builds
the client from SDK components (`NoAuth` — the catalogs are public
documents). The SDK `Connector` and `run` entry serve one tool per method,
the prompts, skills, ontology resources and the source declaration.

## Interfaces

Entry point `scion_sdk.connector`: `public-cameras-mcp = "public_cameras_mcp:connector"`.
Settings: `PUBLIC_CAMERAS_BASE_URL` — the primary catalog host (WSDOT); each
catalog feed has its own host and the Api prefixes the per-source hosts from
its guarded catalog table. Tools: `public_cameras_get_camera_catalog`,
`public_cameras_get_camera_frame`. Sources: `cameras_wsdot_catalog`,
`cameras_deldot_catalog`, `cameras_vegvesen_catalog` → `Camera`
(geospatial-v1).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`. Paging and
bounded extract: the SDK source lifecycle. The geospatial vocabulary and its
shapes: medulla geospatial-v1 (MEDULLA-GEOSPATIAL-R001/R002). The adapter
family convention: scion-sdk SCION-SOURCE-INGEST-R018/R018.1. A frame
proxy is a separate surface, out of this connector, which serves URLs only.

## Decisions

- One read tool per catalog operation, not one tool per catalog: the catalog
  name is a parameter of the guarded table (never a dispatch tool), and the
  frame URL is its own operation because it answers a different question.
- The guarded catalog table is the path-injection guard: only the landed
  source names and hosts exist in code; anything else refuses before a
  request. The base-url setting names the primary catalog host; the Api
  prefixes the per-source hosts for the rest.
- The frame read serves the URL the catalog names and never fetches frames:
  bundling or archiving frames is out of this surface by design (a separate
  surface proxies frames).
- Bookkeeping-only ontology: the connector declares `PublicCamerasSyncRun`,
  never a second copy of `Camera` (the medulla mapping contract).
- Camera poses are coarse estimates (`estimateKind` `estimated`, method
  named at certification, contract rule 3); the viewshed `CoverageVolume` is
  medulla CoverageVolume math — the connector computes nothing.
- No retention code: the window fact is governed engine-side (R005).
- Public documents need no token: `NoAuth`, no secret in source or config.

## Geospatial mapping

The streams roll up onto medulla's geospatial-v1 `:Camera` through the
`ontology_class` hint in `public_cameras_mcp/connector_sources.py`; the
package ontology holds only this connector's sync-lifecycle bookkeeping and
never redeclares a domain class. Binding contracts: medulla
`specs/geospatial-world-model/contracts/connector-geospatial-mapping.md` and
scion-sdk `specs/scion-source-ingest/contracts/geospatial-live-feed.md`.
