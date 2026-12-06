# public-cameras-mcp

MCP connector for the public-camera catalogs. The SDK serves everything over MCP:
tools, prompts, skills, ontology resources and the data-source declaration
(`connector://resources`).

    pip install public-cameras-mcp
    public-cameras-mcp --transport stdio

Settings: `PUBLIC_CAMERAS_BASE_URL` — the primary catalog host (WSDOT,
`https://data.wsdot.wa.gov`). Each catalog feed has its own host; the Api
prefixes the per-source hosts from its guarded catalog table. The catalogs
are public documents: no token is required.

The landed catalog set is extensible and named by the spec: WSDOT
(`data.wsdot.wa.gov`), DelDOT (`tmc.deldot.gov`) and Statens vegvesen
(`ogckart-sn1.atlas.vegvesen.no`). Each catalogued camera becomes one
`Camera` fact of the medulla geospatial-v1 vocabulary through the declared
source mapping — the connector never re-declares a domain class, models
cameras (infrastructure, never people), serves the frame or stream URLs the
catalogs name without ever fetching, bundling or archiving frames, and
leaves bounded sweeps, durable receipts and the retention window to the SDK
and the engine. See `specs/public-cameras-mcp/`.