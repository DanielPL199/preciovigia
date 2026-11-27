"""Exportación de resultados a Excel."""
from __future__ import annotations

import io

import pandas as pd


def to_excel_bytes(increases: pd.DataFrame, comparison: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        increases.to_excel(writer, sheet_name="Subidas", index=False)
        comparison.to_excel(writer, sheet_name="Comparador", index=False)
        for sheet in writer.sheets.values():
            for col in sheet.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                sheet.column_dimensions[col[0].column_letter].width = min(width + 3, 45)
    return buffer.getvalue()
