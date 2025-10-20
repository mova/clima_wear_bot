import requests
from keys import OPENWEATHERMAP_API_KEY

def get_weather(lat: float, lon: float) -> str:  
    """Get weather for a given location."""
    weather_url=f"https://api.openweathermap.org/data/3.0/onecall?lat={lat}&lon={lon}&appid={OPENWEATHERMAP_API_KEY}&exclude=current,minutely,hourly&units=metric"
    response = requests.get(weather_url)
    assert response.status_code == 200, f"Error fetching weather data: {response.text}"
    weather_data = response.json()

    return weather_data['daily'][0]['weather']
