import pandas as pd

def clean_holidays(df):
    df = df.copy()
    # Asegurar texto y fechas
    df["date"] = pd.to_datetime(df["date"])
    df["description"] = df["description"].astype(str)

    # Eliminar todos los adicionales siempre que no sea un evento
    df = df[
    ~(
        (df["type"] != "Event") &
        (df["description"].str.contains(r"[+-]", regex=True, na=False))
    )
    ]

    # Eliminar transferred == True
    df = df[df["transferred"] != True].copy()

    # Eliminar descripciones que contengan "recupero" o "puente"
    mask_remove_desc = (
        df["description"].str.lower().str.contains("recupero|puente", na=False)
    )
    df = df[~mask_remove_desc].copy()

    # 3) limpiar "Traslado " al inicio de description
    df["description"] = (
        df["description"]
        .str.replace(r"^Traslado\s+", "", regex=True)
        .str.strip()
    )

    df = df.drop(columns=["transferred"], errors="ignore")
    return df

def add_store_info_and_holidays(df_timeseries, df_holidays, df_stores):
    # Agregar información de tiendas
    df_out = df_timeseries.merge(df_stores, on="store_nbr", how="left").copy()

    # Limpiar holidays
    df_holidays_clean = clean_holidays(df_holidays)
    holidays = df_holidays_clean.copy()

    # Asegurar tipos
    df_out["date"] = pd.to_datetime(df_out["date"])
    holidays["date"] = pd.to_datetime(holidays["date"])

    # Separar holidays según alcance
    hol_national = holidays[holidays["locale"] == "National"][["date", "description"]].copy()
    hol_regional = holidays[holidays["locale"] == "Regional"][["date", "locale_name", "description"]].copy()
    hol_local = holidays[holidays["locale"] == "Local"][["date", "locale_name", "description"]].copy()

    # Renombrar para evitar choques
    hol_national = hol_national.rename(columns={"description": "description_national"})
    hol_regional = hol_regional.rename(columns={
        "locale_name": "state",
        "description": "description_regional"
    })
    hol_local = hol_local.rename(columns={
        "locale_name": "city",
        "description": "description_local"
    })

    # Merge National
    df_out = df_out.merge(hol_national, on="date", how="left")

    # Merge Regional
    df_out = df_out.merge(hol_regional, on=["date", "state"], how="left")

    # Merge Local
    df_out = df_out.merge(hol_local, on=["date", "city"], how="left")

    # Prioridad: Local > Regional > National
    df_out["holiday"] = (
        df_out["description_local"]
        .combine_first(df_out["description_regional"])
        .combine_first(df_out["description_national"])
    )

    # Limpiar columnas auxiliares
    df_out = df_out.drop(columns=[
        "description_local",
        "description_regional",
        "description_national"
    ])

    return df_out