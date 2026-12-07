"""MCP connector for the public-camera catalogs."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the public-camera catalogs. Read the landed catalogs; they "
        "are public documents — never invent a camera the catalog does not "
        "list, and serve the frame URLs the catalogs name without fetching "
        "frames."
    ),
)
