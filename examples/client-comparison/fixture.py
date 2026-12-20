"""Small original benchmark fixture. Intentionally unfinished; not product code."""
import csv
import io


def summarize_csv(text):
    """Return count and decimal total for the amount column (not implemented)."""
    raise NotImplementedError


def retry_delays(attempts,base,cap):
    """Intentionally buggy: cap must apply to every emitted delay."""
    return [base*2**n for n in range(attempts)]


def parse_flag(value):
    """Currently accepts only exact strings; documentation task must reflect this."""
    if value=='true':return True
    if value=='false':return False
    raise ValueError('unsupported flag')
