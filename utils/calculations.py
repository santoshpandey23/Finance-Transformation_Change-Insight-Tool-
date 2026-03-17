
from __future__ import annotations

from typing import Dict, List
import pandas as pd

MASTER_COLUMNS = [
    "Change_ID","Tower","Process","Scenario_Name","Scenario_Level","As_Is","To_Be",
    "Process_Change","Role_Change","Tech_Change","AI_Impact","Control_Change","Volume_Impact","Behavior_Impact",
    "Leadership_Readiness","Capacity_Readiness","Training_Readiness","Technology_Readiness","Stakeholder_Readiness",
    "Adoption_Risk","Controls_Risk","Complexity_Risk","Resistance_Risk","Dependency_Risk",
    "Impact_Score","Overall_Change_Category","Readiness_Score","Readiness_Label","Risk_Score","Risk_Label","Row_Status"
]
STAKEHOLDER_COLUMNS = ["Change_ID","Stakeholder","Work_Impact","Skill_Impact","Behavior_Impact","Row_Status"]

IMPACT_DIMS = ["Process_Change","Role_Change","Tech_Change","AI_Impact","Control_Change","Volume_Impact","Behavior_Impact"]
READINESS_DIMS = ["Leadership_Readiness","Capacity_Readiness","Training_Readiness","Technology_Readiness","Stakeholder_Readiness"]
RISK_DIMS = ["Adoption_Risk","Controls_Risk","Complexity_Risk","Resistance_Risk","Dependency_Risk"]

DEFAULT_EQUAL_WEIGHTS = {
    "impact": {d: round(100/len(IMPACT_DIMS), 2) for d in IMPACT_DIMS},
    "readiness": {d: round(100/len(READINESS_DIMS), 2) for d in READINESS_DIMS},
    "risk": {d: round(100/len(RISK_DIMS), 2) for d in RISK_DIMS},
}
# adjust rounding remainder to exact 100
for group, dims in [("impact", IMPACT_DIMS), ("readiness", READINESS_DIMS), ("risk", RISK_DIMS)]:
    total = sum(DEFAULT_EQUAL_WEIGHTS[group].values())
    DEFAULT_EQUAL_WEIGHTS[group][dims[-1]] = round(DEFAULT_EQUAL_WEIGHTS[group][dims[-1]] + (100-total), 2)

