"""Switch a link off or on. Run with: bin/switch off abc123"""

import sys

import redis

from app import links
from app.database import pool


def main(arguments):
    if len(arguments) != 2 or arguments[0] not in ("off", "on"):
        return "Use it like this: bin/switch off abc123"
    choice, code = arguments
    try:
        with pool:
            if not links.set_disabled(code, choice == "off"):
                return f"There is no link with the code {code}"
    except redis.RedisError:
        return "Saved, but Redis did not answer, so previews may be wrong for an hour. Please run it again."
    print(f"{code} is now {choice}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
