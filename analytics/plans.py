"""Strict JSON schema and semantic validation for bounded read-only plans."""
import json
import math
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, StrictStr, model_validator
from .data import ALLOWED, NUMERIC


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Filter(StrictModel):
    column: StrictStr
    op: Literal["eq", "ne", "gt", "gte", "lt", "lte"]
    value: str | int | float

    @model_validator(mode="after")
    def check_scalar(self):
        if isinstance(self.value, float) and not math.isfinite(self.value):
            raise ValueError("Numeric filter must be finite.")
        if isinstance(self.value, str) and len(self.value) > 150:
            raise ValueError("Filter text is too long.")
        return self


class Analysis(StrictModel):
    metric: Literal["count", "mean", "sum", "min", "max", "median"]
    column: str | None = None
    group_by: str | None = None
    filters: list[Filter] = Field(default_factory=list, max_length=5)
    sort: Literal["value_desc", "value_asc", "group_asc"] = "value_desc"
    limit: int = Field(default=10, ge=1, le=30)
    chart: Literal["none", "bar", "line"] = "none"

    @model_validator(mode="after")
    def check_shape(self):
        if self.metric == "count" and self.column is not None:
            raise ValueError("count means row count; omit column.")
        if self.metric != "count" and self.column not in NUMERIC:
            raise ValueError("Numeric metric requires an allowlisted numeric column.")
        if self.chart != "none" and self.group_by is None:
            raise ValueError("A chart requires group_by.")
        if self.chart == "line" and self.sort != "group_asc":
            raise ValueError("Line charts require group_asc order.")
        if self.group_by is None and self.sort == "group_asc":
            raise ValueError("group_asc requires group_by.")
        if self.group_by is not None and self.group_by not in ALLOWED:
            raise ValueError("Unsupported grouping column.")
        return self


class Plan(StrictModel):
    status: Literal["ok", "unsupported"]
    reason: str = Field(default="", max_length=250)
    analyses: list[Analysis] = Field(default_factory=list, max_length=3)

    @model_validator(mode="after")
    def check_status(self):
        if self.status == "ok" and not self.analyses:
            raise ValueError("Provide one to three analyses.")
        if self.status == "unsupported" and (self.analyses or not self.reason.strip()):
            raise ValueError("Unsupported requests need a reason and no analyses.")
        return self


def _object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate JSON key.")
        out[key] = value
    return out


def parse_plan(raw: str) -> Plan:
    if len(raw) > 16_000:
        raise ValueError("Plan response exceeds size limit.")
    # Do not extract arbitrary substrings, execute code, or repair invalid JSON.
    return Plan.model_validate(json.loads(raw, object_pairs_hook=_object,
                                          parse_constant=lambda _: (_ for _ in ()).throw(
                                              ValueError("Invalid JSON constant."))))


def validate_plan(plan: Plan, columns) -> Plan:
    """Validate every action before any execution."""
    available = set(columns) & ALLOWED
    for action in plan.analyses:
        for column in [action.column, action.group_by, *(f.column for f in action.filters)]:
            if column is not None and column not in available:
                raise ValueError("Requested column is not available.")
        for filter_ in action.filters:
            if filter_.column in NUMERIC:
                if type(filter_.value) not in (int, float):
                    raise ValueError("Numeric filters require a number.")
            elif not isinstance(filter_.value, str) or filter_.op not in ("eq", "ne"):
                raise ValueError("Category filters require text equality or inequality.")
    return plan
