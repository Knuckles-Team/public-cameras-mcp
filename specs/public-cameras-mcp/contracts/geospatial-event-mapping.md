# Seam: camera mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: public-cameras-mcp CONN-PUBLIC-CAMERAS-MCP-R002

## Wire shape

The declared sources `cameras_wsdot_catalog`, `cameras_deldot_catalog` and `cameras_vegvesen_catalog` set `ontology_class` to `Camera` and `record_type` to `Camera`. Each names its own `records_path`, `id_field` and `title_field`. The field `registeredMark` reads the catalog camera id. The retention window is a governed engine fact (`MEDULLA-GEOSPATIAL-R005`). The connector never redeclares the class.

## Refusal codes

The connector adds no refusal code. The engine refuses a mapping onto an unknown class.

## Authoritative types

The geospatial-v1 `Camera` class in medulla. The `source_meta` helper in `scion_sdk.ingest.live_declaration`.

## Test vectors

`tests/test_api_client.py::test_the_declared_sources_map_onto_the_camera_class`.
