# Weather Data Collector

A beginner-friendly Python desktop application for collecting, storing, and visualizing live weather data using the free **Open-Meteo API** (no API key required). Built as a simple Data Engineering portfolio project demonstrating API extraction, Pandas data processing, CSV persistence, and Matplotlib visualization.

---

## Features

- **City Search & Geocoding**: Enter any city name to look up its latitude and longitude via the Open-Meteo Geocoding API.
- **Live Weather Retrieval**: Fetches current temperature (°C), relative humidity (%), wind speed (km/h), and weather condition.
- **CSV Storage with Pandas**: Saves collected records cleanly to `data/weather_data.csv` with timestamps.
- **Interactive Records Table**: View all saved weather records directly inside the Tkinter GUI.
- **Refresh, Open & Export**: Refresh the current city's weather, open the CSV file in your default viewer, or export records to a custom CSV path.
- **Temperature Chart**: Visualize recorded temperatures across cities with a Matplotlib bar chart.
- **Sample Data Mode**: Includes a one-click **Load Sample** button (clearly labeled `(Sample)`) for offline testing and portfolio screenshots.
- **Error Handling**: Displays clear messages for empty input, unknown cities, timeouts, and internet connection issues.

---

## Technologies Used

- **Python 3**
- **Tkinter / ttk** — Desktop GUI
- **Requests** — Open-Meteo REST API requests
- **Pandas** — Reading, appending, and exporting CSV records
- **Matplotlib** — Temperature bar chart visualization
- **Open-Meteo API** — Free Geocoding & Weather Forecast APIs

---

## Project Structure

```text
Weather_Data_Collector/
│
├── main.py                # Tkinter GUI and Matplotlib chart
├── weather_api.py         # Open-Meteo Geocoding & Weather API functions
├── data_processor.py      # Pandas CSV loading, saving, exporting, and sample data
├── data/
│   └── weather_data.csv   # Stored weather records
├── screenshots/           # Portfolio screenshots folder
├── requirements.txt       # Project dependencies
├── README.md              # Project documentation
└── .gitignore             # Python git ignore rules
```

---

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/Weather_Data_Collector.git
   cd Weather_Data_Collector
   ```

2. **Create and activate a virtual environment (recommended)**
   ```bash
   python -m venv .venv
   ```
   On Windows (PowerShell):
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   On Windows (Command Prompt):
   ```cmd
   .venv\Scripts\activate.bat
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

Start the desktop application with:

```bash
python main.py
```

### Quick Workflow
1. Type a city name (for example, `London` or `Tokyo`) and click **Fetch Weather** (or press `Enter`).
2. Review the current weather metrics in the **Current Weather Information** card.
3. Click **Save to CSV** to append the record to `data/weather_data.csv` and update the table.
4. Click **Refresh** to fetch updated weather data for the active city.
5. Click **Show Chart** to view the Matplotlib temperature chart.
6. Use **Open CSV** or **Export CSV** to inspect or save the dataset elsewhere.

---

## Example Output

Sample CSV structure stored in `data/weather_data.csv`:

```csv
city,temperature,humidity,wind_speed,weather_condition,timestamp
"London, GB",14.2,72,15.6,Partly cloudy,2026-11-26 14:30:12
"Tokyo, JP",17.5,54,11.2,Clear sky,2026-11-26 14:31:05
"Cairo, EG",24.3,42,14.0,Clear sky,2026-11-26 14:32:18
```

---

## Screenshots

Save your captured screenshots inside the `screenshots/` folder using the filenames below:

1. **Main Application with Weather Information**  
   ![Main Weather Info](screenshots/01_main_weather_info.png)

2. **Application Showing Collected Records**  
   ![Collected Records](screenshots/02_collected_records.png)

3. **Temperature Chart**  
   ![Temperature Chart](screenshots/03_temperature_chart.png)

4. **Project Folder Structure**  
   ![Project Structure](screenshots/04_project_structure.png)

### How to Capture Screenshots (Windows)
1. Run `python main.py`.
2. Fetch a real city (e.g., `London`) so the weather card is populated, then capture the window using `Win + Shift + S` and save as `screenshots/01_main_weather_info.png`.
3. Save several cities (or click **Load Sample**) so the table has multiple rows, then capture and save as `screenshots/02_collected_records.png`.
4. Click **Show Chart**, resize cleanly if desired, and capture as `screenshots/03_temperature_chart.png`.
5. Take a screenshot of the project directory in VS Code or File Explorer and save as `screenshots/04_project_structure.png`.

---

## Future Improvements

- Add 5-day forecast visualization alongside current weather.
- Support temperature unit toggle (°C / °F).
- Add a clear/delete selected record button in the table.
- Schedule automatic periodic weather collection.
