
from __future__ import annotations
from io import BytesIO
from datetime import datetime
import pandas as pd

def build_excel_export(master_df: pd.DataFrame, stakeholder_df: pd.DataFrame, filters: dict, weights: dict) -> bytes:
    output = BytesIO()
    metadata = pd.DataFrame([
        {
            "Generated_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Filters": str(filters),
            "Impact_Weights": str(weights.get("impact", {})),
            "Readiness_Weights": str(weights.get("readiness", {})),
            "Risk_Weights": str(weights.get("risk", {})),
        }
    ])
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        metadata.to_excel(writer, index=False, sheet_name="Metadata")
        master_df.to_excel(writer, index=False, sheet_name="Change Summary")
        stakeholder_df.to_excel(writer, index=False, sheet_name="Stakeholder Impact")
        master_df[["Change_ID","Tower","Process","Scenario_Name","Readiness_Score","Readiness_Label","Risk_Score","Risk_Label"]].to_excel(writer, index=False, sheet_name="Readiness & Risk")
    return output.getvalue()
