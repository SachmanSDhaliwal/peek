"""Follow a link to its final page, without ever visiting a private address."""

import http.client
import ipaddress
import socket
import ssl
import threading
import time
from socket import create_connection, getaddrinfo
from urllib.parse import urljoin, urlsplit

from pydantic import HttpUrl, TypeAdapter

MAX_VISITS = 6
MAX_AT_ONCE = 10  # The backend handles about 40 requests at once, so leave room for the rest.
SECONDS_PER_VISIT = 3
SECONDS_IN_TOTAL = 6
PORTS = {80, 443}  # The normal web ports, so nobody can use us to poke at other programs.
REDIRECTS = {301, 302, 303, 307, 308}

web_link = TypeAdapter(HttpUrl)
tls = ssl.create_default_context()
places = threading.BoundedSemaphore(MAX_AT_ONCE)


class PrivateAddress(Exception):
    pass


def follow_if_free(url):
    """Follow the link, or return None at once if too many are being followed already."""
    if not places.acquire(blocking=False):
        return None
    try:
        return follow(url)
    finally:
        places.release()


def follow(url):
    """Return the last address we reached, and how it went: "arrived", "private" or "unknown"."""
    deadline = time.monotonic() + SECONDS_IN_TOTAL
    try:
        for _ in range(MAX_VISITS):
            seconds = min(SECONDS_PER_VISIT, deadline - time.monotonic())
            if seconds <= 0:
                break
            next_url = visit(url, seconds)
            if next_url is None:
                return {"url": url, "status": "arrived"}
            url = next_url
    except PrivateAddress:
        return {"url": url, "status": "private"}
    except (OSError, ValueError, http.client.HTTPException):
        pass  # The site is down, too slow, or replied with nonsense.
    return {"url": url, "status": "unknown"}


def visit(url, seconds):
    """Ask for one page. Return where it redirects to, or None if it is the final page."""
    parts = urlsplit(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    address = public_address(parts.hostname)
    if port not in PORTS:
        raise ValueError("Not a normal web port")

    # Connect to the exact address we checked. Looking the name up again could give another one.
    connection = create_connection((address, port), timeout=seconds)
    if parts.scheme == "https":
        connection = tls.wrap_socket(
            connection, server_hostname=parts.hostname, do_handshake_on_connect=False
        )
    # A site could reply one letter at a time to keep us waiting, so hang up when time is up.
    alarm = threading.Timer(seconds, hang_up, [connection])
    alarm.start()
    try:
        if parts.scheme == "https":
            connection.do_handshake()
        page = http.client.HTTPConnection(parts.hostname, port)
        page.sock = connection
        path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
        page.request("GET", path, headers={"Host": parts.hostname, "User-Agent": "Peek link preview"})
        reply = page.getresponse()  # Reads the headers only, never the page itself.
        target = reply.getheader("Location")
        if reply.status not in REDIRECTS or not target:
            return None
        return str(web_link.validate_python(urljoin(url, target)))
    finally:
        alarm.cancel()
        connection.close()


def public_address(host):
    """Look up a name, and refuse if any of its addresses is private."""
    # IPv4 only, because IPv6 has many ways to write a private address in disguise.
    found = getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)
    addresses = [ipaddress.ip_address(entry[4][0]) for entry in found]
    if any(not address.is_global or address.is_multicast for address in addresses):
        raise PrivateAddress(host)
    return str(addresses[0])


def hang_up(connection):
    try:
        socket.socket.shutdown(connection, socket.SHUT_RDWR)
    except OSError:
        pass  # Already closed.
