"""Bounded public HTTP retrieval for the research helper."""

import base64
import hashlib
import http.client
import ipaddress
import json
import socket
import ssl
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, quote, urljoin, urlsplit, urlunsplit


class FetchError(Exception):
    """A public source could not be fetched within the configured limits."""


@dataclass(frozen=True)
class Page:
    url: str
    fetched_at: str
    content_type: str
    body: bytes


def public_url(url: str) -> str:
    if len(url) > 2048 or any(ord(char) < 32 or ord(char) == 127 for char in url):
        raise FetchError("Invalid public URL")
    try:
        parts = urlsplit(url)
        if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username is not None:
            raise FetchError("Only public HTTP(S) URLs without credentials are supported")
        host = parts.hostname.lower().rstrip(".").encode("idna").decode("ascii")
        expected_port = 443 if parts.scheme == "https" else 80
        if parts.port not in {None, expected_port}:
            raise FetchError("Only standard public HTTP(S) ports are supported")
    except (UnicodeError, ValueError) as error:
        raise FetchError("Invalid public URL") from error
    if host == "assetstore.unity.com" or host.endswith(".assetstore.unity.com"):
        raise FetchError("Use permitted search or user-provided evidence for the Unity Asset Store")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if host == "localhost" or host.endswith(".localhost") or (address and not address.is_global):
        raise FetchError("The destination must be a public address")
    if not host or "%" in host:
        raise FetchError("Invalid public hostname")
    for key, _ in parse_qsl(parts.query, keep_blank_values=True):
        name = key.casefold().replace("-", "_")
        if name in {"token", "access_token", "auth", "authorization", "key", "api_key",
                    "signature", "sig", "password"} or name.startswith(("x_amz_", "x_goog_")):
            raise FetchError("Use public URLs without query credentials")
    authority = f"[{host}]" if ":" in host else host
    path = quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~")
    query = quote(parts.query, safe="/?%:@!$&'()*+,;=-._~")
    return urlunsplit((parts.scheme, authority, path, query, ""))


def _remaining(deadline: float) -> float:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise FetchError("Request timed out")
    return remaining


def _read_body(response, connection, max_bytes: int, deadline: float) -> bytes:
    length = response.getheader("Content-Length")
    if length and length.isdecimal() and int(length) > max_bytes:
        raise FetchError("Response exceeds the byte limit")
    if response.getheader("Content-Encoding", "identity").lower() != "identity":
        raise FetchError("Unsupported response encoding")
    body = bytearray()
    while True:
        connection.settimeout(_remaining(deadline))
        chunk = response.read1(min(65536, max_bytes + 1 - len(body)))
        if not chunk:
            return bytes(body)
        body.extend(chunk)
        if len(body) > max_bytes:
            raise FetchError("Response exceeds the byte limit")


class PublicFetcher:
    def __init__(
        self, cache_dir: Path | None = None, *, refresh: bool = False,
        timeout: float = 8, max_bytes: int = 1024 * 1024, ttl: int = 3600,
    ):
        self.cache_dir = cache_dir
        self.refresh = refresh
        self.timeout = timeout
        self.max_bytes = max_bytes
        self.ttl = ttl
        self.pages: dict[str, Page] = {}
        self.cache_warning = False

    def _cache_path(self, url: str) -> Path:
        return self.cache_dir / (hashlib.sha256(url.encode()).hexdigest() + ".json")

    def _load(self, url: str) -> Page | None:
        if self.cache_dir is None or self.refresh:
            return None
        path = self._cache_path(url)
        try:
            if path.stat().st_size > 2 * self.max_bytes:
                return None
            data = json.loads(path.read_bytes())
            if not 0 <= time.time() - data["stored_at"] < self.ttl:
                return None
            final_url = public_url(data["url"])
            body = base64.b64decode(data["body"], validate=True)
            if len(body) > self.max_bytes:
                return None
            return Page(final_url, data["fetched_at"], data["content_type"], body)
        except FileNotFoundError:
            return None
        except (OSError, ValueError, TypeError, KeyError, FetchError):
            self.cache_warning = True
            return None

    def _save(self, url: str, page: Page) -> None:
        if self.cache_dir is None:
            return
        temporary = None
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.cache_dir, delete=False) as handle:
                temporary = Path(handle.name)
                json.dump({
                    "url": page.url, "fetched_at": page.fetched_at, "content_type": page.content_type,
                    "stored_at": time.time(), "body": base64.b64encode(page.body).decode("ascii"),
                }, handle)
            temporary.replace(self._cache_path(url))
        except OSError:
            self.cache_warning = True
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass

    def _request(self, url: str, deadline: float) -> tuple[int, str | None, str, bytes]:
        parts = urlsplit(url)
        host = parts.hostname
        port = 443 if parts.scheme == "https" else 80
        try:
            addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            if not addresses or any(not ipaddress.ip_address(info[4][0]).is_global for info in addresses):
                raise FetchError("The destination must resolve to a public address")

            def connect_address(_address, _timeout, _source_address):
                last_error = None
                for family, kind, protocol, _, address in addresses:
                    connection = socket.socket(family, kind, protocol)
                    try:
                        connection.settimeout(_remaining(deadline))
                        connection.connect(address)
                        return connection
                    except (OSError, FetchError) as error:
                        connection.close()
                        last_error = error
                raise last_error

            if parts.scheme == "https":
                client = http.client.HTTPSConnection(host, port, timeout=_remaining(deadline),
                                                      context=ssl.create_default_context())
            else:
                client = http.client.HTTPConnection(host, port, timeout=_remaining(deadline))
            # Use only addresses checked above while preserving the original hostname for TLS.
            client._create_connection = connect_address
            target = parts.path + ("?" + parts.query if parts.query else "")
            try:
                client.request("GET", target, headers={
                    "User-Agent": "Before-You-Build/0.3.0", "Accept-Encoding": "identity",
                    "Accept": "application/vnd.github+json" if host == "api.github.com" else "*/*",
                })
                connection = client.sock
                connection.settimeout(_remaining(deadline))
                with client.getresponse() as response:
                    content_type = response.getheader("Content-Type", "").split(";", 1)[0].lower()
                    body = _read_body(response, connection, self.max_bytes, deadline) if response.status == 200 else b""
                    return response.status, response.getheader("Location"), content_type, body
            finally:
                client.close()
        except (OSError, ValueError, http.client.HTTPException) as error:
            raise FetchError(f"Network request failed ({type(error).__name__})") from error

    def __call__(self, url: str) -> Page:
        original = public_url(url)
        if original in self.pages:
            return self.pages[original]
        cached = self._load(original)
        if cached is not None:
            self.pages[original] = cached
            return cached
        deadline = time.monotonic() + self.timeout
        current = original
        for _ in range(4):
            status, location, content_type, body = self._request(current, deadline)
            if status in {301, 302, 303, 307, 308} and location:
                destination = public_url(urljoin(current, location))
                if current.startswith("https:") and destination.startswith("http:"):
                    raise FetchError("HTTPS redirect downgraded to HTTP")
                current = destination
                continue
            if status != 200:
                detail = " (rate limited or access denied)" if status in {403, 429} else ""
                raise FetchError(f"HTTP {status}{detail}")
            page = Page(current, datetime.now(timezone.utc).isoformat(timespec="seconds"), content_type, body)
            self.pages[original] = page
            self.pages[current] = page
            self._save(original, page)
            return page
        raise FetchError("Public source exceeded the redirect limit")
