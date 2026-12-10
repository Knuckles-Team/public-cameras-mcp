"""What the public-camera surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
Each location holds the medulla geospatial-v1 class the stream maps onto
(:Camera, MEDULLA-GEOSPATIAL-R001; the mapping contract's rule 2); the
connector's own ontology declares only its sync-lifecycle bookkeeping
(CONN-PUBLIC-CAMERAS-MCP-R003).
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-camera-catalog",
        (
            ToolStep(
                "public_cameras_get_camera_catalog",
                params=("source",),
                result=("features", "videoCameras"),
                refusals=(
                    Refusal(
                        "UNKNOWN_SOURCE",
                        "the source names no landed public-camera catalog",
                    ),
                    Refusal(
                        "FEED_NOT_DECODABLE",
                        "the catalog body is not decodable as the charset the response declares or as strict UTF-8",
                    ),
                ),
            ),
            ToolStep(
                "public_cameras_get_camera_frame",
                params=("source", "camera_id"),
                result=("frame_url",),
                refusals=(
                    Refusal(
                        "UNKNOWN_SOURCE",
                        "the source names no landed public-camera catalog",
                    ),
                    Refusal(
                        "BAD_CAMERA_ID",
                        "the camera id is outside the catalog camera-id character set",
                    ),
                    Refusal(
                        "UNKNOWN_CAMERA",
                        "the catalog names no camera with that id",
                    ),
                    Refusal(
                        "FEED_NOT_DECODABLE",
                        "the catalog body is not decodable as the charset the response declares or as strict UTF-8",
                    ),
                ),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-camera-catalog",
        tools=(
            "public_cameras_get_camera_catalog",
            "public_cameras_get_camera_frame",
        ),
        prompts=("public-cameras-operator", "public-cameras-steward"),
        skills=("public-cameras-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "cameras_wsdot_catalog",
        ("Camera",),
        "PUBLIC_CAMERAS_BASE_URL",
        "public_cameras_get_camera_catalog",
        federation_key="attributes.CameraID",
    ),
    DataLocation(
        "cameras_deldot_catalog",
        ("Camera",),
        "PUBLIC_CAMERAS_BASE_URL",
        "public_cameras_get_camera_catalog",
        federation_key="id",
    ),
    DataLocation(
        "cameras_vegvesen_catalog",
        ("Camera",),
        "PUBLIC_CAMERAS_BASE_URL",
        "public_cameras_get_camera_catalog",
        federation_key="properties.cameraId",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-camera-catalog",)),)
