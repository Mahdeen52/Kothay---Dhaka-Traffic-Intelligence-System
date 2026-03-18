Kothay — Dhaka Traffic Intelligence System

"Kothay" (কোথায়) means "Where?" in Bengali — the first question every Dhaka commuter asks.


Problem
Dhaka ranks among the world's most congested cities, costing commuters an estimated 5 million work hours daily in lost productivity. Existing tools like Google Maps only show current conditions — they cannot tell you whether traffic will be better or worse in the next few hours.
Kothay solves this by combining real-time TomTom traffic data with machine learning forecasting models (Prophet + ARIMA) to predict travel times across 20 major Dhaka bus routes — up to 24 hours ahead.

Target Users
UserNeedDaily commutersKnow when to leave to avoid peak congestionRickshaw & ride-share driversIdentify which routes are clear right now to maximize earningsLogistics companiesPlan delivery windows based on multi-hour forecastsForeigners in DhakaNavigate an unfamiliar city with simple visual guidance

What It Does

Collects real-time traffic data from TomTom API every 15-60 minutes across 40 route pairs (20 routes × 2 directions)
Stores data in a structured CSV with timestamps, travel times, and coordinates
Trains both Prophet and ARIMA models per route and automatically selects the best performer based on MAE
Predicts travel time for the next 24 hours for any selected route
Displays results on an interactive Streamlit dashboard with a Folium map


Project Architecture
User opens Kothay app
        ↓
Streamlit Dashboard (app.py)
        ↓
Loads best_models.json → finds best model per route
        ↓
Loads .pkl model file → Prophet or ARIMA
        ↓
Predicts next 24 hours of travel time
        ↓
Displays prediction + Folium map
        
Background (running 24/7):
collect_data.py → TomTom API → raw_data.csv
retrain.py → trains 80 models → saves .pkl files

📁 Project Structure
Dhaka_Traffic_Insights/
│
├── data/
│   ├── raw_data.csv          # Real TomTom API data (grows daily)
│   └── simulated_data.csv    # 28,840 rows cold-start data (30 days)
│
├── models/
│   ├── prophet_azimpur_uttara.pkl
│   ├── arima_azimpur_uttara.pkl
│   └── ... (80 .pkl files total — 40 Prophet + 40 ARIMA)
│   └── best_models.json      # Maps each route to its best model
│
├── notebooks/
│   ├── 01_eda.ipynb          # Exploratory Data Analysis
│   ├── 02_prophet.ipynb      # Prophet model exploration
│   ├── 03_arima.ipynb        # ARIMA model exploration
│   └── 04_ensemble.ipynb     # Model comparison & selection
│
├── routes.py                 # 20 DHUTS bus routes × 2 directions = 40 pairs
├── collect_data.py           # TomTom API data collection (runs continuously)
├── generate_simulation.py    # Generates cold-start simulated data
├── retrain.py                # Trains & evaluates all 80 models daily
├── app.py                    # Streamlit dashboard
├── requirements.txt
└── README.md

🚌 Routes Coverage
Based on DHUTS (Dhaka Urban Transport Network Development Study) — 20 real Dhaka bus routes covering all major zones:
#RouteDistance1Azimpur → Uttara20.6 km2Gulistan → Abdullahpur21.0 km3Gulistan → Mirpur-1214.0 km4Jatrabari → Mirpur-1217.0 km5Motijheel → Mohammadpur10.1 km6Motijheel → Gabtoli13.0 km7Motijheel → Mirpur-1420.2 km8Saidabad → Abdullahpur21.0 km9Saidabad → Gabtoli13.9 km10Sadarghat → Abdullahpur22.5 km11Fulbaria → Mirpur Zoo15.0 km12Postogola → Mirpur Duaripara21.3 km13Motijheel → Balurghat15.0 km14Mohammadpur → Khilgaon15.5 km15Mohammadpur → Dhupkhola20.6 km16Azimpur → Kuril20.6 km17Azimpur → Abdullahpur20.6 km18Kamalapur → Mirpur Zoo15.0 km19Dhanmondi → Banani13.0 km20Gabtoli → Khilgaon21.2 km
Each route is monitored in both directions = 40 total route pairs.

