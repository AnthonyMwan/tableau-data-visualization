"""Validate production metrics from the team's original Excel workbook.

Run from the repository root:
    python analysis/verify_metrics.py path/to/Outerfields_Chart_Data.xlsx

No task-level data, names, or contact information are exported.
"""
from pathlib import Path
import argparse

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]


def parse_timestamp(series):
    # Examples include ordinal day suffixes and explicit UTC offsets.
    clean = series.str.replace(r"(\d{1,2})(?:st|nd|rd|th)\b", r"\1", regex=True)
    return pd.to_datetime(clean, format="%A, %B %d %Y, %I:%M:%S %p %z",
                          utc=True, errors="raise")


def summarize(source):
    tasks = pd.read_excel(source, sheet_name="Raw Data")
    assert tasks["Task ID"].notna().all() and tasks["Task ID"].is_unique
    assert tasks["Approval Date"].notna().all() and tasks["Due Date"].notna().all()
    assert tasks["Total Production Days"].notna().all()
    actual_on_time = parse_timestamp(tasks["Approval Date"]) <= parse_timestamp(tasks["Due Date"])
    assert tasks["On Time Delivery"].isin(["Y", "N"]).all()
    assert actual_on_time.equals(tasks["On Time Delivery"].eq("Y")), "Check the deadline flags."
    tasks = tasks.assign(on_time=actual_on_time)
    total = tasks["Total Production Days"].mean()
    edit = tasks["Edit Days"].mean()
    summary = pd.DataFrame([{
        "tasks": len(tasks), "clients": tasks["Client Name"].nunique(),
        "editors": tasks["Editor Name"].nunique(), "months": tasks["Month"].nunique(),
        "average_production_days": total, "average_edit_days": edit,
        "edit_share_of_total_production_days": edit / total,
        "on_time_approvals": int(actual_on_time.sum()),
        "on_time_approval_rate": actual_on_time.mean()
    }])
    revision = tasks.groupby("Revision Count")["Total Production Days"].agg(
        tasks="size", mean_days="mean").reset_index().rename(columns={"Revision Count": "revision_rounds"})
    video = tasks.groupby("Video Type")["Total Production Days"].agg(
        tasks="size", mean_days="mean").reset_index().rename(columns={"Video Type": "video_type"})
    quarters = tasks.groupby("Quarter")["on_time"].agg(
        tasks="size", on_time_approvals="sum", on_time_approval_rate="mean").reset_index()
    quarters["period"] = pd.PeriodIndex(
        quarters["Quarter"].str[-4:] + quarters["Quarter"].str[:2], freq="Q"
    )
    quarters = quarters.sort_values("period").drop(columns="period").rename(columns={"Quarter": "quarter"})
    return summary, revision, video, quarters


def make_figure(summary, revision, video, quarters, target):
    ink, muted, navy, teal, amber = "#16354A", "#526B7C", "#245779", "#007F76", "#C16C24"
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.labelcolor": muted,
                         "xtick.color": muted, "ytick.color": muted,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.spines.left": False, "axes.spines.bottom": False})
    fig = plt.figure(figsize=(13.5, 9.3), facecolor="#F4F7F8")
    fig.text(.065, .955, "Outerfields production performance", size=23, color=ink, weight="bold")
    fig.text(.065, .916, "Verified analysis of the simulated course-project dataset  |  May 2024 – April 2026",
             size=11, color=muted)
    s = summary.iloc[0]
    for x, value, label in [(0.065, f"{int(s.tasks)}", "video tasks"),
                            (.35, f"{s.average_production_days:.2f}", "mean production days"),
                            (.66, f"{s.on_time_approval_rate:.1%}", "approved by due date")]:
        fig.text(x, .841, value, fontsize=28, weight="bold", color=navy)
        fig.text(x, .808, label, fontsize=11, color=muted)
    ax1 = fig.add_axes([.075, .485, .40, .230])
    ax2 = fig.add_axes([.575, .485, .365, .230])
    ax3 = fig.add_axes([.075, .105, .865, .235])
    for ax in [ax1, ax2, ax3]:
        ax.set_facecolor("white")
        ax.tick_params(length=0, pad=7, labelsize=10)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DEE7EB", linewidth=.8)
    def heading(ax, title, detail):
        ax.text(0, 1.19, title, transform=ax.transAxes, fontsize=15, weight="bold", color=ink)
        ax.text(0, 1.09, detail, transform=ax.transAxes, fontsize=10, color=muted)
    heading(ax1, "More revisions, longer timelines", "Mean production days per video")
    bars = ax1.bar(revision.revision_rounds, revision.mean_days, color=[navy, "#6199A9", amber], width=.60)
    ax1.set_ylim(0, 20)
    ax1.set_yticks([0, 5, 10, 15, 20])
    ax1.set_xticks(revision.revision_rounds, [f"{r} round{'s' if r != 1 else ''}\nn={n}" for r, n in zip(revision.revision_rounds, revision.tasks)])
    ax1.bar_label(bars, fmt="%.2f", padding=4, color=ink, fontsize=11, weight="bold")
    heading(ax2, "Production time by video type", "Mean production days per video")
    video = video.sort_values("mean_days")
    bars = ax2.barh(video.video_type, video.mean_days, color=[teal, "#6199A9", "#7290B0", amber], height=.5)
    ax2.invert_yaxis()
    ax2.grid(False)
    ax2.grid(axis="x", color="#DEE7EB", linewidth=.8)
    ax2.set_xlim(0, 13.3)
    ax2.set_xticks([0, 3, 6, 9, 12])
    ax2.bar_label(bars, fmt="%.1f", padding=3, color=ink, fontsize=10, weight="bold")
    heading(ax3, "Approval reliability over time", "Actual approval timestamp compared with due date")
    x = range(len(quarters))
    ax3.plot(x, quarters.on_time_approval_rate, color=teal, marker="o", linewidth=2.7, markersize=6)
    ax3.axhline(s.on_time_approval_rate, color="#A2B0BA", linestyle="--", linewidth=1.2)
    ax3.text(0, s.on_time_approval_rate+.023, f"Overall {s.on_time_approval_rate:.1%}", color=muted, fontsize=9, va="bottom")
    ax3.set_ylim(.4, 1.09)
    ax3.set_yticks([.4, .6, .8, 1])
    ax3.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax3.set_xticks(x, [f"{q}\nn={n}" for q,n in zip(quarters.quarter, quarters.tasks)])
    for i, y in enumerate(quarters.on_time_approval_rate):
        ax3.annotate(f"{y:.0%}", (i,y), xytext=(0,9), textcoords="offset points",
                     ha="center", color=ink, fontsize=10, weight="bold")
    fig.text(.065, .024, "Source: team workbook, Raw Data sheet. First and last quarters are partial. All figures are descriptive.",
             color=muted, size=10)
    fig.savefig(target, dpi=155, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    summary, rev, video, quarter = summarize(args.workbook)
    for name, table in [("summary", summary), ("revision_rounds", rev),
                        ("video_types", video), ("quarterly_approvals", quarter)]:
        table.to_csv(ROOT / "analysis" / f"{name}.csv", index=False, float_format="%.8f")
        print(table.to_string(index=False))
    make_figure(summary, rev, video, quarter, ROOT / "assets" / "verified-production-metrics.png")
