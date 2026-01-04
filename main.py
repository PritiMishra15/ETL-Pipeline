import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from etl import etl_process
from report import open_report_window
from chart import open_chart_window

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("ETL Pipeline")
root.geometry("900x500")
root.configure(bg="#1e1e2e")

# ---------------- ICON BAR ----------------
top_frame = tk.Frame(root, bg="#1e1e2e")
top_frame.pack(fill="x", pady=5)

def load_icon(path):
    try:
        return ImageTk.PhotoImage(Image.open(path).resize((24, 24)))
    except:
        return None

report_icon = load_icon("assets/report.png")
chart_icon = load_icon("assets/chart.png")
exit_icon = load_icon("assets/exit.png")

btn_exit = tk.Button(top_frame, image=exit_icon, bg="#1e1e2e", bd=0, command=root.destroy)
btn_exit.image = exit_icon

btn_chart = tk.Button(top_frame, image=chart_icon, bg="#1e1e2e", bd=0, command=open_chart_window)
btn_chart.image = chart_icon

btn_report = tk.Button(top_frame, image=report_icon, bg="#1e1e2e", bd=0, command=open_report_window)
btn_report.image = report_icon

# pack order matters
btn_exit.pack(side="right", padx=8)
btn_chart.pack(side="right", padx=8)
btn_report.pack(side="right", padx=8)
# ---------------- TITLE ----------------
tk.Label(
    root,
    text="ETL PIPELINE DASHBOARD",
    font=("Segoe UI", 18, "bold"),
    fg="white",
    bg="#1e1e2e"
).pack(pady=20)

# ---------------- CSV UPLOAD BUTTONS ----------------
btn_frame = tk.Frame(root, bg="#1e1e2e")
btn_frame.pack(pady=30)

def upload_csv(table_name):
    file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if not file_path:
        return

    try:
        total, inserted, failed = etl_process(file_path, table_name)
        messagebox.showinfo(
            "Success",
            f"{table_name}\nTotal: {total}\nInserted: {inserted}\nFailed: {failed}"
        )
    except Exception as e:
        messagebox.showerror("Error", str(e))

for i in range(1, 5):
    tk.Button(
        btn_frame,
        text=f"Upload CSV → Table{i}",
        font=("Segoe UI", 11),
        width=22,
        command=lambda t=i: upload_csv(f"table{t}")
    ).grid(row=(i-1)//2, column=(i-1)%2, padx=15, pady=15)

root.mainloop()
