from .wiki_highest_grossing import WikiHighestGrossingHandler
from .indian_high_court import IndianHighCourtHandler
from .generic_csv import GenericCSVHandler

def pick_handler(qtext: str):
    ql = qtext.lower()
    if "highest grossing films" in ql and "wikipedia" in ql:
        return WikiHighestGrossingHandler()
    if "indian high court" in ql or "ecourts" in ql or "duckdb" in ql:
        return IndianHighCourtHandler()
    # default: CSV/attachments/generic analysis
    return GenericCSVHandler()