DIMENSION_GUIDES: Dict[str, Dict[str, object]] = {
    "Process_Change": {
        "label": "Process Change",
        "definition": "Extent to which the end-to-end process flow, sequence, handoffs, approvals, and execution model change.",
        "ratings": {
            1: "Less than 10% of process steps change; same flow and ownership remain.",
            2: "Limited optimization; up to 25% of steps or approvals adjust.",
            3: "About 25–50% of steps, handoffs, or approvals change.",
            4: "More than 50% of flow changes or major ownership shifts occur.",
            5: "Process is fundamentally reimagined and materially different from today.",
        },
    },
    "Role_Change": {
        "label": "Role Change",
        "definition": "Degree to which roles, responsibilities, accountability, and decision rights change.",
        "ratings": {
            1: "Same roles and responsibilities remain.",
            2: "Minor task changes; role purpose remains broadly the same.",
            3: "Noticeable redistribution of work or accountability.",
            4: "Role expectations materially change for core users.",
            5: "New roles created, old roles removed, or role identity fundamentally changes.",
        },
    },
    "Tech_Change": {
        "label": "Technology & Platform Change",
        "definition": "Extent to which systems, platforms, tools, integrations, and data architecture change. Focus on WHAT tools or platforms change, not how the work is executed.",
        "ratings": {
            1: "Same systems and tools continue with no meaningful change.",
            2: "Minor enhancements or configuration changes in existing tools.",
            3: "New tools introduced alongside current systems.",
            4: "Major platform shift affecting daily work or integrations.",
            5: "Full technology re-architecture, such as ERP replacement or major platform transformation.",
        },
    },
    "AI_Impact": {
        "label": "Intelligent Automation Impact",
        "definition": "Extent to which automation, AI, or agentic systems change how work is executed. Focus on HOW work is performed: manual → automated → autonomous. This does not measure platform change.",
        "ratings": {
            1: "Minimal / no automation; work remains largely manual.",
            2: "Basic automation such as rules-based workflow or RPA for repetitive tasks.",
            3: "AI-assisted execution; AI supports tasks or decisions, but humans still drive execution.",
            4: "AI-driven or agent-based execution with human oversight.",
            5: "Autonomous or agentic system manages the process with minimal human intervention.",
        },
    },
    "Control_Change": {
        "label": "Control Change",
        "definition": "Degree to which controls, approvals, monitoring, auditability, or compliance logic change.",
        "ratings": {
            1: "Controls remain largely unchanged.",
            2: "Small updates to approval or validation logic.",
            3: "Moderate redesign of controls or monitoring approach.",
            4: "Significant control redesign due to new flow, automation, or AI.",
            5: "Control environment is fundamentally redefined and needs major governance reset.",
        },
    },
    "Volume_Impact": {
        "label": "Volume / Capacity Impact",
        "definition": "Degree to which workload volume, productivity expectations, or effort demand changes.",
        "ratings": {
            1: "Less than 10% productivity or workload change.",
            2: "Around 10–20% change in effort or capacity.",
            3: "Around 20–40% shift in effort or throughput.",
            4: "Around 40–60% shift; staffing model implications likely.",
            5: "More than 60% shift; major capacity redesign likely.",
        },
    },
    "Behavior_Impact": {
        "label": "Behavior Change",
        "definition": "Degree to which mindset, ways of working, collaboration habits, or manager expectations must change.",
        "ratings": {
            1: "No meaningful behavior change needed.",
            2: "Small adjustment in habits or coordination.",
            3: "Moderate shift in how work is done or decisions are made.",
            4: "Significant mindset shift required across team or role.",
            5: "Fundamental behavior and culture shift required for success.",
        },
    },
    "Leadership_Readiness": {
        "label": "Leadership Readiness",
        "definition": "Extent to which leaders are aligned, visible, and prepared to sponsor the change.",
        "ratings": {1: "Leadership unclear, absent, or not aligned.", 2: "Limited sponsorship and inconsistent messaging.", 3: "Moderate alignment; support exists but is uneven.", 4: "Strong visible support with mostly aligned messaging.", 5: "Highly aligned, visible, active sponsorship across leaders."},
    },
    "Capacity_Readiness": {
        "label": "Capacity Readiness",
        "definition": "Extent to which teams have bandwidth and ability to absorb the change.",
        "ratings": {1: "No realistic capacity to absorb change.", 2: "Significant overload or competing priorities.", 3: "Some capacity exists, but constraints are notable.", 4: "Good capacity with manageable pressure.", 5: "Strong available capacity and resourcing."},
    },
    "Training_Readiness": {
        "label": "Training Readiness",
        "definition": "Extent to which training needs are understood and can be addressed in time.",
        "ratings": {1: "No training plan or major gaps unknown.", 2: "Early understanding only; training not yet shaped.", 3: "Moderate clarity on needs; partial readiness.", 4: "Training approach largely defined and feasible.", 5: "Training needs clear and rollout plans are ready."},
    },
    "Technology_Readiness": {
        "label": "Technology Readiness",
        "definition": "Extent to which enabling tools, systems, and data are ready to support the change.",
        "ratings": {1: "Technology not ready or highly unstable.", 2: "Major gaps remain.", 3: "Moderate readiness with known dependencies.", 4: "Mostly ready with manageable issues.", 5: "Technology environment is ready and dependable."},
    },
    "Stakeholder_Readiness": {
        "label": "Stakeholder Readiness",
        "definition": "Extent to which impacted stakeholders understand and are prepared for the change.",
        "ratings": {1: "Stakeholders unaware or highly unprepared.", 2: "Limited awareness and low preparedness.", 3: "Basic awareness exists; readiness is mixed.", 4: "Good understanding and reasonable preparedness.", 5: "Stakeholders are well informed and ready to adopt."},
    },
    "Adoption_Risk": {
        "label": "Adoption Risk",
        "definition": "Likelihood that users will not adopt the new way of working effectively.",
        "ratings": {1: "Very low likelihood of adoption issues.", 2: "Low risk; only limited support needed.", 3: "Moderate risk; some adoption barriers expected.", 4: "High risk; strong support and reinforcement needed.", 5: "Very high risk of low adoption without major intervention."},
    },
    "Controls_Risk": {
        "label": "Controls Risk",
        "definition": "Risk that control failure, compliance gaps, or audit issues emerge during or after change.",
        "ratings": {1: "Minimal control or compliance risk.", 2: "Low risk; minor adjustments needed.", 3: "Moderate risk; monitoring required.", 4: "High risk; governance attention required.", 5: "Very high risk; major control redesign and oversight needed."},
    },
    "Complexity_Risk": {
        "label": "Complexity Risk",
        "definition": "Risk arising from implementation complexity, dependencies, or change volume.",
        "ratings": {1: "Very simple change with minimal dependencies.", 2: "Low complexity.", 3: "Moderate complexity with manageable dependencies.", 4: "High complexity with several cross-functional dependencies.", 5: "Very high complexity with major sequencing and coordination risk."},
    },
    "Resistance_Risk": {
        "label": "Resistance Risk",
        "definition": "Likelihood of active or passive resistance from impacted groups.",
        "ratings": {1: "Minimal expected resistance.", 2: "Low resistance likely.", 3: "Moderate resistance possible in some groups.", 4: "High resistance likely in key areas.", 5: "Very high resistance expected; major engagement needed."},
    },
    "Dependency_Risk": {
        "label": "Dependency Risk",
        "definition": "Risk created by reliance on other teams, systems, decisions, or timelines.",
        "ratings": {1: "Minimal dependency risk.", 2: "Low dependency exposure.", 3: "Moderate dependency risk.", 4: "High dependency risk affecting timeline or quality.", 5: "Very high dependency risk with strong chance of disruption."},
    },
}


def generate_next_change_id(existing: pd.Series) -> str:
    nums = existing.astype(str).str.extract(r"CHG-(\d+)", expand=False).dropna().astype(int)
    next_num = 1 if nums.empty else nums.max() + 1
    return f"CHG-{next_num:03d}"


