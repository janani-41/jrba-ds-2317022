import math
from statistics import NormalDist
import sys
import pandas as pd
from scipy import stats


def load_experiment(path="data/experiment.csv"):
    return pd.read_csv(path)


def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    p1 = p_base
    p2 = p_base + mde
    p_bar = (p1 + p2) / 2.0
    z_a = NormalDist().inv_cdf(1.0 - alpha / 2.0)
    z_b = NormalDist().inv_cdf(power)
    num = z_a * math.sqrt(2.0 * p_bar * (1.0 - p_bar)) + z_b * math.sqrt(
        p1 * (1.0 - p1) + p2 * (1.0 - p2)
    )
    return math.ceil((num / mde) ** 2)


def srm_check(n_a, n_b):
    _, p_val = stats.chisquare([n_a, n_b])
    return round(float(p_val), 4)


def proportion_test(conv_a, n_a, conv_b, n_b):
    rate_a = conv_a / n_a
    rate_b = conv_b / n_b
    diff = rate_b - rate_a
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_a + 1.0 / n_b))
    z = diff / se_pool
    p_val = 2.0 * (1.0 - NormalDist().cdf(abs(z)))

    se_unpooled = math.sqrt(
        rate_a * (1.0 - rate_a) / n_a + rate_b * (1.0 - rate_b) / n_b
    )
    ci_low = diff - 1.96 * se_unpooled
    ci_high = diff + 1.96 * se_unpooled

    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "diff": round(diff, 4),
        "z": round(z, 3),
        "p_value": round(p_val, 4),
        "ci_low": round(ci_low, 4),
        "ci_high": round(ci_high, 4),
    }


def test_groups(df):
    a = df[df["group"] == "A"]
    b = df[df["group"] == "B"]
    return proportion_test(int(a["converted"].sum()), len(a), int(b["converted"].sum()), len(b))


def revenue_test(df):
    a_rev = df[df["group"] == "A"]["revenue"]
    b_rev = df[df["group"] == "B"]["revenue"]
    t_stat, p_val = stats.ttest_ind(b_rev, a_rev, equal_var=False)
    return {
        "mean_a": round(float(a_rev.mean()), 2),
        "mean_b": round(float(b_rev.mean()), 2),
        "t": round(float(t_stat), 3),
        "p_value": round(float(p_val), 4),
    }


def segment_report(df, by="device"):
    segments = sorted(df[by].unique())
    k = len(segments)
    rows = []
    for seg in segments:
        sub = df[df[by] == seg]
        a = sub[sub["group"] == "A"]
        b = sub[sub["group"] == "B"]
        res = proportion_test(int(a["converted"].sum()), len(a), int(b["converted"].sum()), len(b))
        p_bonf = min(1.0, res["p_value"] * k)
        rows.append(
            {
                by: seg,
                "users_a": len(a),
                "users_b": len(b),
                "rate_a_pct": round((a["converted"].mean()) * 100.0, 2),
                "rate_b_pct": round((b["converted"].mean()) * 100.0, 2),
                "diff_pts": round(((b["converted"].mean()) - (a["converted"].mean())) * 100.0, 2),
                "p_value": res["p_value"],
                "p_bonferroni": round(p_bonf, 4),
            }
        )
    return pd.DataFrame(rows).set_index(by)


def main(argv=None):
    path = argv[0] if argv else (sys.argv[1] if len(sys.argv) > 1 else "data/experiment.csv")
    df = load_experiment(path)
    n_a = int((df["group"] == "A").sum())
    n_b = int((df["group"] == "B").sum())
    srm_p = srm_check(n_a, n_b)
    needed = sample_size_per_group(0.04, 0.008)
    prop = test_groups(df)
    rev = revenue_test(df)
    seg = segment_report(df, by="device")

    print(f"Users: A {n_a}, B {n_b} (SRM p-value {srm_p:.4f})")
    print(f"Needed per group for a 0.8-point lift from 4%: {needed}")
    print(
        f"Conversion: A {prop['rate_a']*100:.2f}%, B {prop['rate_b']*100:.2f}%, "
        f"lift {prop['diff']*100:+.2f} points (95% CI {prop['ci_low']*100:+.2f} to {prop['ci_high']*100:+.2f})"
    )
    print(f"z = {prop['z']:.3f}, p-value = {prop['p_value']:.4f}")
    print(
        f"Revenue per user: A Rs {rev['mean_a']:.2f}, B Rs {rev['mean_b']:.2f} "
        f"(Welch p-value {rev['p_value']:.4f})"
    )
    print(seg.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())