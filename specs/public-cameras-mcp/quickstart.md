# CONN-PUBLIC-CAMERAS-MCP quickstart

Run the served proof from a fresh checkout after `uv sync --locked --extra test`:

- `uv run pytest tests/test_api_client.py::test_the_camera_catalog_reads_its_document -q`
- `uv run pytest tests/test_api_client.py::test_a_camera_id_outside_the_character_set_refuses -q`
- `uv run pytest tests/test_api_client.py -q`

The served scenario reads one catalog through `Api.get_camera_catalog`. The ingest scenario loads the declared sources and checks their mapping onto `Camera`.
