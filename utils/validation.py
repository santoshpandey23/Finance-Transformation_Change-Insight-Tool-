
from __future__ import annotations
from typing import List
import pandas as pd
from .calculations import IMPACT_DIMS, READINESS_DIMS, RISK_DIMS

REQUIRED_MASTER_FIELDS = ["Change_ID", "Tower", "Process", "Scenario_Name"]
REQUIRED_STAKEHOLDER_FIELDS = ["Change_ID", "Stakeholder"]

def validate_master_df(df: pd.DataFrame) -> List[str]:
    issues: List[str] = []
    for field in REQUIRED_MASTER_FIELDS:
        if df[field].astype(str).str.strip().eq("").any():
            issues.append(f"Mandatory field missing in master data: {field}")
    if df["Change_ID"].duplicated().any():
        dups = df.loc[df["Change_ID"].duplicated(), "Change_ID"].tolist()
        issues.append(f"Duplicate Change_ID values found: {', '.join(map(str, dups[:5]))}")
    for col in IMPACT_DIMS + READINESS_DIMS + RISK_DIMS:
        num = pd.to_numeric(df[col], errors='coerce')
        if ((num < 1) | (num > 5)).any():
            issues.append(f"Scores must stay between 1 and 5 for {col}")
    return issues

def validate_stakeholder_df(df: pd.DataFrame, valid_change_ids: pd.Series) -> List[str]:
    issues: List[str] = []
    for field in REQUIRED_STAKEHOLDER_FIELDS:
        if df[field].astype(str).str.strip().eq("").any():
            issues.append(f"Mandatory field missing in stakeholder data: {field}")
    invalid = ~df["Change_ID"].astype(str).isin(valid_change_ids.astype(str))
    if invalid.any():
        sample = df.loc[invalid, "Change_ID"].astype(str).unique().tolist()[:5]
        issues.append(f"Stakeholder rows linked to unknown Change_ID: {', '.join(sample)}")
    return issues

def validate_weights(weights: dict[str, dict[str, float]]) -> List[str]:
    issues: List[str] = []
    for group, mapping in weights.items():
        total = sum(float(v) for v in mapping.values())
        if total > 100.0001:
            issues.append(f"{group.title()} weights exceed 100% (current total: {total:.2f}%).")
    return issues
