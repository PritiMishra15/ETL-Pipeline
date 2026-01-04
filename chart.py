import tkinter as tk
from tkinter import messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from db import get_connection


def open_chart_window():
    conn = get_connection()

    query = """
        SELECT
            upload_date,
            table_name,
            inserted_records
        FROM etl_log
        ORDER BY upload_date
    """

    df = pd.read_sql(query, conn)
    conn.close()

    if df.empty:
        messagebox.showinfo("No Data", "No ETL data available")
        return

    # Convert datetime → date only
    df["upload_date"] = pd.to_datetime(df["upload_date"], errors="coerce")
    df = df.dropna(subset=["upload_date"])
    df["upload_date"] = df["upload_date"].dt.strftime("%Y-%m-%d")

    # Assign one color per table
    tables = df["table_name"].unique()
    colors = plt.cm.tab10(range(len(tables)))
    color_map = dict(zip(tables, colors))

    # Prepare colors list per row
    bar_colors = df["table_name"].map(color_map)

    # Tkinter window
    win = tk.Toplevel()
    win.title("ETL Inserted Records Chart")
    win.geometry("1000x500")

    fig = plt.Figure(figsize=(10, 4))
    ax = fig.add_subplot(111)

    # Plot bars (NO grouping)
    ax.bar(
        range(len(df)),
        df["inserted_records"],
        color=bar_colors,
        width=0.1
    )

    # X-axis labels → DATE ONLY
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df["upload_date"], rotation=45)

    ax.set_title("Inserted Records per ETL Run")
    ax.set_xlabel("Upload Date")
    ax.set_ylabel("Inserted Records")

    # Legend (one color per table)
    legend_handles = [
        plt.Rectangle((0, 0), 1, 1, color=color_map[t])
        for t in tables
    ]
    ax.legend(legend_handles, tables, title="Table Name")

    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
