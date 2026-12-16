from constants import PERCENT


def completion_rate(done, total):
    if total == 0:
        return 0
    return round((done / total) * PERCENT, 2)
