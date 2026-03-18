from routes import all_routes
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from prophet import Prophet
from pmdarima.arima import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
CSV_PATH = 'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/data/raw_data.csv'


try:
    df = pd.read_csv(CSV_PATH, parse_dates=['timestamp'])
    if len(df['timestamp'].dt.date.unique()) >= 7 :
        pass
       
    else :
        df = pd.read_csv( 'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/data/simulated_data.csv')
        
except:
    df = pd.read_csv( 'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/data/simulated_data.csv')
    
best_models = {}
for route in all_routes:
   route_df = df[(df['origin'] == route['origin']) & (df['destination'] == route['destination'])]
   df_prophet = route_df.reset_index().rename( columns= {
       'timestamp' : 'ds',
       'travel_time' : 'y'
   })
   test = df_prophet[-24:]
   train = df_prophet[:-24]
   model = Prophet(weekly_seasonality=True, daily_seasonality=True)
   model.fit(train)
   future = model.make_future_dataframe(periods=24, freq='h')
   forecast = model.predict(future)
   prophet_actual = test['y'].values
   prophet_predicted = forecast['yhat'].tail(24).values
   prophet_mae = round(mean_absolute_error(prophet_actual, prophet_predicted), 2)
   
   origin = route['origin']
   destination = route['destination']
   routeName = route['origin'] + ' to ' + route['destination']
   fileName = routeName.lower().replace(' to ', '_')
   joblib.dump(model, f'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/models/prophet_{fileName}.pkl')
   
   #ArimaModel
   print(route_df.columns.tolist())
   print(route_df.shape)   
   route_df = route_df.set_index('timestamp')
   train = route_df['travel_time'][:-24]
   test = route_df['travel_time'][-24:]
   
   model = ARIMA(order=(1,0,1), seasonal_order=(1,0,1,24))
   model.fit(train)
   predictions = model.predict(n_periods=24)
   actual = test.values
   print(len(actual))
   print(len(predictions))
   mae = round(mean_absolute_error(actual,predictions),2)
   rmse = round(np.sqrt(mean_squared_error(actual,predictions)),2)
   
   if prophet_mae < mae:
    best_models[fileName] = 'prophet'
   else:
    best_models[fileName] = 'arima'
   
   fileName = routeName.lower().replace(' to ', '_')
   joblib.dump(model, f'e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/models/arima_{fileName}.pkl')
   
import json
with open('e:/Projects/BI/Jupyter/Dhaka_Traffic_Insights/models/best_models.json', 'w') as f:
    json.dump(best_models, f)
 
   
   

