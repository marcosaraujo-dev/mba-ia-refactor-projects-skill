from datetime import datetime, timezone


def utc_now():
    """Data/hora UTC sem fuso, o formato já persistido no banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
