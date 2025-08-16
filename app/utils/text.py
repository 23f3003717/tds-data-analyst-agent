import re

def find_url(text: str):
    # crude URL detector for “Scrape … It is at the URL: …”
    m = re.search(r'(https?://[^\s)]+)', text)
    return m.group(1) if m else None

def asks_scatter_dotted_red(text: str) -> bool:
    return bool(re.search(r'dotted\s+red\s+regression\s+line', text, re.I))

def wants_axes_labels(text: str) -> bool:
    return True  # we always label axes to be safe
