"""
analyze_impact.py

Loads the scored PA requests dataset (from triage_model.py) and
quantifies the product impact: turnaround time (TAT) improvement for
fast-tracked requests, and queue volume shift.

Run: python3 analyze_impact.py
"""

import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "../data/pa_requests_scored.csv"
OUT_DIR = "../data"


def main():
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])

    fast = df[df["predicted_fast_track"] == 1]
    standard = df[df["predicted_fast_track"] == 0]

    fast_avg_tat = fast["turnaround_hours"].mean()
    standard_avg_tat = standard["turnaround_hours"].mean()
    overall_avg_tat = df["turnaround_hours"].mean()

    tat_improvement_pct = (standard_avg_tat - fast_avg_tat) / standard_avg_tat * 100

    print("Prior Authorization Triage — Impact Summary")
    print("=" * 50)
    print(f"Total requests analyzed:            {len(df):,}")
    print(f"Predicted fast-track share:          {len(fast) / len(df):.1%}")
    print(f"Avg TAT — fast-track queue:           {fast_avg_tat:.1f} hrs")
    print(f"Avg TAT — standard review queue:      {standard_avg_tat:.1f} hrs")
    print(f"Avg TAT — overall (no triage):         {overall_avg_tat:.1f} hrs")
    print(f"TAT reduction for fast-tracked cases:  {tat_improvement_pct:.0f}%  (target: >= 40%)")

    # Chart 1: TAT comparison
    fig, ax = plt.subplots(figsize=(7, 4.5))
    categories = ["No Triage\n(current state)", "Standard Review\n(post-triage)", "Fast-Track\n(post-triage)"]
    values = [overall_avg_tat, standard_avg_tat, fast_avg_tat]
    colors = ["#a0aec0", "#3182ce", "#2f855a"]
    ax.bar(categories, values, color=colors)
    ax.set_ylabel("Average turnaround time (hours)")
    ax.set_title("PA Request Turnaround Time: Current State vs. AI-Assisted Triage")
    for i, v in enumerate(values):
        ax.text(i, v + 1, f"{v:.0f}h", ha="center", fontsize=10)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_tat_comparison.png", dpi=150)
    plt.close()

    # Chart 2: queue volume split by request type
    volume_by_type = df.groupby(["request_type", "predicted_fast_track"]).size().unstack(fill_value=0)
    volume_by_type.columns = ["Standard Review", "Fast-Track"]
    volume_by_type = volume_by_type.sort_values("Fast-Track")

    fig, ax = plt.subplots(figsize=(9, 5))
    volume_by_type.plot(kind="barh", stacked=True, ax=ax, color=["#3182ce", "#2f855a"])
    ax.set_xlabel("Number of requests")
    ax.set_title("Triage Queue Split by Request Type")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_queue_split.png", dpi=150)
    plt.close()

    print(f"\nCharts saved to {OUT_DIR}/chart_tat_comparison.png and {OUT_DIR}/chart_queue_split.png")


if __name__ == "__main__":
    main()
