"""Unifica nombres de producto escritos de formas distintas."""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

import pandas as pd

_UNIT_FIXES = [
    (r"\b(\d+)\s*(litros?|lts?|lt|l)\b", r"\1l"),
    (r"\b(\d+)\s*(kilos?|kgs?|kg)\b", r"\1kg"),
    (r"\b(\d+)\s*(gramos?|grs?|gr|g)\b", r"\1g"),
    (r"\b(\d+)\s*(cl|ml)\b", r"\1\2"),
]


def normalize_name(text: str) -> str:
    """'Aceite Girasol 5 LT.' -> 'aceite girasol 5l' (sin acentos ni signos)."""
    text = unicodedata.normalize("NFD", str(text))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    text = re.sub(r"[^\w\s]", " ", text)
    for pattern, repl in _UNIT_FIXES:
        text = re.sub(pattern, repl, text)
    return re.sub(r"\s+", " ", text).strip()


def _similar(a: str, b: str) -> float:
    ta, tb = " ".join(sorted(a.split())), " ".join(sorted(b.split()))
    return SequenceMatcher(None, ta, tb).ratio()


def assign_canonical(df: pd.DataFrame, threshold: float = 0.88) -> pd.DataFrame:
    """Añade la columna 'producto_norm' agrupando nombres casi idénticos.

    Dos nombres se unifican si, tras normalizar, su similitud >= threshold
    y comparten las mismas cifras (para no mezclar '5l' con '1l').
    """
    out = df.copy()
    normalized = out["producto"].map(normalize_name)
    canon: list[str] = []
    mapping: dict[str, str] = {}
    for name in normalized.unique():
        numbers = set(re.findall(r"\d+\w*", name))
        match = None
        for existing in canon:
            same_numbers = set(re.findall(r"\d+\w*", existing)) == numbers
            if same_numbers and _similar(name, existing) >= threshold:
                match = existing
                break
        if match is None:
            canon.append(name)
            match = name
        mapping[name] = match
    out["producto_norm"] = normalized.map(mapping)
    return out
