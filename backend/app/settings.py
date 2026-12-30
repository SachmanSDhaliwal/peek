import os

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://localhost/peek_development")
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
LINKS_PER_HOUR = int(os.environ.get("LINKS_PER_HOUR", "10"))
