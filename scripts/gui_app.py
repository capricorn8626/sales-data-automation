"""Simple GUI for importing sales data and exporting reports."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from scripts import config
from scripts.logger_config import setup_logging


def launch_gui(default_csv: Path | None = None) -> None:
    setup_logging(config.LOGS_DIR, config.LOG_LEVEL)

    root = tk.Tk()
    root.title("Sales Data Automation")
    root.geometry("1600x900")

    csv_var = tk.StringVar(value=str(default_csv or config.DATA_DIR / "sales_dataset_10000.csv"))
    export_var = tk.StringVar(value=str(config.REPORT_PATH))
    report_var = tk.StringVar(value=str(config.REPORT_PATH))
    skip_db_var = tk.BooleanVar(value=False)
    skip_email_var = tk.BooleanVar(value=False)

    def browse_csv() -> None:
        path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if path:
            csv_var.set(path)

    def browse_export() -> None:
        path = filedialog.asksaveasfilename(
            title="Save report as",
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")],
        )
        if path:
            export_var.set(path)

    def browse_report() -> None:
        path = filedialog.askopenfilename(
            title="Select report file",
            filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")],
        )
        if path:
            report_var.set(path)

    def run_pipeline_clicked() -> None:
        file_path = Path(csv_var.get())
        export_path = Path(export_var.get()) if export_var.get().strip() else None
        try:
            from main import run_pipeline

            run_pipeline(
                file_path,
                export_path=export_path,
                skip_db=skip_db_var.get(),
                skip_email=skip_email_var.get(),
            )
            messagebox.showinfo("Success", "Pipeline completed successfully.")
        except Exception as exc:
            messagebox.showerror("Error", f"Pipeline failed: {exc}")

    def send_email_clicked() -> None:
        report_path = Path(report_var.get())
        try:
            from scripts.send_email import send_report_email

            send_report_email(report_path=report_path)
            messagebox.showinfo("Success", "Email sent successfully.")
        except Exception as exc:
            messagebox.showerror("Error", f"Email failed: {exc}")

    tk.Label(root, text="CSV File:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
    tk.Entry(root, textvariable=csv_var, width=55).grid(row=0, column=1, padx=10)
    tk.Button(root, text="Browse", command=browse_csv).grid(row=0, column=2, padx=10)

    tk.Label(root, text="Report Output:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
    tk.Entry(root, textvariable=export_var, width=55).grid(row=1, column=1, padx=10)
    tk.Button(root, text="Browse", command=browse_export).grid(row=1, column=2, padx=10)

    tk.Label(root, text="Email Report File:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
    tk.Entry(root, textvariable=report_var, width=55).grid(row=2, column=1, padx=10)
    tk.Button(root, text="Browse", command=browse_report).grid(row=2, column=2, padx=10)

    tk.Checkbutton(root, text="Skip DB", variable=skip_db_var).grid(
        row=3, column=1, sticky="w", padx=10, pady=4
    )
    tk.Checkbutton(root, text="Skip Email", variable=skip_email_var).grid(
        row=4, column=1, sticky="w", padx=10, pady=4
    )

    tk.Button(root, text="Run Pipeline", command=run_pipeline_clicked, width=20).grid(
        row=5, column=1, pady=20
    )
    tk.Button(root, text="Send Email", command=send_email_clicked, width=20).grid(
        row=5, column=2, pady=20
    )

    root.mainloop()
