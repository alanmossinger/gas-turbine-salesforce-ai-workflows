"""Report and figure: how often planned gas turbines start on the first planned date.

python -m gtperf.schedule_report writes reports/planned_projects.md and one figure.
Every number in the text is computed here from the saved tables.
"""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from gtperf.config import FIRST_MONTH, LAST_MONTH, MOVED_GENERATORS, REPORTS_DIR
from gtperf.planned import KEY, load_outcomes, load_planned
from gtperf.plots import BLUE, GRAY, TEXT, new_figure, save_figure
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


def split_parts(due: pd.DataFrame) -> dict[str, int]:
    """What happened to the turbines, in five parts. Each turbine is in one part."""
    on_time = int((due["started"] <= due["first_plan"]).sum())
    in_a_year, later, dropped, planned, unknown = what_happened(due).values()
    return {
        "On time": on_time,
        "Up to 1 year late": in_a_year - on_time,
        "Over 1\nyear late": later,
        "Still\nplanned*": planned + unknown,
        "Canceled or\npostponed": dropped,
    }


def draw_split(groups: dict[str, pd.DataFrame]) -> Figure:
    """One line for all turbines, split by what happened to them."""
    due, building, waiting = groups.values()
    parts, total = split_parts(due), len(due)
    on_time, *_, dropped = parts.values()
    unknown = what_happened(due)["Left the list, outcome unknown"]
    fig, ax = new_figure(
        f"Only 1 in {total / on_time:.0f} planned gas turbines starts on time, "
        f"and about 1 in {total / dropped:.0f} is canceled or "
        "postponed",
        f"What happened to {total} planned U.S. gas turbines by "
        f"{pd.Period(LAST_MONTH):%B %Y}",
        size=(9, 3.9),
    )
    left = 0.0
    colors = (BLUE, "#7fb4ee", "#c5defa", "#e3e3e3", GRAY)  # started, then not started
    for (name, count), color in zip(parts.items(), colors, strict=True):
        width = 100 * count / total
        middle, ink = left + width / 2, "white" if color == BLUE else TEXT
        ax.barh(0, width, 0.6, left, color=color, edgecolor="white", linewidth=2)
        style = {"ha": "center", "va": "center", "color": ink}
        ax.text(middle, 0.06, f"{width:.0f}%", size=17, weight="bold", **style)
        ax.text(middle, -0.16, f"{count}", size=10, **style)
        ax.text(middle, 0.35, name, size=10, weight="bold", ha="center", va="bottom")
        left += width
    built, planned = (share_started(g)[HORIZON] for g in (building, waiting))
    ax.text(
        0,
        -0.43,
        "The construction stage matters. Running a year after the planned date:\n"
        f"{built:.0%} of the {len(building)} turbines already being built, and "
        f"{planned:.0%} of the {len(waiting)} not being built yet.",
        va="top",
    )
    ax.set(xlim=(0, 100), ylim=(-0.8, 0.7), xticks=[], yticks=[])
    ax.grid(visible=False)
    ax.spines[:].set_visible(False)
    ax.set_xlabel(
        f"*Includes {unknown} turbines with an unknown outcome. Source: EIA-860M.",
        fontsize=9,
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
            "![What happened to the planned turbines: on time, late, still planned or canceled]"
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
    figure = draw_split(split_by_stage(due))
    print(f"saved {save_figure(figure, 'stage1_planned_start_dates')}")
    report = write_report(turbines, load_planned(), load_outcomes())
    print(f"saved {save_report(report)}")