def fill_missing_change_ids(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    existing = df["Change_ID"].astype(str)
    for idx, value in df["Change_ID"].items():
        if str(value).strip() == "" or str(value).lower() == "nan":
            new_id = generate_next_change_id(existing)
            df.at[idx, "Change_ID"] = new_id
            existing = pd.concat([existing, pd.Series([new_id])], ignore_index=True)
            if str(df.at[idx, "Row_Status"]).strip() in {"", "Baseline"}:
                df.at[idx, "Row_Status"] = "Custom"
    return df


def _normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    total = sum(float(v) for v in weights.values() if pd.notna(v))
    if total <= 0:
        return {k: 1/len(weights) for k in weights}
    return {k: float(v)/total for k, v in weights.items()}


def score_to_change_category(score: float) -> str:
    if pd.isna(score): return ""
    if score <= 1.5: return "No Change"
    if score <= 2.5: return "Minor Optimization"
    if score <= 3.5: return "Moderate Redesign"
    if score <= 4.5: return "Major Redesign"
    return "End-to-End Reimagination"


def score_to_level(score: float) -> str:
    if pd.isna(score): return ""
    if score <= 1.5: return "Very Low"
    if score <= 2.5: return "Low"
    if score <= 3.5: return "Moderate"
    if score <= 4.5: return "High"
    return "Very High"


def calculate_weighted_score(row: pd.Series, dims: List[str], weights: Dict[str, float]) -> float:
    norm = _normalize_weights(weights)
    total = sum(float(row.get(dim, 0)) * norm.get(dim, 0) for dim in dims)
    return round(total, 2)


def recalculate_master(df: pd.DataFrame, weight_config: Dict[str, Dict[str, float]] | None = None) -> pd.DataFrame:
    weight_config = weight_config or DEFAULT_EQUAL_WEIGHTS
    df = fill_missing_change_ids(df.copy())
    df["Impact_Score"] = df.apply(lambda r: calculate_weighted_score(r, IMPACT_DIMS, weight_config["impact"]), axis=1)
    df["Overall_Change_Category"] = df["Impact_Score"].apply(score_to_change_category)
    df["Readiness_Score"] = df.apply(lambda r: calculate_weighted_score(r, READINESS_DIMS, weight_config["readiness"]), axis=1)
    df["Readiness_Label"] = df["Readiness_Score"].apply(score_to_level)
    df["Risk_Score"] = df.apply(lambda r: calculate_weighted_score(r, RISK_DIMS, weight_config["risk"]), axis=1)
    df["Risk_Label"] = df["Risk_Score"].apply(score_to_level)
    return df[MASTER_COLUMNS].copy()


def ensure_master_schema(df: pd.DataFrame, weight_config: Dict[str, Dict[str, float]] | None = None) -> pd.DataFrame:
    df = df.copy()
    for col in MASTER_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    for col in IMPACT_DIMS + READINESS_DIMS + RISK_DIMS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(3).clip(1,5).round(0).astype(int)
    for col in ["Impact_Score","Readiness_Score","Risk_Score"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Change_ID"] = df["Change_ID"].astype(str).str.strip()
    df["Row_Status"] = df["Row_Status"].replace("", pd.NA).fillna("Baseline")
    return recalculate_master(df, weight_config)


def ensure_stakeholder_schema(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in STAKEHOLDER_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    for col in ["Work_Impact","Skill_Impact","Behavior_Impact"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(3).clip(1,5).round(0).astype(int)
    df["Change_ID"] = df["Change_ID"].astype(str).str.strip()
    df["Row_Status"] = df["Row_Status"].replace("", pd.NA).fillna("Baseline")
    return df[STAKEHOLDER_COLUMNS].copy()


def get_dimension_tooltip(key: str) -> str:
    g = DIMENSION_GUIDES[key]
    lines = [g["definition"], "", "Scale:"]
    for score, desc in g["ratings"].items():
        lines.append(f"{score} — {desc}")
    return "\n".join(lines)


def get_rating_descriptor(key: str, score: int) -> str:
    return f"{score} — {DIMENSION_GUIDES[key]['ratings'].get(int(score), '')}"


def build_overview_text(filtered_master: pd.DataFrame) -> str:
    if filtered_master.empty:
        return "No changes match the current filter selection."
    top_towers = filtered_master.groupby("Tower")["Impact_Score"].mean().sort_values(ascending=False).head(2).index.tolist()
    top_process = filtered_master.sort_values("Impact_Score", ascending=False).iloc[0]["Process"]
    avg_risk = filtered_master["Risk_Score"].mean()
    avg_readiness = filtered_master["Readiness_Score"].mean()
    return (
        f"The filtered portfolio contains {filtered_master['Change_ID'].nunique()} unique changes. "
        f"Average impact is {filtered_master['Impact_Score'].mean():.2f}. Highest concentration is in {', '.join(top_towers)}. "
        f"The current highest-impact process is {top_process}. Average readiness is {avg_readiness:.2f} and average risk is {avg_risk:.2f}."
    )
