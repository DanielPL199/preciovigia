"""Lectura y limpieza de albaranes/facturas en CSV o Excel."""
from __future__ import annotations

import io
import unicodedata
from typing import BinaryIO, Union

import pandas as pd

REQUIRED = ["fecha", "proveedor", "producto", "cantidad", "precio_unitario"]

# Nombres de columna aceptados (en minúsculas y sin acentos) -> nombre interno
ALIASES = {
    "fecha": "fecha", "date": "fecha", "dia": "fecha",
    "proveedor": "proveedor", "supplier": "proveedor", "vendedor": "proveedor",
    "producto": "producto", "articulo": "producto", "descripcion": "producto",
    "item": "producto", "concepto": "producto",
    "cantidad": "cantidad", "cant": "cantidad", "unidades": "cantidad", "qty": "cantidad",
    "precio_unitario": "precio_unitario", "precio": "precio_unitario",
    "precio unitario": "precio_unitario", "p.unitario": "precio_unitario",
    "unit_price": "precio_unitario", "pvp": "precio_unitario",
}


class ImportError_(ValueError):
    """Error de formato en el archivo importado (mensaje pensado para el usuario)."""


def _strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def _to_number(series: pd.Series) -> pd.Series:
    """Convierte '1.234,56', '1,5 €' o 3.2 en números."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    cleaned = (
        series.astype(str)
        .str.replace(r"[€$\s]", "", regex=True)
        .str.replace(r"\.(?=\d{3}(\D|$))", "", regex=True)  # separador de miles
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Renombra columnas, valida y limpia tipos. Devuelve el DataFrame estándar."""
    renamed = {}
    for col in df.columns:
        key = _strip_accents(str(col)).strip().lower()
        if key in ALIASES:
            renamed[col] = ALIASES[key]
    df = df.rename(columns=renamed)

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ImportError_(
            "Faltan columnas: " + ", ".join(missing)
            + ". Columnas necesarias: " + ", ".join(REQUIRED) + "."
        )

    df = df[REQUIRED].copy()
    df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True, errors="coerce")
    df["cantidad"] = _to_number(df["cantidad"])
    df["precio_unitario"] = _to_number(df["precio_unitario"])
    df["proveedor"] = df["proveedor"].astype(str).str.strip()
    df["producto"] = df["producto"].astype(str).str.strip()

    df = df.dropna(subset=["fecha", "cantidad", "precio_unitario"])
    df = df[(df["precio_unitario"] > 0) & (df["cantidad"] > 0)]
    if df.empty:
        raise ImportError_("No quedó ninguna fila válida tras limpiar el archivo.")
    return df.sort_values("fecha").reset_index(drop=True)


def load_file(source: Union[str, BinaryIO], filename: str | None = None) -> pd.DataFrame:
    """Carga un .csv, .xlsx o .xls desde una ruta o un archivo subido."""
    name = (filename or (source if isinstance(source, str) else "")).lower()
    if name.endswith((".xlsx", ".xls")):
        raw = pd.read_excel(source)
    elif name.endswith((".csv", ".txt")):
        if isinstance(source, str):
            with open(source, "rb") as fh:
                content = fh.read()
        else:
            content = source.read()
        raw = pd.read_csv(io.BytesIO(content), sep=None, engine="python", encoding_errors="replace")
    else:
        raise ImportError_("Formato no soportado. Usa .csv o .xlsx.")
    return clean_dataframe(raw)
