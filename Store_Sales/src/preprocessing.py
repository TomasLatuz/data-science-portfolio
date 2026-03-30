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

