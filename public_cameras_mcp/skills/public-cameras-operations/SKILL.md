---
name: public-cameras-operations
skill_type: skill
domain: connector
description: >-
  Read the public-camera catalogs through the connector's MCP tools. Use
  when answering questions about traffic or city cameras, camera positions,
  frame URLs or catalog recency.
---

# Public Cameras operations

1. Read a catalog with `public_cameras_get_camera_catalog`, naming the
   landed catalog (for example `wsdot`, `deldot`, `vegvesen`).
2. Answer a frame question with `public_cameras_get_camera_frame`: it names
   the source and the camera id and returns the frame or stream URL the
   catalog itself names. The surface serves the URL; it never fetches,
   bundles or archives frames.
3. Report cameras with their ids, names and the catalog they came from.
   Never invent a camera the catalog does not list.
4. The catalogs model cameras — infrastructure published by public
   authorities — never people: no answer names a natural person as a
   subject of the data, and no face or plate data is modeled.
