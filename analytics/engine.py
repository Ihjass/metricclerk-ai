"""Deterministic Pandas aggregates; no dynamic SQL or generated Python."""
import math
import pandas as pd
from .data import NUMERIC
from .plans import Plan, validate_plan


def _number(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _filter(frame, filt):
    column = frame[filt.column]
    value = filt.value
    if filt.column not in NUMERIC:
        column = column.str.casefold()
        value = value.strip().casefold()
    if filt.op == "eq":
        mask = column == value
    elif filt.op == "ne":
        mask = column != value
    elif filt.op == "gt":
        mask = column > value
    elif filt.op == "gte":
        mask = column >= value
    elif filt.op == "lt":
        mask = column < value
    else:
        mask = column <= value
    return frame.loc[mask.fillna(False)]


def _aggregate(values, metric):
    if values.empty or values.notna().sum() == 0:
        return None
    if metric == "mean":
        return _number(values.mean())
    if metric == "sum":
        return _number(values.sum(min_count=1))
    if metric == "min":
        return _number(values.min())
    if metric == "max":
        return _number(values.max())
    return _number(values.median())


def execute(frame: pd.DataFrame, plan: Plan) -> dict:
    validate_plan(plan, frame.columns)
    if plan.status == "unsupported":
        return {"status": "unsupported", "reason": plan.reason, "results": []}
    results = []
    for action in plan.analyses:
        selected = frame
        for filt in action.filters:
            selected = _filter(selected, filt)
        matched = len(selected)
        rows = []
        groups_total = 0
        group_missing = 0
        if action.group_by is None:
            valid = matched if action.metric == "count" else int(selected[action.column].notna().sum())
            rows = [{"value": matched if action.metric == "count" else
                     _aggregate(selected[action.column], action.metric),
                     "rows": matched, "valid_values": valid}]
            groups_total = 1
        else:
            group_missing = int(selected[action.group_by].isna().sum())
            for group, subset in selected.groupby(action.group_by, sort=False, dropna=True, observed=True):
                valid = len(subset) if action.metric == "count" else int(subset[action.column].notna().sum())
                rows.append({"group": _number(group),
                             "value": len(subset) if action.metric == "count" else
                             _aggregate(subset[action.column], action.metric),
                             "rows": len(subset), "valid_values": valid})
            groups_total = len(rows)
            if action.sort == "group_asc":
                rows.sort(key=lambda r: r["group"])
            else:
                # Missing values always last, tie-break lexically for stability.
                rows.sort(key=lambda r: (r["value"] is None,
                          0 if r["value"] is None else
                          -r["value"] if action.sort == "value_desc" else r["value"],
                          str(r["group"])))
            rows = rows[:action.limit]
        results.append({
            "metric": action.metric, "column": action.column, "group_by": action.group_by,
            "filters": [f.model_dump() for f in action.filters],
            "matched_rows": matched, "missing_group_rows": group_missing,
            "total_groups": groups_total, "returned_rows": len(rows), "rows": rows,
            "chart": action.chart,
        })
    return {"status": "ok", "results": results}
