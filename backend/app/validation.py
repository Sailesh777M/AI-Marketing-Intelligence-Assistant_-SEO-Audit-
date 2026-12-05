import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit

from fastapi import HTTPException


def normalize_url(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A website URL is required.")
    value = value.strip()
    if "://" not in value:
        value = "https://" + value
    parts = urlsplit(value)
    if parts.scheme.lower() not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are supported.")
    if not parts.hostname or parts.username or parts.password:
        raise ValueError("Enter a valid public website URL without credentials.")
    if parts.port and not 1 <= parts.port <= 65535:
        raise ValueError("The URL contains an invalid port.")
    path = parts.path or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


def validate_public_host(url: str) -> None:
    parts = urlsplit(url)
    host = parts.hostname
    if not host:
        raise ValueError("URL has no hostname.")
    if host.lower() == "localhost" or host.lower().endswith(".localhost") or host.lower().endswith(".local"):
        raise ValueError("Private, local, and internal network hosts cannot be audited.")
    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            addresses = {ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host, parts.port or (443 if parts.scheme == "https" else 80), type=socket.SOCK_STREAM)}
        except (socket.gaierror, OSError):
            raise ValueError("The website hostname could not be resolved.")
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Private, local, and internal network addresses cannot be audited.")


def request_url(value: str) -> str:
    try:
        url = normalize_url(value)
        validate_public_host(url)
        return url
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
