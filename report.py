import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import datetime
from db import get_connection


# ---------------- LOAD TODAY REPORT ----------------
def load_today_report():
    today = datetime.date.today().strftime("%Y-%m-%d")

    query = f"""
        SELECT
            file_name,
            table_name,
            total_records,
            inserted_records,
            failed_records,
            upload_date
        FROM etl_log
        WHERE CAST(upload_date AS DATE) = '{today}'
        ORDER BY upload_date DESC
    """

    conn = get_connection()
    df = pd.read_sql(query, conn)
    conn.close()

    return df


# ---------------- EXPORT FUNCTIONS ----------------
def export_report(df, fmt):
    if df.empty:
        messagebox.showwarning("No Data", "Nothing to export")
        return

    filetypes = {
        "csv": ("CSV Files", "*.csv"),
        "xlsx": ("Excel Files", "*.xlsx"),
        "txt": ("Text Files", "*.txt"),
    }

    path = filedialog.asksaveasfilename(
        initialdir="output",
        initialfile="ETL_Log",
        defaultextension=f".{fmt}",
        filetypes=[filetypes[fmt]]
    )

    if not path:
        return

    try:
        if fmt == "csv":
            df.to_csv(path, index=False)
        elif fmt == "xlsx":
            df.to_excel(path, index=False)
        elif fmt == "txt":
            df.to_string(open(path, "w"), index=False)

        messagebox.showinfo("Success", f"Report exported as {fmt.upper()}")
    except Exception as e:
        messagebox.showerror("Export Error", str(e))


# ---------------- REPORT WINDOW ----------------
def open_report_window():
    df = load_today_report()

    win = tk.Toplevel()
    win.title("Today's ETL Report")
    win.geometry("1000x500")

    # ---------- MAIN CONTAINER ----------
    container = ttk.Frame(win)
    container.pack(fill="both", expand=True, padx=10, pady=10)

    # ---------- TREEVIEW ----------
    cols = list(df.columns) if not df.empty else [
        "file_name", "table_name", "total_records",
        "inserted_records", "failed_records", "upload_date"
    ]

    tree = ttk.Treeview(
        container,
        columns=cols,
        show="headings"
    )

    # ---------- SCROLLBARS ----------
    vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)

    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    # ---------- GRID LAYOUT (IMPORTANT) ----------
    container.rowconfigure(0, weight=1)
    container.columnconfigure(0, weight=1)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")

    # ---------- HEADERS ----------
    for col in cols:
        tree.heading(col, text=col.replace("_", " ").title())
        tree.column(col, width=140, anchor="center")

    # ---------- DATA ----------
    if df.empty:
        tree.insert("", "end", values=["No data available"] + [""] * (len(cols) - 1))
    else:
        for _, row in df.iterrows():
            tree.insert("","end",values=[str(v) if v is not None else "" for v in row.tolist()]
)
    btn_frame = ttk.Frame(win)
    btn_frame.pack(pady=10)
    tk.Button(
        btn_frame, text="Export CSV", width=15,
        command=lambda: export_report(df, "csv")
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame, text="Export Excel", width=15,
        command=lambda: export_report(df, "xlsx")
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame, text="Export TXT", width=15,
        command=lambda: export_report(df, "txt")
    ).pack(side="left", padx=10)
