import streamlit as st
import pandas as pd
import numpy as np
import json
import joblib
import folium
from streamlit_folium import st_folium
from prophet import Prophet
from pmdarima.arima import ARIMA
from datetime import datetime
from routes import all_routes

with open ('e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/models/best_models.json','r') as f:
    best_models = json.load(f)

origins = set()
for route in all_routes:
    origins.add(route['origin'])
    
origins = sorted(origins)
selected_origin = st.sidebar.selectbox('From',origins)

destination = set()
for route in all_routes:
        if route['origin'] == selected_origin:
           destination.add(route['destination'])
destination = sorted(destination)
selected_destination = st.sidebar.selectbox('To',destination)
st.title('Welcome to Kothay, a Dhaka based traffic info application')
submit = st.sidebar.button('Get Traffic Update')

routeName = selected_origin + ' to ' + selected_destination
fileName = routeName.lower().replace(' to ', '_')

current_prediction = None

if submit :
    model_type = best_models[fileName]
    model = joblib.load(f'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/models/{model_type}_{fileName}.pkl')
    if model_type == 'arima' :
        predictions = model.predict(n_periods=24)
        current_prediction = predictions[0]
    else :
        future = model.make_future_dataframe(periods=24, freq='h')
        forecast = model.predict(future)
        current_prediction = forecast['yhat'].tail(24).values[0]
        
if current_prediction is not None:
    st.metric('Predicted Travel Time', f'{round(current_prediction, 1)} min')
        
    