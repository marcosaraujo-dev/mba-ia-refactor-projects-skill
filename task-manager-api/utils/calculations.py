from utils.constants import PERCENT


def percentage(part, total):
    """Percentual com duas casas; 0 quando o total é zero."""
    if total == 0:
        return 0
    return round((part / total) * PERCENT, 2)
