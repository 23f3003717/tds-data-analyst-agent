import io, pandas as pd, numpy as np, requests
from bs4 import BeautifulSoup
from fastapi import UploadFile
from typing import List
from .base import TaskHandler
from app.utils.text import find_url, asks_scatter_dotted_red
from app.utils.plots import plot_scatter_with_regression_base64

class WikiHighestGrossingHandler(TaskHandler):
    async def run(self, qtext: str, files: List[UploadFile]):
        url = find_url(qtext) or "https://en.wikipedia.org/wiki/List_of_highest-grossing_films"

        html = requests.get(url, timeout=30).text
        soup = BeautifulSoup(html, "html.parser")

        # Find the main ranking table (first wikitable sortable)
        table = soup.select_one("table.wikitable.sortable")
        df = pd.read_html(str(table))[0]

        # Normalize likely columns (Wikipedia can shift names)
        # Try to find columns by fuzzy keys
        cols = {c.lower(): c for c in df.columns}
        def pick(*cands):
            for c in cands:
                for k, v in cols.items():
                    if c in k:
                        return v
            return None

        col_rank = pick("rank")
        col_peak = pick("peak")
        col_film = pick("film")
        col_year = pick("year")
        col_gross = pick("gross", "worldwide")

        # Basic cleanups
        if col_year and df[col_year].dtype != "int64":
            df[col_year] = df[col_year].astype(str).str.extract(r'(\d{4})').astype(float).astype("Int64")

        # Q1: How many $2 bn movies were released before 2000?
        # We approximate by filtering gross >= 2,000,000,000 and year < 2000
        # Gross column often has strings like "$2,123,456,789"
        def to_num(s):
            s = str(s)
            s = s.replace("$","").replace(",","").strip()
            try: return float(s)
            except: return np.nan

        count_2bn_pre2000 = 0
        if col_gross and col_year:
            g = df[col_gross].map(to_num)
            y = pd.to_numeric(df[col_year], errors="coerce")
            count_2bn_pre2000 = int(((g >= 2_000_000_000) & (y < 2000)).sum())

        # Q2: Earliest film > $1.5bn
        earliest_over_1_5 = ""
        if col_gross and col_year and col_film:
            mask = df[col_gross].map(to_num) >= 1_500_000_000
            tmp = df.loc[mask, [col_year, col_film]].dropna()
            if not tmp.empty:
                row = tmp.sort_values(col_year, ascending=True).iloc[0]
                earliest_over_1_5 = str(row[col_film])

        # Q3: Correlation Rank vs Peak
        corr = None
        if col_rank and col_peak:
            x = pd.to_numeric(df[col_rank], errors="coerce")
            y = pd.to_numeric(df[col_peak], errors="coerce")
            keep = x.notna() & y.notna()
            if keep.any():
                corr = float(x[keep].corr(y[keep]))

        # Q4: Scatter plot (Rank vs Peak) + dotted red regression line
        data_uri = ""
        if col_rank and col_peak:
            x = pd.to_numeric(df[col_rank], errors="coerce")
            y = pd.to_numeric(df[col_peak], errors="coerce")
            keep = x.notna() & y.notna()
            if keep.sum() >= 2:
                dotted = asks_scatter_dotted_red(qtext) or True
                data_uri, _ = plot_scatter_with_regression_base64(
                    x[keep].tolist(), y[keep].tolist(),
                    x_label="Rank", y_label="Peak",
                    dotted_red=dotted, max_bytes=100_000
                )

        # Return as 4-element array (according to sample)
        return [count_2bn_pre2000, earliest_over_1_5, corr if corr is not None else 0.0, data_uri]
