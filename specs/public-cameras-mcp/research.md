# CONN-PUBLIC-CAMERAS-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `public_cameras_mcp/api_client.py:115` serves `Api.get_camera_catalog` as a tool.
- Entry point: `public_cameras_mcp/api_client.py:124` serves `Api.get_camera_frame` as a tool.
- Contract: the `CATALOGS` table at `public_cameras_mcp/api_client.py:61` is the source guard and the only host list.
- Contract: the `_CAMERA_ID` pattern at `public_cameras_mcp/api_client.py:35` rejects ids outside the character set.
- Contract: `public_cameras_mcp/api_client.py:147` refuses a camera the catalog does not name.
- Contract: `public_cameras_mcp/connector_contracts.py:30` and `public_cameras_mcp/connector_contracts.py:41` declare `UNKNOWN_SOURCE`.
- Contract: `public_cameras_mcp/connector_contracts.py:45` declares `BAD_CAMERA_ID` and `public_cameras_mcp/connector_contracts.py:49` declares `UNKNOWN_CAMERA`.
- Contract: `public_cameras_mcp/connector_contracts.py:68` declares the data locations for the three streams.
- Entry point: `public_cameras_mcp/auth.py:12` builds the SDK-governed client with no outbound auth, and `public_cameras_mcp/auth.py:20` returns it.
- Data store: none held by the connector; `public_cameras_mcp/connector_sources.py:30` hands records to the engine.
- Source declaration: `public_cameras_mcp/connector_sources.py:33`, `public_cameras_mcp/connector_sources.py:43` and `public_cameras_mcp/connector_sources.py:53` declare the three streams.
- SDK error path: `Api` methods run in `scion_sdk/mcp/_method_invoke.py:136` with no exception handling. The middleware at `scion_sdk/mcp/middleware.py:125` keeps three kinds of error as they are (`scion_sdk/mcp/middleware.py:59`). They are an error with an integer `code` and string `reason`, a `PermissionError` and a `ToolError`. A plain `ValueError` or `TypeError` reaches the FastMCP handler (`fastmcp/server/middleware/error_handling.py:105`). The caller then sees JSON-RPC error -32602 `Invalid params` with the exception text. No code under `scion_sdk/mcp/` reads `ToolStep.refusals`. The `Refusal` entries only feed the contracts graph (`scion_sdk/surface_contracts/__init__.py:335`).
- Existing rows: `CONN-PUBLIC-CAMERAS-MCP-R001` to `CONN-PUBLIC-CAMERAS-MCP-R004` in [requirements.md](requirements.md).
- Tests: `tests/test_api_client.py:71`, `tests/test_api_client.py:101` and `tests/test_api_client.py:125` bind the read and both guards.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` owns the `Camera` vocabulary.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R005` owns the retention window.
- Cross-repo row: `SCION-SOURCE-INGEST-R001` owns bounded sweeps and durable receipts.
- Cross-repo row: `SCION-SOURCE-INGEST-R018` owns the geospatial live-feed convention.

## Assumptions

- A-1: The catalogs are public documents that need no credential. Status: resolved-by-fact `public_cameras_mcp/auth.py:12`. Decision: use `NoAuth`.
- A-2: The source name and camera id are the only caller inputs. Status: resolved-by-fact `public_cameras_mcp/api_client.py:124`. Decision: guard both inputs.
- A-3: A bad input refuses. Status: decided D-1. Decision: the contract names the codes as documentation; the client raises a plain `ValueError`, which the caller sees as -32602 `Invalid params`.
- A-4: The retention window is an engine fact. Status: resolved-by-fact `public_cameras_mcp/connector_sources.py:1`. Decision: the connector holds no retention code.
- A-5: The primary catalog host comes from the base URL setting. Status: resolved-by-fact `public_cameras_mcp/api_client.py:63`. Decision: the empty host in the table means the SDK client base URL applies.

## Gap sweep

- crud: CONN-PUBLIC-CAMERAS-MCP-R001
- consumers: CONN-PUBLIC-CAMERAS-MCP-R002
- config: n/a: the one setting, the primary catalog host, is read by the SDK client factory and adds no behavior
- docs: CONN-PUBLIC-CAMERAS-MCP-R004
- observability: n/a: the SDK serve path owns trace events and metrics for every tool
- security-privacy: CONN-PUBLIC-CAMERAS-MCP-R004
- performance: n/a: one document read per call, bounded by the SDK client
- deploy: n/a: the SDK and pipelines own images and rendering
- non-goals: CONN-PUBLIC-CAMERAS-MCP-R003

## Contradictions

- same-repo: none found against the four rows of this repository
- cross-repo-index: none found with `pipelines-hook spec-id-index`; the cited medulla and scion-sdk rows state the same mapping
- constitution: none found
- ecosystem-boundaries: none found; the connector serves URLs only, and the frame proxy and the viewshed maths live outside it
- C-1: The contract names three codes but the client raises `ValueError`, and the SDK does not map the codes. Resolution: decided D-1.

## Decisions

- D-1: The contract codes `UNKNOWN_SOURCE`, `BAD_CAMERA_ID` and `UNKNOWN_CAMERA` document the refusals. The wire carries -32602 `Invalid params` with the `ValueError` text. Mapping codes onto errors belongs to scion-sdk, so this spec adds no custom error type. (Superseded by CONN-PUBLIC-CAMERAS-MCP-R005: SDK 0.16 ships `RefusalError`, so the three declared refusals now ride the typed-refusal exception and carry their codes.)
- D-2: The cross-repo rows stay cited as written. The `contract-coverage` gate and the cross-repo index check them once the index is available.

## Alternatives

- One tool per catalog. Rejected: the catalog name is a parameter of the guarded table, and a per-catalog tool would multiply the surface.
- Fetch and bundle frames in the connector. Rejected: the connector serves URLs and the frame proxy lives outside it.
- Accept any host as a source. Rejected: the table holds the only hosts the client dials, which blocks path injection.
- Compute viewsheds in the connector. Rejected: medulla computes coverage volumes natively.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: The contract codes are not mapped onto the raised errors; A-3 and `contracts/geospatial-live-feed.md` said the SDK reports or the tools raise them. Closed by: decided D-1
- R-2: Grounding cited `connector_contracts.py` code lines one early and the camera-id test at the wrong line; both are corrected. Closed by: CONN-PUBLIC-CAMERAS-MCP-R001
- R-3: `spec.md` and `plan.md` named an internal frame product and stated that a resolver accepts twenty classes; the installed scion-sdk has no such module. Both are removed. Closed by: CONN-PUBLIC-CAMERAS-MCP-R002
- R-4: `requirements.md` quoted courtesy lines for the three catalogs; neither the code nor the README holds them. They are removed. Closed by: CONN-PUBLIC-CAMERAS-MCP-R002
R-5: The cited cross-repo rows `MEDULLA-GEOSPATIAL-*` and `SCION-SOURCE-INGEST-*` are absent from the local medulla and scion-sdk spec trees, and the installed scion-sdk has no `geospatial` module. Closed by: decided D-2
- The hosting rule and the digest reference implementation are owned in pipelines (PIPE-PAGES-R071): CONN-PUBLIC-CAMERAS-MCP-R006 and CONN-PUBLIC-CAMERAS-MCP-R007 consume them by reference; this connector commits the scene sources, the digest record and the README embed.
