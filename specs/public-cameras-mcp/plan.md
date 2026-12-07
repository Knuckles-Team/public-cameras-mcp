# CONN-PUBLIC-CAMERAS-MCP — Plan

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
family convention: scion-sdk SCION-SOURCE-INGEST-R018/R018.1. The frame
proxy itself: God's Eye View's server-side frame surface — out of this
connector, which serves URLs only.

## Decisions

- One read tool per catalog operation, not one tool per catalog: the catalog
  name is a parameter of the guarded table (never a dispatch tool), and the
  frame URL is its own operation because it answers a different question.
- The guarded catalog table is the path-injection guard: only the landed
  source names and hosts exist in code; anything else refuses before a
  request. The base-url setting names the primary catalog host; the Api
  prefixes the per-source hosts for the rest.
- The frame read serves the URL the catalog names and never fetches frames:
  bundling or archiving frames is out of this surface by design (GEV proxies
  frames server-side).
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
