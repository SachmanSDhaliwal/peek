"""Limit how many links each visitor can make."""

import ipaddress

import redis

from app import cache, settings

KEY = "peek:made:"
ONE_HOUR = 60 * 60


def visitor(request):
    """Return the address that identifies this visitor."""
    address = request.client.host
    if settings.VISITOR_HEADER:  # Online, the line above is only the host's own server.
        address = request.headers.get(settings.VISITOR_HEADER, address)
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return address
    if ip.version == 6 and ip.ipv4_mapped is None:
        # One home gets a huge block of IPv6 addresses, so count the whole block as one visitor.
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return address


def made_too_many(visitor):
    """Count one more link for this visitor, and say whether they are over the limit."""
    key = KEY + visitor
    try:
        with cache.client.pipeline() as steps:  # Both steps happen together, or not at all.
            steps.set(key, 0, ex=ONE_HOUR, nx=True)  # First link: start at 0 with a one-hour timer.
            steps.incr(key)
            _, made = steps.execute()
    except redis.RedisError:
        return False  # We cannot count without Redis, so let people carry on.
    return made > settings.LINKS_PER_HOUR
