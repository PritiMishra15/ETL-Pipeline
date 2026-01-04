import pandas as pd
from db import get_connection

def transform_data(df):
    # Standardize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Remove duplicate rows
    df.drop_duplicates(inplace=True)

    # Handle missing values
    df.fillna({
        col: 0 if df[col].dtype != 'object' else "UNKNOWN"
        for col in df.columns
    }, inplace=True)

    # Convert numeric columns
    for col in df.select_dtypes(include='object'):
        try:
            df[col] = pd.to_numeric(df[col])
        except:
            pass

    # Example derived column
    if "amount" in df.columns:
        df["amount_category"] = df["amount"].apply(
            lambda x: "HIGH" if x > 10000 else "LOW"
        )

    return df

def etl_process(csv_path, table_name):
    # -------- EXTRACT --------
    df = pd.read_csv(csv_path)

    # -------- TRANSFORM --------
    #df = transform_data(df)
    df.columns=["id","name","value"]

    # -------- LOAD --------
    conn = get_connection()
    cursor = conn.cursor()

    cols = ",".join(df.columns)

    placeholders = ",".join(["?"] * len(df.columns))
    print(cols)
    print(placeholders)
    sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    
    data = []
    for _, row in df.iterrows():
        data.append(
        tuple(
            None if pd.isna(v) else str(v) if isinstance(v, pd.Timestamp) else v
            for v in row.tolist()
        )
    )

    cursor.fast_executemany = True
    cursor.executemany(sql, data)
    conn.commit()
    conn.close()
