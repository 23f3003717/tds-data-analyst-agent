import pandas as pd, numpy as np, io
import pandas as pd
import numpy as np
import io
from typing import List
from fastapi import UploadFile
from .base import TaskHandler
from app.utils.plots import plot_scatter_with_regression_base64

class GenericCSVHandler(TaskHandler):
    async def run(self, qtext: str, files: List[UploadFile]):
        """
        Simple fallback: if a CSV is attached, load it into pandas and
        try some common tasks: correlation, scatter/regression between two named columns.
        """
        csv_files = [f for f in files if f.filename.lower().endswith(".csv")]
        if not csv_files:
            return {"note": "No CSV files attached; nothing to analyze."}

        # Load first CSV
        b = await csv_files[0].read()
        df = pd.read_csv(io.BytesIO(b))

        # Example: if the prompt mentions 'correlation of A and B'
        # or 'scatterplot of A vs B'
        # Try to autodetect 2 numeric columns
        nums = [c for c in df.columns if np.issubdtype(df[c].dtype, np.number)]
        if len(nums) >= 2:
            x, y = nums[0], nums[1]
            corr = float(df[x].corr(df[y]))
            plot_uri, slope = plot_scatter_with_regression_base64(df[x], df[y], x_label=x, y_label=y, dotted_red=True)
            return {
                "columns_used": [x, y],
                "correlation": corr,
                "slope": slope,
                "plot": plot_uri
            }
        return {"note": "No numeric columns found."}
