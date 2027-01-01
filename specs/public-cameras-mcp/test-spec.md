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
| T-009 | `CONN-PUBLIC-CAMERAS-MCP-R001.1` | `tests/test_api_client.py::test_the_recorded_non_utf8_feed_refuses_by_name` |
| T-010 | `CONN-PUBLIC-CAMERAS-MCP-R001.1` | `tests/test_api_client.py::test_a_declared_charset_decodes_the_recorded_feed` |
| T-011 | `CONN-PUBLIC-CAMERAS-MCP-R001.1` | `tests/test_api_client.py::test_an_unknown_declared_charset_refuses` |
| T-012 | `CONN-PUBLIC-CAMERAS-MCP-R001.1` | `tests/test_api_client.py::test_strict_utf8_decodes_a_feed_that_declares_no_charset` |
| T-013 | `CONN-PUBLIC-CAMERAS-MCP-R001.1` | `tests/test_api_client.py::test_a_leading_byte_order_mark_is_ignored` |
| T-014 | `CONN-PUBLIC-CAMERAS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` |
| T-015 | `CONN-PUBLIC-CAMERAS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_stays_inside_the_sentence_ceiling` |
| T-016 | `CONN-PUBLIC-CAMERAS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_names_its_grounding` |
| T-017 | `CONN-PUBLIC-CAMERAS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_holds_no_private_content` |
| T-018 | `CONN-PUBLIC-CAMERAS-MCP-R007` | `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` |
| T-019 | `CONN-PUBLIC-CAMERAS-MCP-R007` | `tests/test_repo_video_source.py::test_the_readme_links_the_video_by_release_asset_url` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-PUBLIC-CAMERAS-MCP-R001` | CONN-PUBLIC-CAMERAS-MCP-R001 (a source or camera id outside its guard refuses) | n/a: the SDK client owns the HTTP dependency | n/a: the tools hold no shared state | CONN-PUBLIC-CAMERAS-MCP-R001 (a camera the catalog does not name refuses after the read) | n/a: each read is a GET and safe to repeat | n/a: the SDK client owns the timeout; the one large catalog request asks for at most 5000 features | n/a: the catalogs are public documents read with no credential | CONN-PUBLIC-CAMERAS-MCP-R001 (a new catalog adds one table row and one source, with no stored data) |
| `CONN-PUBLIC-CAMERAS-MCP-R001.1` | CONN-PUBLIC-CAMERAS-MCP-R001.1 (a body that fails its declared charset or strict UTF-8 refuses by name and carries no feed text) | n/a: the SDK client owns the HTTP dependency and delivers the body | n/a: each read decodes its own response body | n/a: a read returns the parsed document or refuses and never returns partial text | n/a: each read is a GET and safe to repeat | n/a: the SDK client owns the timeout; decoding one bounded body is linear | n/a: the catalogs are public documents read with no credential | CONN-PUBLIC-CAMERAS-MCP-R001.1 (the recorded fixture pins the decode of a landed feed) |
| `CONN-PUBLIC-CAMERAS-MCP-R002` | CONN-PUBLIC-CAMERAS-MCP-R001 (the source tool refuses a bad source name) | CONN-PUBLIC-CAMERAS-MCP-R001 (the sources read through the catalog tool) | n/a: the SDK source lifecycle owns sweeps | n/a: the SDK source lifecycle owns receipts and checkpoints | n/a: the SDK source lifecycle owns replay | n/a: the SDK source lifecycle bounds each sweep | n/a: the sources read public catalogs | n/a: the declaration is static data and the engine owns retention |
| `CONN-PUBLIC-CAMERAS-MCP-R003` | n/a: the ontology file takes no input | CONN-PUBLIC-CAMERAS-MCP-R002 (the domain class comes from the source hints) | n/a: the ontology file is static | n/a: the ontology file loads whole | n/a: the ontology file is static | n/a: no I/O beyond a file read | n/a: the ontology holds no credential or data | CONN-PUBLIC-CAMERAS-MCP-R003 (a domain class in this file fails the test) |
| `CONN-PUBLIC-CAMERAS-MCP-R004` | CONN-PUBLIC-CAMERAS-MCP-R004 (a person class in a declaration fails the test) | n/a: the check reads local declarations | n/a: the check is static | n/a: the check reads local declarations | n/a: the check is a pure read | n/a: no I/O beyond file reads | CONN-PUBLIC-CAMERAS-MCP-R004 (no person subject exists to authorize) | CONN-PUBLIC-CAMERAS-MCP-R002 (a changed mapping reruns the same check) |
| `CONN-PUBLIC-CAMERAS-MCP-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-PUBLIC-CAMERAS-MCP-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-PUBLIC-CAMERAS-MCP-R006` | `CONN-PUBLIC-CAMERAS-MCP-R006` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-PUBLIC-CAMERAS-MCP-R007` | `CONN-PUBLIC-CAMERAS-MCP-R007` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |

## Row test entries

- `CONN-PUBLIC-CAMERAS-MCP-R006`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-PUBLIC-CAMERAS-MCP-R007`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-PUBLIC-CAMERAS-MCP-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
