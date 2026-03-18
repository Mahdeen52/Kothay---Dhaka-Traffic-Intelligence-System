from routes import all_routes
import requests
import time
import numpy as np
import pandas as pd
from dotenv import load_dotenv
import os
from datetime import datetime
from time import sleep
print(os.getcwd())

load_dotenv()
API_KEY = os.getenv('TOMTOM_API_KEY')
CSV_PATH = 'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/data/raw_data.csv'
MIN_DAYS    = 7
BASE_URL    = 'https://api.tomtom.com/routing/1/calculateRoute'

def get_time_period():
    hour = datetime.now().hour
    if hour in [8,9,10,16,17,18,19] :
        return 'peak'
    elif hour in [0,1,2,3,4,5,6]:
        return 'night'
    else : return 'normal'
    
def get_sleep_time(result) :
     if result == 'peak' : return 900
     elif result =='night' : return 3600 
     else : return 3600  

def call_api(route) :
    try:
        url = f"{BASE_URL}/{route['origin_lat']},{route['origin_lon']}:{route['dest_lat']},{route['dest_lon']}/json"
        params = {
            'traffic' : 'true',
            'key' :  API_KEY
        }
        response = requests.get(url, params=params)
        data = response.json()
        travel_time   = data['routes'][0]['summary']['travelTimeInSeconds'] / 60
        traffic_delay = data['routes'][0]['summary']['trafficDelayInSeconds'] / 60
        return round(travel_time, 2), round(traffic_delay, 2)

    except:
        return None, None
    
def get_simulated_data(route):
    distance = route['distance_km']
    base = (distance / 20 ) * 60
    status = get_time_period()
    if status == 'peak' : rush = 20
    else : rush = 0
    if status =='night' : night = -10
    else : night = 0
    noise = np.random.normal(0,4)
    return round(base+rush+night+noise,2),0.0
    
    
def save_to_csv(row) :
    df = pd.DataFrame([row])
    df.to_csv(CSV_PATH,mode='a',header= not os.path.exists(CSV_PATH), index=False) #if file exists no need of header, just boshao
    return 

while True:
    for route in all_routes:
        is_simulated = False
        travel_time, traffic_delay = call_api(route)
        if travel_time is None : 
            travel_time, traffic_delay = get_simulated_data(route)
            print("Ekhan theke nicche")
            is_simulated = True
        row = {
        'timestamp'     : datetime.now(),
        'origin'        : route['origin'],
        'destination'   : route['destination'],
        'travel_time'   : travel_time,
        'traffic_delay' : traffic_delay,
        'origin_lat'    : route['origin_lat'],
        'origin_lon'    : route['origin_lon'],
        'dest_lat'      : route['dest_lat'],
        'dest_lon'      : route['dest_lon'],
        'distance_km'   : route['distance_km'],
        'is_simulated'  : is_simulated
        }
        print(f"Saved: {route['origin']} → {route['destination']}: {travel_time} min")
        save_to_csv(row)
    status = get_time_period()
    sleep(get_sleep_time(status)) 
        