import os
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    df = pd.read_csv(path, parse_dates=["week_start"])
    df["week_no"] = range(1, len(df) + 1)
    return df


def time_split(df, test_weeks=16):
    train = df.iloc[:-test_weeks].copy()
    test = df.iloc[-test_weeks:].copy()
    return train, test


def fit_model(train, formula=FORMULA):
    return smf.ols(formula, data=train).fit()


def coef_table(results):
    ci = results.conf_int()
    tbl = pd.DataFrame(
        {
            "coef": results.params.round(3),
            "ci_low": ci[0].round(3),
            "ci_high": ci[1].round(3),
            "p_value": results.pvalues.round(3),
        }
    )
    return tbl


def baseline_forecast(train, test):
    mean_val = float(train["orders"].iloc[-8:].mean())
    return pd.Series(mean_val, index=test.index)


def mae(actual, predicted):
    act = np.asarray(actual, dtype=float)
    pred = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(act - pred))), 1)


def mape(actual, predicted):
    act = np.asarray(actual, dtype=float)
    pred = np.asarray(predicted, dtype=float)
    mask = act != 0
    return round(float(np.mean(np.abs((act[mask] - pred[mask]) / act[mask])) * 100.0), 1)


def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    row = pd.DataFrame(
        {
            "week_no": [week_no],
            "festival": [festival],
            "ad_spend_k": [ad_spend_k],
            "discount_pct": [discount_pct],
        }
    )
    sf = results.get_prediction(row).summary_frame(alpha=0.05)
    return (
        int(round(float(sf["mean"].iloc[0]))),
        int(round(float(sf["obs_ci_lower"].iloc[0]))),
        int(round(float(sf["obs_ci_upper"].iloc[0]))),
    )


def main(argv=None):
    path = argv[0] if argv else (sys.argv[1] if len(sys.argv) > 1 else "data/weekly_orders.csv")
    df = load_weekly(path)
    train, test = time_split(df, test_weeks=16)

    model = fit_model(train, FORMULA)
    no_fest_model = fit_model(train, NO_FESTIVAL)

    test_pred = model.predict(test)
    base_pred = baseline_forecast(train, test)

    print(f"Train weeks: {len(train)}, Test weeks: {len(test)} (first test week: {test['week_start'].iloc[0].strftime('%Y-%m-%d')})")
    print(f"R-squared: {model.rsquared:.3f}")
    print(coef_table(model).to_string())
    print(f"Test MAE - Model: {mae(test['orders'], test_pred)}, Baseline: {mae(test['orders'], base_pred)}")
    print(f"Test MAPE - Model: {mape(test['orders'], test_pred)}%, Baseline: {mape(test['orders'], base_pred)}%")
    print(f"ad_spend_k coef (NO_FESTIVAL): {no_fest_model.params['ad_spend_k']:.3f}")

    full_model = fit_model(df, FORMULA)
    fc, low, high = what_if(full_model, 107, 1, 25, 15)
    print(f"Pongal 2026 forecast (week 107): {fc} (95% PI: {low} to {high})")

    os.makedirs("out", exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df["week_start"], df["orders"], label="Actual Orders", color="#1a202c")
    ax.plot(test["week_start"], test_pred, label="OLS Forecast", color="#2b6cb0", linestyle="--", marker="o", markersize=4)
    ax.plot(test["week_start"], base_pred, label="Baseline (Last 8w Mean)", color="#e53e3e", linestyle=":")
    ax.set_title("Weekly Orders: Actual vs OLS Model & Baseline")
    ax.set_xlabel("Week Start")
    ax.set_ylabel("Orders")
    ax.legend()
    plt.tight_layout()
    fig.savefig("out/forecast.png", dpi=150)
    plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())