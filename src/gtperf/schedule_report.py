"""Report and figure: how often planned gas turbines start on the first planned date.

python -m gtperf.schedule_report writes reports/planned_projects.md and one figure.
Every number in the text is computed here from the saved tables.
"""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from gtperf.config import FIRST_MONTH, LAST_MONTH, MOVED_GENERATORS, REPORTS_DIR
from gtperf.planned import KEY, load_outcomes, load_planned
from gtperf.plots import BLUE, ORANGE, new_figure, save_figure
from gtperf.schedule import (
    HORIZON,
    TURBINES,
    date_moves,
    due_turbines,
    likely_range,
    load_turbines,
    share_started,
    to_number,
    turbine_rows,
)

BUILDING = ("(U)", "(V)", "(TS)")  # EIA stages from the start of construction on
SHOWN = [0, 3, 6, 12]


def split_by_stage(due: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """All due turbines, and the two groups by stage at the first listing."""
    building = due["first_stage"].str.startswith(BUILDING)
    return {
        "All": due,
        "Under construction when first listed": due[building],
        "Construction not started": due[~building],
    }


def never_listed(turbines: pd.DataFrame, outcomes: pd.DataFrame) -> tuple[int, int]:
    """Turbines that started after the first list, and how many were never on a list."""
    built = outcomes[outcomes["sheet"].isin(["Operating", "Retired"])]
    after = (built["start"] > to_number(pd.Series([FIRST_MONTH]))[0]).fillna(False)
    built = built[built["prime_mover"].isin(TURBINES) & after]
    listed = pd.MultiIndex.from_frame(turbines[KEY])
    moved = pd.MultiIndex.from_tuples(MOVED_GENERATORS.values())
    known = built.set_index(KEY).index.isin(listed.append(moved))
    return len(built), int((~known).sum())


def backlog(planned: pd.DataFrame) -> pd.DataFrame:
    """Planned turbines, plants and capacity in the list of each November."""
    rows = turbine_rows(planned)
    rows = rows[rows["month"].str.endswith(LAST_MONTH[-3:])]
    table = rows.groupby("month").agg(
        turbines=("listed", "size"),
        plants=("plant_id", "nunique"),
        gw=("capacity_mw", lambda mw: mw.sum() / 1000),
    )
    return table.reset_index()


def start_counts(due: pd.DataFrame) -> dict[str, int]:
    """Turbines that started on time, up to a year late, or were not running by then."""
    late = due["started"] - due["first_plan"]
    on_time, in_a_year = int((late <= 0).sum()), int((late <= HORIZON).sum())
    return {
        "On time": on_time,
        "Up to 1 year late": in_a_year - on_time,
        "Not running after 1 year": len(due) - in_a_year,
    }


def draw_starts(groups: dict[str, pd.DataFrame]) -> Figure:
    """Cumulative starts at four reported milestones, by initial construction stage."""
    rows = {
        "Construction started or completed": groups[
            "Under construction when first listed"
        ],
        "Construction not started": groups["Construction not started"],
    }
    total = sum(len(due) for due in rows.values())
    fig, ax = new_figure(
        "Few turbines start on time—even after construction begins",
        f"Share running by each milestone | {total} planned U.S. gas turbines",
        size=(9, 5.2),
    )
    fig.set_layout_engine(None)
    ax.set_position([0.10, 0.17, 0.87, 0.54])
    fig.text(
        0.02,
        0.82,
        "Construction stage at first EIA listing:",
        color="#666666",
        fontsize=10,
    )
    for (name, due), color, marker in zip(
        rows.items(), (BLUE, ORANGE), ("o", "s"), strict=True
    ):
        share, size = share_started(due) * 100, len(due)
        on_time, later, _ = start_counts(due).values()
        ax.plot(
            SHOWN,
            share[SHOWN],
            color=color,
            marker=marker,
            markersize=7,
            linewidth=2.8,
            label=f"{name} (n={size})",
        )
        for k in SHOWN:
            count = on_time if k == 0 else on_time + later
            label = f"{share[k]:.0f}%"
            if k == 0:
                label += f" ({count}/{size})"
            elif k == HORIZON:
                label += f" running\n{count} of {size} turbines"
            above = marker == "o"
            offset, ha = (0, 8 if above else -8), "center"
            va = "bottom" if above else "top"
            if k == 0:
                offset, ha, va = (-9, 0), "right", "center"
            elif k == HORIZON:  # right of the line end, clear of line and grid labels
                offset, ha, va = (11, 0), "left", "center"
            ax.annotate(
                label,
                (k, share[k]),
                offset,
                textcoords="offset points",
                ha=ha,
                va=va,
                color="#191919",
                fontsize=11 if k in (0, HORIZON) else 10,
                fontweight="bold" if k in (0, HORIZON) else "normal",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1},
            )
    fig.legend(
        loc="upper left",
        bbox_to_anchor=(0.02, 0.795),
        ncols=2,
        frameon=False,
        fontsize=10,
        handlelength=2.5,
        columnspacing=1.8,
        borderaxespad=0,
    )
    ax.set(
        ylabel="Turbines running (%)",
        xlim=(-3.0, HORIZON + 3.45),
        ylim=(0, 105),
        yticks=(0, 25, 50, 75, 100),
    )
    ax.set_xticks(
        [0, 3, 6, HORIZON],
        ["First planned date", "3 months later", "6 months later", "1 year later"],
    )
    ax.grid(visible=False, axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    months = pd.period_range(FIRST_MONTH, LAST_MONTH, freq="M")
    fig.text(
        0.02,
        0.075,
        f"Source: EIA-860M | {months[0].strftime('%b %Y')}–{months[-1].strftime('%b %Y')} | {len(months)} monthly files",
        fontsize=9,
        color="#666666",
    )
    fig.text(
        0.02,
        0.035,
        "At least 12 months of follow-up; canceled or postponed units count as not running.",
        fontsize=9,
        color="#666666",
    )
    return fig


def share_table(groups: dict[str, pd.DataFrame]) -> list[str]:
    """Markdown rows: share running after 0, 3, 6 and 12 months."""
    lines = [
        (
            "| Turbines | Number | Plants | On the first date | 3 months later "
            "| 6 months later | 12 months later |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    for name, due in groups.items():
        share = share_started(due)
        cells = " | ".join(f"{share[k]:.0%}" for k in SHOWN)
        lines.append(f"| {name} | {len(due)} | {due['plant_id'].nunique()} | {cells} |")
    return lines


def what_happened(due: pd.DataFrame) -> dict[str, int]:
    """Number of turbines by outcome. Each turbine is counted once."""
    late = due["started"] - due["first_plan"]
    ended = due["outcome"].value_counts()
    return {
        "Running within a year of the planned date": int((late <= HORIZON).sum()),
        "Running, but more than a year late": int((late > HORIZON).sum()),
        "Canceled or postponed": int(ended.get("canceled or postponed", 0)),
        "Still planned": int(ended.get("still planned", 0)),
        "Left the list, outcome unknown": int(ended.get("outcome unknown", 0)),
    }


def outcome_table(waiting: pd.DataFrame, building: pd.DataFrame) -> list[str]:
    """Markdown rows: what happened to the turbines of each stage."""
    groups = (waiting, building)
    lines = [
        "| What happened | Construction not started | Under construction |",
        "|---|---|---|",
    ]
    counts = [what_happened(due) for due in groups]
    for name in counts[0]:
        cells = " | ".join(
            f"{count[name]} ({count[name] / len(due):.0%})"
            for count, due in zip(counts, groups, strict=True)
        )
        lines.append(f"| {name} | {cells} |")
    lines.append(f"| **Total** | **{len(waiting)}** | **{len(building)}** |")
    return lines


def write_report(
    turbines: pd.DataFrame, planned: pd.DataFrame, outcomes: pd.DataFrame
) -> str:
    """The whole report as Markdown."""
    end = int(turbines["last_listed"].max())
    due = due_turbines(turbines, end)
    groups = split_by_stage(due)
    share = share_started(due)
    ranges = {k: likely_range(due, k) for k in (0, HORIZON)}
    moves = date_moves(planned)
    later, earlier = (moves > 0).mean(), (moves < 0).mean()
    started, unseen = never_listed(turbines, outcomes)
    history = backlog(planned)
    now = turbines[turbines["outcome"] == "still planned"]
    biggest = now.groupby("plant_name").size().sort_values().tail(1)
    ended = due["outcome"].value_counts()
    _, building, waiting = groups.values()
    dropped = waiting[waiting["outcome"] == "canceled or postponed"]
    lost = len(dropped) / len(waiting)
    complete = building["first_stage"].str.startswith("(TS)").sum()
    far = [
        share_started(g[g["first_plan"] - g["first_listed"] > HORIZON])[HORIZON]
        for g in (building, waiting)
    ]
    text = [
        "# Do planned gas turbines start on time?",
        "",
        (
            f"Source: EIA-860M, the monthly U.S. generator list, {FIRST_MONTH} to "
            f"{LAST_MONTH} (72 files). Evidence label: PUBLIC-OBSERVED."
        ),
        "",
        "## Answer",
        "",
        (
            "**Most planned gas turbines miss their first date, and the construction stage "
            "shows which ones are likely to be built.**"
        ),
        "",
        (
            f"- **On the planned date:** {share[0]:.0%} of all {len(due)} turbines were "
            f"running, or about 1 in {1 / share[0]:.0f}."
        ),
        (
            f"- **A year later:** {share[HORIZON]:.0%} were running. For those already under "
            f"construction it was {share_started(building)[HORIZON]:.0%}; for those not "
            f"started, {share_started(waiting)[HORIZON]:.0%}."
        ),
        "",
        (
            "![When planned turbines started, by construction stage]"
            "(figures/stage1_planned_start_dates.png)"
        ),
        "",
        *share_table(groups),
        "",
        (
            f"The table covers {len(due)} turbines whose first planned date was at least "
            f"{HORIZON} months before the last file. Of these, {ended.get('started', 0)} "
            f"started, {ended.get('canceled or postponed', 0)} were canceled or postponed, "
            f"{ended.get('still planned', 0)} are still planned, and "
            f"{ended.get('outcome unknown', 0)} left the list without a known outcome. "
            "Every one that did not start counts as not running."
        ),
        "",
        (
            "**What under construction means:** the generating unit is being built at the "
            "plant, as its owner reports to EIA. It is not the turbine being made in a "
            "factory, and EIA does not say if the turbine was ordered or delivered. Each "
            "unit has its own status, so one plant can have units in both groups. Of the "
            f"{len(building)} units in this group, {complete} had finished construction "
            "but were not yet in commercial operation."
        ),
        "",
        f"What had happened to them by {pd.Period(LAST_MONTH):%B %Y}:",
        "",
        *outcome_table(waiting, building),
        "",
        (
            "Shares are rounded, so they may not add up to exactly 100%. EIA puts canceled "
            "and postponed projects on one list, so some may still come back. The "
            f"{len(dropped)} canceled or postponed turbines whose construction had not "
            f"started are at {dropped['plant_id'].nunique()} plants, so a few project "
            "decisions can move this share."
        ),
        "",
        (
            "**What it means for planning:** look at the stage, not only the date. A "
            "turbine under construction usually comes months late. Of the turbines whose "
            f"construction had not started, {lost:.0%} were canceled or postponed."
        ),
        "",
        (
            "Part of the gap comes from time: early projects also have dates further away. "
            f"Among turbines planned more than {HORIZON} months ahead, {far[0]:.0%} of "
            f"those under construction ran a year after the date, against {far[1]:.0%} of the "
            "others. The groups are then small, so read this as a direction."
        ),
        "",
        "## How dates move",
        "",
        (
            f"From one month to the next, {later:.1%} of the dates moved later and "
            f"{earlier:.1%} moved earlier. A typical move later is "
            f"{moves[moves > 0].median():.0f} months."
        ),
        "",
        "## The list today",
        "",
        "| November | Planned turbines | Plants | Capacity (GW) |",
        "|---|---|---|---|",
        *[
            f"| {r.month[:4]} | {r.turbines} | {r.plants} | {r.gw:.1f} |"
            for r in history.itertuples()
        ],
        "",
        (
            f"One plant, {biggest.index[0]}, has {biggest.iloc[0]} of the {len(now)} "
            "turbines. So count plants or capacity, not only turbines."
        ),
        "",
        "## Limits",
        "",
        (
            "- EIA does not say why a date moved. Permits, money, parts and grid "
            "connections all look the same here. This is the owner's plan, not a "
            "manufacturer's delivery or installation schedule."
        ),
        (
            "- For turbines already on the first list, the first date is the plan in "
            f"{pd.Period(FIRST_MONTH):%B %Y}. It may have moved before."
        ),
        (
            f"- The results come from {due['plant_id'].nunique()} plants, and turbines at one "
            "plant often move together, so the shares are not exact. The likely range (95% "
            f"confidence) is {ranges[0][0]:.0%} to {ranges[0][1]:.0%} on the planned date, "
            f"and {ranges[HORIZON][0]:.0%} to {ranges[HORIZON][1]:.0%} a year later, for all "
            "turbines together."
        ),
        (
            f"- {unseen} of the {started} turbines that started after {FIRST_MONTH} were "
            "never on a planned list. Nothing is known about their plans."
        ),
        (
            "- Two turbines changed plant number before they started. They were linked by "
            "hand; see `MOVED_GENERATORS` in `config.py`."
        ),
        (
            "- Only generators at sites of 1 MW or more are listed. Steam turbines of "
            "combined cycle plants are left out."
        ),
        "",
        "## Reproduce",
        "",
        "```",
        "python -m gtperf.eia860m",
        "python -m gtperf.planned",
        "python -m gtperf.schedule",
        "python -m gtperf.schedule_report",
        "```",
    ]
    return "\n".join(text) + "\n"


def save_report(text: str) -> Path:
    """Write the report and return the file path."""
    path = REPORTS_DIR / "planned_projects.md"
    path.write_text(text, encoding="utf-8")
    return path


if __name__ == "__main__":
    turbines = load_turbines()
    due = due_turbines(turbines, int(turbines["last_listed"].max()))
    figure = draw_starts(split_by_stage(due))
    print(f"saved {save_figure(figure, 'stage1_planned_start_dates')}")
    report = write_report(turbines, load_planned(), load_outcomes())
    print(f"saved {save_report(report)}")
