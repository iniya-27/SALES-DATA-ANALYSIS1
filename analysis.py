"""Sales data analysis: load -> clean -> analyze -> visualize."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW, PROCESSED, IMAGES = ROOT / "data/raw", ROOT / "data/processed", ROOT / "images"
MONTHS = ["January","February","March","April","May","June","July",
          "August","September","October","November","December"]
plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})
COLOR = "#2f6fed"


def load_data(folder=RAW) -> pd.DataFrame:
    files = sorted(Path(folder).glob("*.csv"))
    print(f"Combining {len(files)} CSV files...")
    return pd.concat((pd.read_csv(f) for f in files), ignore_index=True)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    n0 = len(df)
    df = df.dropna(how="all")                                  # empty rows
    df = df[df["Order Date"] != "Order Date"]                  # repeated headers
    df = df.drop_duplicates()                                  # exact duplicates
    df = df.copy()
    df["Order ID"] = df["Order ID"].astype(int)
    df["Quantity Ordered"] = df["Quantity Ordered"].astype(int)
    df["Price Each"] = df["Price Each"].astype(float)
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%y %H:%M")
    # feature engineering
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.month_name()
    df["Hour"] = df["Order Date"].dt.hour
    df["City"] = df["Purchase Address"].str.split(",").str[1].str.strip()
    df["Sales"] = df["Quantity Ordered"] * df["Price Each"]
    print(f"Cleaning: {n0:,} rows -> {len(df):,} rows ({n0 - len(df)} removed)")
    return df.reset_index(drop=True)


def monthly_sales(df):
    return df.groupby("Month")["Sales"].sum().reindex(range(1, 13))

def product_performance(df):
    return df.groupby("Product").agg(Units=("Quantity Ordered", "sum"),
                                     Revenue=("Sales", "sum"),
                                     AvgPrice=("Price Each", "mean"))

def city_sales(df):
    return df.groupby("City")["Sales"].sum().sort_values(ascending=False)

def hourly_orders(df):
    return df.groupby("Hour")["Order ID"].count()


def _save(fig, name):
    IMAGES.mkdir(exist_ok=True)
    fig.tight_layout(); fig.savefig(IMAGES / name); plt.close(fig)


def plot_monthly(df):
    s = monthly_sales(df) / 1e6
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([m[:3] for m in MONTHS], s.values, color=COLOR)
    ax.set(title="Monthly Sales Revenue (2024)", ylabel="Revenue (₹ millions)")
    ax.bar_label(ax.containers[0], fmt="%.1f", fontsize=8, padding=2)
    _save(fig, "01_monthly_sales.png")

def plot_top_products(df):
    p = product_performance(df).sort_values("Units")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(p.index, p["Units"], color=COLOR)
    ax.set(title="Top-Selling Products (Units Sold)", xlabel="Units sold")
    _save(fig, "02_top_products_units.png")

def plot_product_revenue(df):
    p = product_performance(df).sort_values("Revenue")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(p.index, p["Revenue"] / 1e6, color="#16a085")
    ax.set(title="Revenue by Product", xlabel="Revenue (₹ millions)")
    _save(fig, "03_product_revenue.png")

def plot_city(df):
    s = city_sales(df) / 1e6
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(s.index, s.values, color="#e67e22")
    ax.set(title="Sales by City", ylabel="Revenue (₹ millions)")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    _save(fig, "04_sales_by_city.png")

def plot_hourly(df):
    h = hourly_orders(df)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(h.index, h.values, marker="o", color="#c0392b")
    ax.set(title="Orders by Hour of Day", xlabel="Hour (24h)", ylabel="Orders", xticks=range(0, 24, 2))
    ax.grid(alpha=.3)
    _save(fig, "05_orders_by_hour.png")


def print_insights(df):
    m, c, p = monthly_sales(df), city_sales(df), product_performance(df)
    peak = hourly_orders(df).sort_values(ascending=False).head(3).index.tolist()
    print("\n=== KEY INSIGHTS ===")
    print(f"Total revenue        : ₹{df['Sales'].sum():,.0f}")
    print(f"Total orders         : {df['Order ID'].nunique():,}")
    print(f"Best month           : {MONTHS[int(m.idxmax())-1]} (₹{m.max():,.0f})")
    print(f"Weakest month        : {MONTHS[int(m.idxmin())-1]} (₹{m.min():,.0f})")
    print(f"Top city by revenue  : {c.index[0]} (₹{c.iloc[0]:,.0f})")
    print(f"Most units sold      : {p['Units'].idxmax()} ({p['Units'].max():,} units)")
    print(f"Highest revenue item : {p['Revenue'].idxmax()} (₹{p['Revenue'].max():,.0f})")
    print(f"Peak order hours     : {sorted(peak)}")
    q4 = m.loc[10:12].sum() / m.sum() * 100
    print(f"Q4 share of revenue  : {q4:.1f}%")


def main():
    df = clean_data(load_data())
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "sales_2024_clean.csv", index=False)
    for f in (plot_monthly, plot_top_products, plot_product_revenue, plot_city, plot_hourly):
        f(df)
    print_insights(df)

if __name__ == "__main__":
    main()
