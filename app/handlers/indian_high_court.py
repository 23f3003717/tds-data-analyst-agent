import duckdb, pandas as pd, numpy as np
from fastapi import UploadFile
from typing import List
from .base import TaskHandler
from app.utils.plots import plot_scatter_with_regression_base64

DUCKDB_BOOTSTRAP = """
INSTALL httpfs; LOAD httpfs;
INSTALL parquet; LOAD parquet;
"""

class IndianHighCourtHandler(TaskHandler):
    async def run(self, qtext: str, files: List[UploadFile]):
        con = duckdb.connect()
        con.execute(DUCKDB_BOOTSTRAP)

        # 1) Which high court disposed the most cases 2019-2022?
        q1 = """
        SELECT court, COUNT(*) AS n
        FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region=ap-south-1')
        WHERE year BETWEEN 2019 AND 2022
        GROUP BY 1 ORDER BY 2 DESC
        LIMIT 1
        """
        top_court = con.execute(q1).fetchdf()
        top_court_name = top_court.iloc[0]["court"] if len(top_court) else ""

        # 2) Regression slope of date_of_registration -> decision_date by year in court=33_10
        # Compute delay days = decision_date - date_of_registration
        q2 = """
        WITH data AS (
          SELECT year, date_of_registration, decision_date
          FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region=ap-south-1')
          WHERE court = '33_10' AND decision_date IS NOT NULL
        ),
        cleaned AS (
          SELECT
            year,
            TRY_STRPTIME(date_of_registration, '%d-%m-%Y') AS reg_date,
            decision_date
          FROM data
        ),
        intervals AS (
          SELECT
            year,
            DATE_DIFF('day', reg_date, decision_date) AS delay_days
          FROM cleaned
          WHERE reg_date IS NOT NULL
        )
        SELECT year, AVG(delay_days) AS avg_delay
        FROM intervals
        GROUP BY 1
        ORDER BY 1;
        """
        delay = con.execute(q2).fetchdf()

        # slope vs year using simple linear regression with numpy
        slope = 0.0
        plot_uri = ""
        if not delay.empty:
            x = delay["year"].to_numpy(dtype=float)
            y = delay["avg_delay"].to_numpy(dtype=float)
            plot_uri, slope = plot_scatter_with_regression_base64(
                x, y, x_label="Year", y_label="Avg Delay (days)", dotted_red=True, max_bytes=100_000
            )

        return {
            "Which high court disposed the most cases from 2019 - 2022?": str(top_court_name),
            "What's the regression slope of the date_of_registration - decision_date by year in the court=33_10?": slope,
            "Plot the year and # of days of delay from the above question as a scatterplot with a regression line. Encode as a base64 data URI under 100,000 characters": plot_uri
        }
