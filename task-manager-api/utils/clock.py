from datetime import datetime, timezone


def utc_now():
    """Data/hora UTC sem fuso (formato já persistido no banco)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
