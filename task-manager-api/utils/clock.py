from datetime import datetime, timezone


def utcnow():
    """UTC atual sem fuso, no mesmo formato das datas já persistidas."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
