
import ipaddress
import json
import socket
from urllib.parse import urlparse

import httpx
import yaml
from bs4 import BeautifulSoup


def validate_url(url: str) -> bool:
    """
    Validate documentation URLs before fetching them.
    Only HTTPS URLs resolving to public IP addresses are accepted.
    """

    try:
        parsed = urlparse(url)

        if parsed.scheme != "https":
            raise ValueError("Only HTTPS documentation URLs are allowed.")

        if not parsed.hostname:
            raise ValueError("URL hostname is missing.")

        if parsed.username or parsed.password:
            raise ValueError("URLs containing credentials are not allowed.")

        if parsed.port not in (None, 443):
            raise ValueError("Only the standard HTTPS port is allowed.")

        hostname = parsed.hostname

        if hostname == "localhost":
            raise ValueError("Localhost URLs are not allowed.")

        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Hostname did not resolve.")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Documentation URL resolves to a non-public IP address."
                )

        return True

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            f"URL validation failed: {str(exc)}"
        ) from exc


def _fetch_documentation(url: str) -> tuple[str, str]:
    """
    Fetch documentation without automatically following redirects.
    Returns response text and content type.
    """

    validate_url(url)

    with httpx.Client(
        timeout=30.0,
        follow_redirects=False,
        headers={"User-Agent": "CloudEagle-Documentation-Parser/1.0"}
    ) as client:

        response = client.get(url)

        if response.is_redirect:
            raise ValueError(
                "Redirects are not automatically followed. "
                "Provide the final HTTPS documentation URL."
            )

        response.raise_for_status()

        content_type = response.headers.get(
            "content-type", ""
        ).lower()

        return response.text, content_type


def parse_openapi_spec(url: str) -> dict:
    """
    Download and parse an OpenAPI JSON or YAML specification.
    """

    text, content_type = _fetch_documentation(url)

    try:
        if (
            "json" in content_type
            or url.lower().split("?")[0].endswith(".json")
        ):
            specification = json.loads(text)
            document_format = "JSON"
        else:
            specification = yaml.safe_load(text)
            document_format = "YAML"

    except Exception as exc:
        raise ValueError(
            f"Unable to parse API specification: {str(exc)}"
        ) from exc

    if not isinstance(specification, dict):
        raise ValueError("OpenAPI specification must be a JSON/YAML object.")

    if not isinstance(specification.get("paths"), dict):
        raise ValueError("OpenAPI specification has no valid paths object.")

    if not isinstance(specification.get("info"), dict):
        raise ValueError("OpenAPI specification has no valid info object.")

    version = str(specification.get("openapi", ""))

    if not version.startswith("3."):
        raise ValueError(
            f"Unsupported OpenAPI version: {version or 'not specified'}"
        )

    return {
        "title": specification["info"].get("title", "Unknown API"),
        "version": specification["info"].get("version", "Unknown"),
        "specification_version": version,
        "url": url,
        "format": document_format,
        "documentation_text": specification,
        "path_count": len(specification["paths"])
    }


def parse_documentation(url: str) -> dict:
    """
    Retrieve ordinary HTML or Markdown documentation.
    """

    text, content_type = _fetch_documentation(url)

    if "html" in content_type or "<html" in text[:1000].lower():
        soup = BeautifulSoup(text, "html.parser")

        for element in soup(["script", "style", "nav", "footer"]):
            element.decompose()

        extracted_text = soup.get_text(
            separator="\n",
            strip=True
        )
    else:
        extracted_text = text

    return {
        "url": url,
        "content_type": content_type,
        "documentation_text": extracted_text
    }
