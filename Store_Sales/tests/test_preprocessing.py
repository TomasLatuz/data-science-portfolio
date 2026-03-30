import pandas as pd
from pathlib import Path
from Store_Sales.src.preprocessing import clean_holidays


def _normalize_for_compare(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["date", "locale", "locale_name", "description"]

    out = df[cols].copy()
    out["date"] = pd.to_datetime(out["date"])
    out = out.sort_values(cols).reset_index(drop=True)
    return out


def test_clean_holidays_matches_expected_clean_sheet():
    xlsx_path = Path("Store_Sales/tests/test_dataset/holidays_events_testing.xlsx")
    debug_path = Path("Store_Sales/tests/test_dataset/debug_output.xlsx")

    assert xlsx_path.exists(), f"No existe el archivo de prueba: {xlsx_path}"

    df_test = pd.read_excel(xlsx_path, sheet_name="test")
    df_expected = pd.read_excel(xlsx_path, sheet_name="clean")
    df_test["date"] = pd.to_datetime(df_test["date"])
    df_expected["date"] = pd.to_datetime(df_expected["date"])

    df_result = clean_holidays(df_test)
    df_result["date"] = pd.to_datetime(df_result["date"])

    df_result_cmp = _normalize_for_compare(df_result)
    df_expected_cmp = _normalize_for_compare(df_expected)

    try:
        # comparación principal
        pd.testing.assert_frame_equal(df_result_cmp, df_expected_cmp, check_dtype=False)

        # ✅ si pasa → borrar debug si existe
        if debug_path.exists():
            debug_path.unlink()

    except AssertionError as e:
        # ❌ si falla → guardar Excel para inspección
        with pd.ExcelWriter(debug_path, engine="openpyxl") as writer:
            df_result_cmp.to_excel(writer, sheet_name="result", index=False)
            df_expected_cmp.to_excel(writer, sheet_name="expected", index=False)

        raise AssertionError(
            f"El resultado no coincide. Se generó archivo debug en: {debug_path}"
        ) from e