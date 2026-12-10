# Seam: geospatial live-feed convention

Provider: scion-sdk SCION-SOURCE-INGEST-R018
Consumer: public-cameras-mcp CONN-PUBLIC-CAMERAS-MCP-R002

## Wire shape

The source declaration follows the geospatial live-feed family convention. The SDK source lifecycle owns bounded sweeps, durable receipts and checkpoint advance (`SCION-SOURCE-INGEST-R001`). The connector holds no retention code.

## Refusal codes

The connector adds no refusal code to the sweep. The tools raise `ValueError`. The surface contract names the refusals `UNKNOWN_SOURCE`, `BAD_CAMERA_ID` and `UNKNOWN_CAMERA`.

## Authoritative types

The `source_meta` helper in `scion_sdk.ingest.live_declaration`.

## Test vectors

`tests/test_api_client.py::test_the_declared_sources_map_onto_the_camera_class`.
