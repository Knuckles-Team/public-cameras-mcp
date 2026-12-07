# CONN-PUBLIC-CAMERAS-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-PUBLIC-CAMERAS-MCP-R001` | `tests/test_api_client.py::test_the_camera_catalog_reads_its_document` |
| T-002 | `CONN-PUBLIC-CAMERAS-MCP-R001` | `tests/test_api_client.py::test_a_source_outside_the_landed_catalog_table_refuses` |
| T-003 | `CONN-PUBLIC-CAMERAS-MCP-R001` | `tests/test_api_client.py::test_a_camera_id_outside_the_character_set_refuses` |
| T-004 | `CONN-PUBLIC-CAMERAS-MCP-R001` | `tests/test_api_client.py::test_the_frame_read_returns_the_url_the_catalog_names` |
| T-005 | `CONN-PUBLIC-CAMERAS-MCP-R001` | `tests/test_api_client.py::test_a_camera_the_catalog_does_not_name_refuses` |
| T-006 | `CONN-PUBLIC-CAMERAS-MCP-R002` | `tests/test_api_client.py::test_the_declared_sources_map_onto_the_camera_class` |
| T-007 | `CONN-PUBLIC-CAMERAS-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-008 | `CONN-PUBLIC-CAMERAS-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.
