import io, base64
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def plot_scatter_with_regression_base64(x, y, x_label="X", y_label="Y",
                                        dotted_red=True, max_bytes=100_000,
                                        format="png"):
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)

    # Regression
    slope, intercept = np.polyfit(x, y, 1)
    yhat = slope * x + intercept

    # Plot
    fig = plt.figure()
    ax = plt.gca()
    ax.scatter(x, y)
    ax.plot(x, yhat, linestyle="--" if dotted_red else "-", color="red" if dotted_red else None)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title("Scatter with Regression")

    buf = io.BytesIO()
    fig.savefig(buf, format=format, bbox_inches="tight", dpi=150)
    plt.close(fig)

    data = buf.getvalue()
    # If too big, try webp or lower DPI
    if len(data) > max_bytes and format != "webp":
        return plot_scatter_with_regression_base64(x, y, x_label, y_label, dotted_red, max_bytes, format="webp")
    if len(data) > max_bytes:
        # Last resort: downscale
        fig = plt.figure()
        ax = plt.gca()
        ax.scatter(x, y, s=8)
        ax.plot(x, yhat, linestyle="--" if dotted_red else "-", color="red" if dotted_red else None)
        ax.set_xlabel(x_label); ax.set_ylabel(y_label)
        buf = io.BytesIO()
        fig.savefig(buf, format=format, bbox_inches="tight", dpi=110)
        plt.close(fig)
        data = buf.getvalue()

    uri = "data:image/png;base64," if format=="png" else "data:image/webp;base64,"
    return uri + base64.b64encode(data).decode("ascii"), float(slope)
