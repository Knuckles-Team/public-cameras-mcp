# public-cameras-mcp

![PyPI - Version](https://img.shields.io/pypi/v/public-cameras-mcp)
![PyPI - License](https://img.shields.io/pypi/l/public-cameras-mcp)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/public-cameras-mcp)

> MCP connector for the public-camera catalogs.

**Narrated overview:** [watch the video (about a minute)](https://github.com/Knuckles-Team/public-cameras-mcp/releases/download/video-0.1.0/final.mp4) ·
[poster frame](https://github.com/Knuckles-Team/public-cameras-mcp/releases/download/video-0.1.0/poster.png)

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

The landed catalog set is extensible and named by the spec: WSDOT
(`data.wsdot.wa.gov`), DelDOT (`tmc.deldot.gov`) and Statens vegvesen
(`ogckart-sn1.atlas.vegvesen.no`). Each catalogued camera becomes one
`Camera` fact of the medulla geospatial-v1 vocabulary through the declared
source mapping — the connector never redeclares a domain class, models
cameras (infrastructure, never people), serves the frame or stream URLs the
catalogs name without ever fetching, bundling or archiving frames, and
leaves bounded sweeps, durable receipts and the retention window to the SDK
and the engine. See `specs/public-cameras-mcp/`.

## Tools

The SDK serves one tool per `Api` method of `public_cameras_mcp/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `public_cameras_get_camera_catalog` | GET the catalog document: read one landed public-camera catalog. |
| `public_cameras_get_camera_frame` | Read the frame or stream URL one catalog names for one camera. |

## Data sources

Declared in `public_cameras_mcp/connector_sources.py` and served as `connector://resources`.

| Source | Tool | Record type |
|---|---|---|
| `cameras_wsdot_catalog` | `public_cameras_get_camera_catalog` | `Camera` |
| `cameras_deldot_catalog` | `public_cameras_get_camera_catalog` | `Camera` |
| `cameras_vegvesen_catalog` | `public_cameras_get_camera_catalog` | `Camera` |

## Installation

```bash
pip install public-cameras-mcp
public-cameras-mcp --transport stdio
```

For HTTP, `public-cameras-mcp --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `PUBLIC_CAMERAS_BASE_URL` | Endpoint |

`PUBLIC_CAMERAS_BASE_URL` — the primary catalog host (WSDOT,
`https://data.wsdot.wa.gov`). Each catalog feed has its own host; the Api
prefixes the per-source hosts from its guarded catalog table. The catalogs
are public documents: no token is required.

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/public-cameras-mcp/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
