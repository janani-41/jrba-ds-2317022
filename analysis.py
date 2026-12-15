import os
import sqlite3
import sys
import matplotlib.pyplot as plt
import pandas as pd


def load_raw(path="data/orders.csv"):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def clean_orders(raw):
    df = raw.copy()
    orig_cols = list(df.columns)

    # R1: Strip leading/trailing spaces from every cell
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2: Title case category, UPPER case payment
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3: Clean unit_price to int
    df["unit_price"] = (
        df["unit_price"]
        .str.replace("Rs", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(int)
    )

    # R4: Parse mixed YYYY-MM-DD and DD-MM-YYYY dates
    d_iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    d_dmy = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")
    df["order_date"] = d_iso.fillna(d_dmy)

    # R5: Convert delivered_late and returned to 1/0
    df["delivered_late"] = (df["delivered_late"].str.lower() == "yes").astype(int)
    df["returned"] = (df["returned"].str.lower() == "yes").astype(int)

    # R6: Drop duplicate order_id keeping first
    df = df.drop_duplicates(subset=["order_id"], keep="first")

    # R7: Keep quantity >= 1 as int
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    df = df[qty.notna() & (qty >= 1)].copy()
    df["quantity"] = df["quantity"].astype(int)

    # R8: Add revenue and preserve column order + reset index
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype(int)
    return df[orig_cols + ["revenue"]].reset_index(drop=True)


def kpis(df):
    orders_count = int(len(df))
    customers_count = int(df["customer_id"].nunique())
    total_rev = int(df["revenue"].sum())
    aov = round(total_rev / orders_count, 2)
    order_counts = df.groupby("customer_id").size()
    repeat_pct = round((order_counts >= 2).sum() * 100.0 / customers_count, 1)
    late_pct = round(df["delivered_late"].mean() * 100.0, 1)
    return_pct = round(df["returned"].mean() * 100.0, 1)
    return {
        "orders": orders_count,
        "customers": customers_count,
        "revenue": total_rev,
        "aov": aov,
        "repeat_customer_pct": repeat_pct,
        "late_pct": late_pct,
        "return_pct": return_pct,
    }


def late_rate_table(df):
    zones = ["Tamil Nadu", "Other South", "Rest of India"]
    piv = (
        df.pivot_table(
            index="courier",
            columns="zone",
            values="delivered_late",
            aggfunc=lambda s: round(s.mean() * 100.0, 1),
        )
        .reindex(columns=zones)
        .sort_index()
    )
    overall = df.groupby("courier")["delivered_late"].apply(
        lambda s: round(s.mean() * 100.0, 1)
    )
    piv["All"] = overall
    return piv


def run_queries(df, sql_path="queries.sql"):
    """Load df into an in-memory SQLite table called orders and run every -- name: query in sql_path."""
    con = sqlite3.connect(":memory:")
    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)
    results, name, lines = {}, None, []
    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)
    con.close()
    return results


def main(argv=None):
    path = argv[0] if argv else (sys.argv[1] if len(sys.argv) > 1 else "data/orders.csv")
    raw = load_raw(path)
    clean = clean_orders(raw)
    metrics = kpis(clean)
    late_tbl = late_rate_table(clean)
    sql_res = run_queries(clean)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {metrics['orders']}")
    print(f"Revenue: Rs {metrics['revenue']}")
    print(f"Average order value: Rs {metrics['aov']:.2f}")
    print(f"Repeat customers: {metrics['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {metrics['late_pct']:.1f}%")

    os.makedirs("out", exist_ok=True)
    clean_out = clean.copy()
    clean_out["order_date"] = clean_out["order_date"].dt.strftime("%Y-%m-%d")
    clean_out.to_csv("out/orders_clean.csv", index=False)

    # Chart 1: Monthly Revenue
    ms = sql_res["monthly_summary"]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(ms["month"], ms["revenue"], color="#2b6cb0")
    ax.set_title("Monthly Revenue (2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig("out/monthly_revenue.png", dpi=150)
    plt.close(fig)

    # Chart 2: Late % by Zone and Courier (including All)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    late_tbl.T.plot(kind="bar", ax=ax)
    ax.set_title("Late Delivery % by Zone and Courier (Simpson's Paradox)")
    ax.set_ylabel("Late Deliveries (%)")
    ax.set_xlabel("Zone")
    plt.xticks(rotation=0)
    plt.tight_layout()
    fig.savefig("out/late_by_courier.png", dpi=150)
    plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())