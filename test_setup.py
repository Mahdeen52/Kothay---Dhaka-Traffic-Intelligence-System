from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv('TOMTOM_API_KEY')

if api_key:
    print("Successfully got")
    print('First 8 characters:', api_key[:8], '...') 
    
else :
    print("API KEY NOT FOUND")
    
import requests
url = "https://api.tomtom.com/routing/1/calculateRoute/23.7276,90.3889:23.8759,90.3795/json"
params = {
    'traffic' : 'true',
    'key' : api_key
}

response = requests.get(url, params=params)
data  = response.json()
print('Status code:', response.status_code)
print(data['routes'][0]['summary']['travelTimeInSeconds'])
print(data['routes'][0]['summary']['trafficDelayInSeconds'])
