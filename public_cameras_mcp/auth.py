"""The one place the public-camera client is declared, from SDK components."""

from scion_sdk.auth.declare import NoAuth, client_factory

from .api_client import Api

# The public-camera catalogs are public documents: no outbound authentication.
# Auth scheme, TLS profile, delegation, retries and credential rotation are
# SDK components. PUBLIC_CAMERAS_BASE_URL names the primary catalog host
# (WSDOT, data.wsdot.wa.gov); each catalog feed has its own host, and the
# Api prefixes the per-source hosts from its guarded catalog table.
_http = client_factory(
    url_env="PUBLIC_CAMERAS_BASE_URL",
    auth=NoAuth(),
    tls="public-cameras",
    delegation=False,
)


def get_client() -> Api:
    """Return the public-camera client over the SDK-governed HTTP client."""
    return Api(_http())
