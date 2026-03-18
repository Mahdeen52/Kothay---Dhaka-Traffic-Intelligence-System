from routes import all_routes
from datetime import datetime, timedelta
import pandas as pd
import numpy as np


timestamps = pd.date_range(start=datetime.now()-timedelta(days=30),end=datetime.now(),freq='h')
    
rows=[]

for timestamp in timestamps:
    for route in all_routes:
        nowtime= timestamp.hour
        base = 30
        if nowtime in [8,9,10,16,17,18,19] : rush = 20
        else : rush = 0
        if nowtime in [0,1,2,3,4,5,6] : night=-10
        else : night= 0
        noise = np.random.normal(0,4)
        sum = base+rush+night+noise
        row = {
        'timestamp'     : timestamp ,
        'origin'        : route['origin'],
        'destination'   : route['destination'],
        'travel_time'   : sum,
        'traffic_delay' : np.random.normal(0,10),
        'origin_lat'    : route['origin_lat'],
        'origin_lon'    : route['origin_lon'],
        'dest_lat'      : route['dest_lat'],
        'dest_lon'      : route['dest_lon'],
        'distance_km'   : route['distance_km'],
        'is_simulated'  : True
        }
        
        rows.append(row) 
        
df = pd.DataFrame(rows)
df.to_csv('e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/data/simulated_data.csv', index=False)
print(f'Generated {len(df)} rows')
        

