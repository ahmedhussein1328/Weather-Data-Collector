import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

from data_processor import (
    add_sample_records,
    export_records,
    load_records,
    open_csv_file,
    save_record,
)
from weather_api import fetch_current_weather

# Color palette
NAVY_BG = "#0F172A"
NAVY_SECONDARY = "#1E293B"
CARD_BG = "#FFFFFF"
TILE_BG = "#F8FAFC"
BORDER_COLOR = "#E2E8F0"
BLUE_ACCENT = "#2563EB"
BLUE_HOVER = "#1D4ED8"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"
TEXT_LIGHT = "#F8FAFC"
BTN_NEUTRAL_BG = "#E2E8F0"
BTN_NEUTRAL_HOVER = "#CBD5E1"

FONT_FAMILY = "Segoe UI"


def create_app():
    """Build and launch the Weather Data Collector desktop application."""
    root = tk.Tk()
    root.title("Weather Data Collector")
    root.geometry("920x700")
    root.minsize(820, 620)
    root.configure(bg=NAVY_BG)

    state = {
        "current_weather": None,
        "last_city": "",
    }

    city_var = tk.StringVar()
    status_var = tk.StringVar(value="Ready. Enter a city name to fetch current weather data.")

    weather_vars = {
        "city": tk.StringVar(value="--"),
        "temperature": tk.StringVar(value="-- °C"),
        "humidity": tk.StringVar(value="-- %"),
        "wind_speed": tk.StringVar(value="-- km/h"),
        "weather_condition": tk.StringVar(value="--"),
    }

    def set_status(message):
        status_var.set(message)
        root.update_idletasks()

    def display_weather(record):
        weather_vars["city"].set(record["city"])
        weather_vars["temperature"].set(f"{record['temperature']} °C")
        weather_vars["humidity"].set(f"{record['humidity']} %")
        weather_vars["wind_speed"].set(f"{record['wind_speed']} km/h")
        weather_vars["weather_condition"].set(record["weather_condition"])

    def refresh_table():
        for item in records_tree.get_children():
            records_tree.delete(item)

        try:
            df = load_records()
        except Exception as exc:
            messagebox.showerror("Data Error", f"Could not load CSV records:\n{exc}")
            set_status("Failed to load CSV records.")
            return

        for idx, row in df.iloc[::-1].iterrows():
            tag = "even" if idx % 2 == 0 else "odd"
            records_tree.insert(
                "",
                "end",
                values=(
                    row["city"],
                    row["temperature"],
                    row["humidity"],
                    row["wind_speed"],
                    row["weather_condition"],
                    row["timestamp"],
                ),
                tags=(tag,),
            )

    def handle_fetch(city_name=None):
        query = (city_name if city_name is not None else city_var.get()).strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a city name.")
            set_status("Please enter a city name.")
            return

        set_status(f"Fetching weather data for '{query}'...")
        root.config(cursor="wait")
        try:
            weather_data = fetch_current_weather(query)
        except Exception as exc:
            messagebox.showerror("Weather Fetch Error", str(exc))
            set_status(f"Error: {exc}")
            return
        finally:
            root.config(cursor="")

        state["current_weather"] = weather_data
        state["last_city"] = query
        display_weather(weather_data)
        set_status(
            f"Loaded live weather for {weather_data['city']} at {weather_data['timestamp']}."
        )

    def handle_refresh():
        target = city_var.get().strip() or state["last_city"]
        if not target:
            messagebox.showinfo(
                "Nothing to Refresh",
                "Enter a city name or fetch weather data first.",
            )
            return
        city_var.set(target)
        handle_fetch(target)

    def handle_save():
        record = state["current_weather"]
        if not record:
            messagebox.showwarning(
                "No Data to Save",
                "Please fetch weather data for a city before saving.",
            )
            return

        try:
            save_record(record)
            refresh_table()
            set_status(f"Saved {record['city']} record to data/weather_data.csv.")
        except Exception as exc:
            messagebox.showerror("Save Error", f"Could not save record:\n{exc}")
            set_status(f"Error saving record: {exc}")

    def handle_open_csv():
        try:
            open_csv_file()
            set_status("Opened data/weather_data.csv.")
        except Exception as exc:
            messagebox.showerror("Open File Error", f"Could not open CSV file:\n{exc}")
            set_status(f"Error opening CSV file: {exc}")

    def handle_export_csv():
        destination = filedialog.asksaveasfilename(
            title="Export Weather Records",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile="weather_data_export.csv",
        )
        if not destination:
            return

        try:
            export_records(destination)
            set_status(f"Exported records to {destination}.")
            messagebox.showinfo("Export Complete", f"Records exported to:\n{destination}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"Could not export CSV:\n{exc}")
            set_status(f"Error exporting CSV: {exc}")

    def handle_load_sample():
        try:
            add_sample_records()
            refresh_table()
            set_status("Loaded sample records (labeled '(Sample)') into data/weather_data.csv.")
        except Exception as exc:
            messagebox.showerror("Sample Data Error", f"Could not load sample records:\n{exc}")
            set_status(f"Error loading sample records: {exc}")

    def handle_show_chart():
        try:
            df = load_records()
        except Exception as exc:
            messagebox.showerror("Chart Error", f"Could not read weather data:\n{exc}")
            return

        if df.empty:
            messagebox.showinfo(
                "No Records Found",
                "Save at least one weather record (or load sample data) to display a chart.",
            )
            set_status("No records available to chart.")
            return

        chart_df = df.tail(12).copy()
        labels = [
            f"{row['city']}\n({str(row['timestamp'])[11:16]})"
            for _, row in chart_df.iterrows()
        ]
        temperatures = chart_df["temperature"].astype(float).tolist()

        plt.figure(figsize=(9, 5), facecolor=CARD_BG)
        bars = plt.bar(labels, temperatures, color=BLUE_ACCENT, width=0.55, edgecolor=NAVY_BG)
        plt.title("Recorded City Temperatures (°C)", fontsize=14, fontweight="bold", color=NAVY_BG, pad=14)
        plt.xlabel("City (Time)", fontsize=10, color=TEXT_DARK, labelpad=8)
        plt.ylabel("Temperature (°C)", fontsize=10, color=TEXT_DARK)
        plt.grid(axis="y", linestyle="--", alpha=0.45)
        plt.xticks(rotation=25, ha="right", fontsize=9)

        for bar in bars:
            height = bar.get_height()
            offset = 0.4 if height >= 0 else -1.2
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height + offset,
                f"{height:.1f}°C",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color=NAVY_BG,
                fontweight="bold",
            )

        plt.tight_layout()
        set_status("Displayed temperature chart.")
        plt.show()

    def make_button(parent, text, command, primary=False):
        bg = BLUE_ACCENT if primary else BTN_NEUTRAL_BG
        fg = TEXT_LIGHT if primary else TEXT_DARK
        hover_bg = BLUE_HOVER if primary else BTN_NEUTRAL_HOVER
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            font=(FONT_FAMILY, 9, "bold"),
            relief="flat",
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.config(bg=hover_bg))
        btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
        return btn

    # Main container
    container = tk.Frame(root, bg=NAVY_BG, padx=24, pady=18)
    container.pack(fill="both", expand=True)

    # Header
    header = tk.Frame(container, bg=NAVY_BG)
    header.pack(fill="x", pady=(0, 14))
    tk.Label(
        header,
        text="Weather Data Collector",
        bg=NAVY_BG,
        fg=TEXT_LIGHT,
        font=(FONT_FAMILY, 20, "bold"),
    ).pack(anchor="w")
    tk.Label(
        header,
        text="Fetch live Open-Meteo weather data, store records in CSV, and visualize temperatures",
        bg=NAVY_BG,
        fg="#94A3B8",
        font=(FONT_FAMILY, 10),
    ).pack(anchor="w", pady=(2, 0))

    # Search Card
    search_card = tk.Frame(
        container,
        bg=CARD_BG,
        padx=18,
        pady=14,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
    )
    search_card.pack(fill="x", pady=(0, 14))

    tk.Label(
        search_card,
        text="City Name",
        bg=CARD_BG,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 10, "bold"),
    ).pack(side="left", padx=(0, 10))

    city_entry = tk.Entry(
        search_card,
        textvariable=city_var,
        font=(FONT_FAMILY, 11),
        bg=TILE_BG,
        fg=TEXT_DARK,
        relief="solid",
        bd=1,
        width=28,
    )
    city_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 10))
    city_entry.bind("<Return>", lambda _e: handle_fetch())
    city_entry.focus()

    make_button(search_card, "Fetch Weather", handle_fetch, primary=True).pack(
        side="left", padx=(0, 8)
    )
    make_button(search_card, "Refresh", handle_refresh, primary=False).pack(side="left")

    # Current Weather Card
    weather_card = tk.Frame(
        container,
        bg=CARD_BG,
        padx=18,
        pady=16,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
    )
    weather_card.pack(fill="x", pady=(0, 14))

    weather_header = tk.Frame(weather_card, bg=CARD_BG)
    weather_header.pack(fill="x", pady=(0, 12))
    tk.Label(
        weather_header,
        text="Current Weather Information",
        bg=CARD_BG,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 12, "bold"),
    ).pack(side="left")
    make_button(weather_header, "Save to CSV", handle_save, primary=True).pack(side="right")

    metrics_grid = tk.Frame(weather_card, bg=CARD_BG)
    metrics_grid.pack(fill="x")

    metric_specs = [
        ("City", weather_vars["city"]),
        ("Temperature", weather_vars["temperature"]),
        ("Humidity", weather_vars["humidity"]),
        ("Wind Speed", weather_vars["wind_speed"]),
        ("Condition", weather_vars["weather_condition"]),
    ]

    for col_idx, (label_text, var) in enumerate(metric_specs):
        metrics_grid.columnconfigure(col_idx, weight=1, uniform="metric")
        tile = tk.Frame(
            metrics_grid,
            bg=TILE_BG,
            padx=12,
            pady=10,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        tile.grid(row=0, column=col_idx, sticky="nsew", padx=(0 if col_idx == 0 else 8, 0))
        tk.Label(
            tile,
            text=label_text,
            bg=TILE_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            tile,
            textvariable=var,
            bg=TILE_BG,
            fg=TEXT_DARK,
            font=(FONT_FAMILY, 12, "bold"),
            wraplength=150,
            justify="left",
        ).pack(anchor="w", pady=(4, 0))

    # Collected Records Card
    records_card = tk.Frame(
        container,
        bg=CARD_BG,
        padx=18,
        pady=16,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
    )
    records_card.pack(fill="both", expand=True)

    records_header = tk.Frame(records_card, bg=CARD_BG)
    records_header.pack(fill="x", pady=(0, 12))

    tk.Label(
        records_header,
        text="Collected Weather Records",
        bg=CARD_BG,
        fg=TEXT_DARK,
        font=(FONT_FAMILY, 12, "bold"),
    ).pack(side="left")

    actions_frame = tk.Frame(records_header, bg=CARD_BG)
    actions_frame.pack(side="right")
    make_button(actions_frame, "Load Sample", handle_load_sample, primary=False).pack(
        side="left", padx=(0, 8)
    )
    make_button(actions_frame, "Open CSV", handle_open_csv, primary=False).pack(
        side="left", padx=(0, 8)
    )
    make_button(actions_frame, "Export CSV", handle_export_csv, primary=False).pack(
        side="left", padx=(0, 8)
    )
    make_button(actions_frame, "Show Chart", handle_show_chart, primary=True).pack(side="left")

    # Treeview styling
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Weather.Treeview",
        background=CARD_BG,
        foreground=TEXT_DARK,
        fieldbackground=CARD_BG,
        rowheight=28,
        font=(FONT_FAMILY, 9),
        borderwidth=0,
    )
    style.configure(
        "Weather.Treeview.Heading",
        background=NAVY_SECONDARY,
        foreground=TEXT_LIGHT,
        font=(FONT_FAMILY, 9, "bold"),
        padding=(8, 6),
        relief="flat",
    )
    style.map(
        "Weather.Treeview",
        background=[("selected", BLUE_ACCENT)],
        foreground=[("selected", TEXT_LIGHT)],
    )

    table_frame = tk.Frame(records_card, bg=CARD_BG)
    table_frame.pack(fill="both", expand=True)

    columns = ("city", "temperature", "humidity", "wind_speed", "weather_condition", "timestamp")
    records_tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Weather.Treeview",
    )

    headings = {
        "city": ("City", 170, "w"),
        "temperature": ("Temp (°C)", 85, "center"),
        "humidity": ("Humidity (%)", 95, "center"),
        "wind_speed": ("Wind (km/h)", 95, "center"),
        "weather_condition": ("Condition", 150, "w"),
        "timestamp": ("Timestamp", 150, "center"),
    }

    for col, (title, width, anchor) in headings.items():
        records_tree.heading(col, text=title)
        records_tree.column(col, width=width, anchor=anchor)

    records_tree.tag_configure("even", background=CARD_BG)
    records_tree.tag_configure("odd", background=TILE_BG)

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=records_tree.yview)
    records_tree.configure(yscrollcommand=scrollbar.set)

    records_tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Status bar
    status_bar = tk.Frame(root, bg=NAVY_SECONDARY, padx=24, pady=7)
    status_bar.pack(fill="x", side="bottom")
    tk.Label(
        status_bar,
        textvariable=status_var,
        bg=NAVY_SECONDARY,
        fg="#CBD5E1",
        font=(FONT_FAMILY, 9),
        anchor="w",
    ).pack(fill="x")

    refresh_table()
    root.mainloop()


if __name__ == "__main__":
    create_app()
