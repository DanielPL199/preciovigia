from pathlib import Path

import pandas as pd
import pytest

from preciovigia.alerts import compare_suppliers, detect_increases
from preciovigia.importer import ImportError_, clean_dataframe, load_file
from preciovigia.matching import assign_canonical, normalize_name

DEMO = Path(__file__).resolve().parents[1] / "demo" / "albaranes_ejemplo.csv"


def test_normalize_name_unifies_units():
    assert normalize_name("Aceite Girasol 5 LT.") == normalize_name("aceite girasol 5L")
    assert normalize_name("Harina 25 kg") == normalize_name("HARINA 25kg")


def test_different_sizes_are_not_merged():
    df = pd.DataFrame({"producto": ["Aceite girasol 5L", "Aceite girasol 1L"]})
    out = assign_canonical(df)
    assert out["producto_norm"].nunique() == 2


def test_decimal_comma_and_aliases():
    raw = pd.DataFrame({
        "Fecha": ["01/10/2026"], "Proveedor": ["X"], "Artículo": ["Sal"],
        "Cant": ["2"], "Precio": ["1.234,50 €"],
    })
    out = clean_dataframe(raw)
    assert out.loc[0, "precio_unitario"] == pytest.approx(1234.50)


def test_missing_columns_gives_clear_error():
    with pytest.raises(ImportError_):
        clean_dataframe(pd.DataFrame({"a": [1]}))


def test_detect_increases_on_demo():
    df = assign_canonical(load_file(str(DEMO)))
    inc = detect_increases(df, threshold_pct=5)
    assert not inc.empty
    assert (inc["subida_pct"] >= 5).all()
    assert "Tomate pera kg" in inc["producto"].values


def test_compare_suppliers_finds_cheaper_option():
    df = assign_canonical(load_file(str(DEMO)))
    cmp_ = compare_suppliers(df)
    oil = cmp_[cmp_["producto"].str.lower().str.contains("aceite")]
    assert set(oil["mas_barato"]) == {"Makro"}
