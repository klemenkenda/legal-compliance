"""Streamable HTTP entry point for container deployments."""

import os

from mcp.server.transport_security import TransportSecuritySettings
from starlette.requests import Request
from starlette.responses import JSONResponse

from .server import mcp


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


def main() -> None:
    mcp.settings.host = os.environ.get("LEGAL_HTTP_HOST", "0.0.0.0")
    mcp.settings.port = int(os.environ.get("LEGAL_HTTP_PORT", "8000"))
    mcp.settings.stateless_http = True
    mcp.settings.json_response = True
    mcp.settings.transport_security = TransportSecuritySettings(
        allowed_hosts=os.environ.get(
            "LEGAL_ALLOWED_HOSTS", "atena.ijs.si:*,atena.ijs.si,localhost:*,127.0.0.1:*"
        ).split(","),
        allowed_origins=os.environ.get(
            "LEGAL_ALLOWED_ORIGINS", "https://chatgpt.com,https://atena.ijs.si"
        ).split(","),
    )
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
