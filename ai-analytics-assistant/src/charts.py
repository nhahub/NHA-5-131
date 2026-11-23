import pandas as pd
import plotly.express as px

PALETTE = ["#C74634", "#312D2A", "#9B9187"]

TIME_NAMES = {"yr", "year", "month", "day", "date", "order_month", "order_year"}

def _numeric(s):
    return pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)

def _is_time_col(s):
    if pd.api.types.is_datetime64_any_dtype(s):
        return True
    if _numeric(s):
        return False
    sample = s.dropna().astype(str).head(20)
    return len(sample) > 0 and bool(sample.str.match(r"^\d{4}-\d{2}(-\d{2})?$").all())

def _fmt(v):
    try:
        if pd.isna(v):
            return "no value"
    except (TypeError, ValueError):
        pass
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, (int, float)) or hasattr(v, "dtype"):
        f = float(v)
        return f"{f:,.0f}" if f == int(f) else f"{f:,.2f}"
    return str(v)

def choose_chart(df):
    """Return one of: empty, metric, line, bar, table (decided from the result's shape)."""
    if df is None or df.empty:
        return "empty"
    n_rows, n_cols = df.shape
    first = df.columns[0]
    if n_rows == 1 and n_cols == 1 and _numeric(df[first]):
        return "metric"
    others = [c for c in df.columns[1:] if _numeric(df[c])]
    if n_cols < 2 or not others or len(others) > 3:
        return "table"
    if _is_time_col(df[first]) or str(first).lower() in TIME_NAMES:
        return "line" if n_rows >= 2 else "table"
    if not _numeric(df[first]) and 2 <= n_rows <= 40:
        return "bar"
    if _numeric(df[first]) and 2 <= n_rows <= 12 and len(others) == 1:
        return "bar"                      # e.g. review score 1 to 5 against a count
    return "table"


def build_figure(df, kind):
    x = df.columns[0]
    ys = [c for c in df.columns[1:] if _numeric(df[c])][:3]
    d = df.copy()
    d[x] = d[x].astype(str)
    if kind == "line":
        d = d.sort_values(x)
        fig = px.line(d, x=x, y=ys, markers=True, color_discrete_sequence=PALETTE)
    else:
        fig = px.bar(d, x=x, y=ys, barmode="group", color_discrete_sequence=PALETTE)
    fig.update_layout(template="simple_white", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=20, b=10),
                      legend_title_text="", height=360, font=dict(color="#312D2A"))
    fig.update_yaxes(showgrid=True, gridcolor="#E8E5E1")
    return fig



def summarize(df, kind):
    """A plain-English sentence built only from the real numbers in the result."""
    if kind == "empty":
        return "The query ran, but it returned no rows."
    n = len(df)
    if kind == "metric":
        return f"The answer is {_fmt(df.iloc[0, 0])}."
    text = f"The result has {n} row{'s' if n != 1 else ''}."
    if kind in ("bar", "line") and n >= 2:
        x = df.columns[0]
        y = next(c for c in df.columns[1:] if _numeric(df[c]))
        hi, lo = df.loc[df[y].idxmax()], df.loc[df[y].idxmin()]
        text += (f" The highest {y} is {_fmt(hi[y])} ({hi[x]}) "
                 f"and the lowest is {_fmt(lo[y])} ({lo[x]}).")
    return text