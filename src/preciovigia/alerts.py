"""Detección de subidas de precio y comparación entre proveedores."""
from __future__ import annotations

import pandas as pd

INCREASE_COLS = ["producto", "proveedor", "precio_anterior", "precio_actual",
                 "subida_pct", "fecha_cambio", "impacto_mensual_eur"]
COMPARE_COLS = ["producto", "proveedor", "ultimo_precio", "mas_barato", "sobrecoste_pct"]


def detect_increases(df: pd.DataFrame, threshold_pct: float = 5.0) -> pd.DataFrame:
    """Subidas entre la penúltima y la última compra de cada producto/proveedor.

    Requiere 'producto_norm'. Devuelve una fila por subida >= threshold_pct,
    ordenada por impacto mensual estimado.
    """
    rows = []
    span_days = max((df["fecha"].max() - df["fecha"].min()).days, 30)
    months = span_days / 30.0

    for (prov, _prod), grp in df.groupby(["proveedor", "producto_norm"]):
        grp = grp.sort_values("fecha")
        if len(grp) < 2:
            continue
        prev, last = grp.iloc[-2], grp.iloc[-1]
        old, new = float(prev["precio_unitario"]), float(last["precio_unitario"])
        pct = (new - old) / old * 100
        if pct < threshold_pct:
            continue
        monthly_qty = grp["cantidad"].sum() / months
        rows.append({
            "producto": grp["producto"].iloc[-1],
            "proveedor": prov,
            "precio_anterior": round(old, 2),
            "precio_actual": round(new, 2),
            "subida_pct": round(pct, 1),
            "fecha_cambio": last["fecha"].date(),
            "impacto_mensual_eur": round((new - old) * monthly_qty, 2),
        })
    result = pd.DataFrame(rows, columns=INCREASE_COLS)
    return result.sort_values("impacto_mensual_eur", ascending=False).reset_index(drop=True)


def compare_suppliers(df: pd.DataFrame) -> pd.DataFrame:
    """Para productos comprados a 2+ proveedores, compara su último precio."""
    last = (
        df.sort_values("fecha")
        .groupby(["producto_norm", "proveedor"], as_index=False)
        .last()[["producto_norm", "producto", "proveedor", "precio_unitario"]]
    )
    rows = []
    for _, grp in last.groupby("producto_norm"):
        if grp["proveedor"].nunique() < 2:
            continue
        best = grp.loc[grp["precio_unitario"].idxmin()]
        for _, r in grp.iterrows():
            diff = r["precio_unitario"] - best["precio_unitario"]
            rows.append({
                "producto": r["producto"],
                "proveedor": r["proveedor"],
                "ultimo_precio": round(r["precio_unitario"], 2),
                "mas_barato": best["proveedor"],
                "sobrecoste_pct": round(diff / best["precio_unitario"] * 100, 1),
            })
    result = pd.DataFrame(rows, columns=COMPARE_COLS)
    return result.sort_values("sobrecoste_pct", ascending=False).reset_index(drop=True)