Data Collection Strategy
API: TomTom Routing API (2,500 free calls/day — no credit card required)
Smart Schedule:
Time BlockFrequency Reason8-10am, 4-7pm (Peak) Every 15 mins High traffic variability 6-8am, 10am-4pm, 7pm-12am (Normal)Every 60 mins Moderate variability12am-6am (Night)Every 60 minsLow, predictable traffic
Daily API usage: ~1,800 calls/day (well within 2,500 free limit)
Cold Start Solution: The app ships with 28,840 rows of simulated historical data (30 days × 24 hours × 40 routes) generated using realistic Dhaka traffic patterns. Once 7+ days of real data accumulates, the system automatically switches to real data.

Modeling Approach
Model Selection Per Route
Instead of using a fixed ensemble, Kothay trains both Prophet and ARIMA on each route independently and selects the best performer based on MAE (Mean Absolute Error).
Results on simulated data:

ARIMA wins on 37/40 routes
Prophet wins on 3/40 routes

This per-route selection is stored in best_models.json and updated daily when retrain.py runs.
Why Not Ensemble?
After evaluation, ARIMA with seasonal parameters (1,0,1)(1,0,1,24) — tuned using auto_arima — outperformed Prophet on 92.5% of routes. Ensembling would dilute ARIMA's stronger predictions by mixing in Prophet's weaker ones. Per-route model selection gives better accuracy than any fixed-weight ensemble.
Model Details
Prophet:

daily_seasonality=True
weekly_seasonality=True
Handles holidays and special events natively

ARIMA:

Parameters: order=(1,0,1), seasonal_order=(1,0,1,24)
Tuned using auto_arima on Azimpur→Uttara route
m=24 captures daily seasonality (hourly data)


🛠️ Tech Stack
CategoryTechnologyData CollectionTomTom Routing API, requestsData Processingpandas, numpyTime SeriesProphet (Facebook), pmdarima (ARIMA)MappingFolium, GeoPandasDashboardStreamlit, streamlit-foliumModel PersistencejoblibEnvironmentpython-dotenvEvaluationscikit-learn (MAE, RMSE)

⚙️ How to Run
1. Clone the repository
bashgit clone https://github.com/Mahdeen52/Kothay---Dhaka-Traffic-Intelligence-System
cd dhaka-traffic-intelligence
2. Install dependencies
bashpip install -r requirements.txt
3. Set up your TomTom API key
Create a .env file in the project root:
TOMTOM_API_KEY=your_api_key_here
Get a free key (no credit card) at developer.tomtom.com
4. Generate simulated data (cold start)
bashpython generate_simulation.py
5. Train all models
bashpython retrain.py
6. Launch the dashboard
bashstreamlit run app.py
7. Start data collection (optional — runs continuously)
bashpython collect_data.py

🔄 Automated Pipeline
Daily Schedule:
├── collect_data.py    → runs 24/7, collects every 15-60 mins
└── retrain.py         → runs once daily, retrains all 80 models
                         updates best_models.json automatically
After 7 days of real data collection, the system automatically switches from simulated to real data for model training.

📈 Future Improvements

 Add Bangladesh public holidays to Prophet model
 Integrate OpenWeatherMap API for rainfall as a feature
 Deploy on Streamlit Cloud for public access
 Add 24-hour forecast chart visualization
 Add congestion heatmap layer to Folium map
 Expand to 54 routes (within free API limit)
 Add VIP movement alerts

👤 Author
Mahdeen Mannaf
Targeting Data Science, ML, and Full Stack AI Engineering roles

📄 Data Sources

Route data: DHUTS (Dhaka Urban Transport Network Development Study)
Real-time traffic: TomTom Routing API
Map tiles: OpenStreetMap via Folium


Built with love for Dhaka — the city that never stops moving