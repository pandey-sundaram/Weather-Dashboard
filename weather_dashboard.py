# weather_dashboard.py
import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class WeatherDashboard:
    """Complete Weather Dashboard with OpenWeatherMap API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.current_url = "https://api.openweathermap.org/data/2.5/weather"
        self.forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
        self.history_file = "weather_history.json"
        self.load_history()
    
    def load_history(self):
        """Load search history from file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []
    
    def save_history(self):
        """Save search history to file"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history[-10:], f, indent=2)
        except:
            pass
    
    def get_weather(self, city: str) -> Dict:
        """Fetch current weather for any city"""
        params = {
            'q': city,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(self.current_url, params=params, timeout=10)
            
            if response.status_code == 404:
                return {'error': f"City '{city}' not found. Please check spelling."}
            elif response.status_code == 401:
                return {'error': "Invalid API key. Please check your key."}
            
            response.raise_for_status()
            data = response.json()
            
            weather_info = {
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp'], 1),
                'feels_like': round(data['main']['feels_like'], 1),
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': round(data['wind']['speed'], 1),
                'description': data['weather'][0]['description'],
                'icon': data['weather'][0]['icon'],
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Save to history
            self.history.append(weather_info)
            self.save_history()
            
            return weather_info
            
        except requests.exceptions.Timeout:
            return {'error': "Connection timeout. Check your internet."}
        except requests.exceptions.ConnectionError:
            return {'error': "No internet connection."}
        except Exception as e:
            return {'error': f"Error: {str(e)}"}
    
    def get_forecast(self, city: str) -> List[Dict]:
        """Get 5-day weather forecast"""
        params = {
            'q': city,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(self.forecast_url, params=params, timeout=10)
            
            if response.status_code != 200:
                return [{'error': f"Could not get forecast for '{city}'"}]
            
            data = response.json()
            forecast = []
            
            # Get one forecast per day (every 8th item = 24 hours)
            for i in range(0, min(40, len(data['list'])), 8):
                item = data['list'][i]
                forecast.append({
                    'date': item['dt_txt'],
                    'temperature': round(item['main']['temp'], 1),
                    'description': item['weather'][0]['description'],
                    'humidity': item['main']['humidity'],
                    'wind_speed': round(item['wind']['speed'], 1)
                })
            
            return forecast[:5]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def display_weather(self, weather: Dict):
        """Display weather in beautiful format"""
        if 'error' in weather:
            print(f"\n❌ {weather['error']}")
            return
        
        print("\n" + "="*55)
        print(f"🌍 {weather['city']}, {weather['country']}")
        print(f"🕒 {weather['timestamp']}")
        print("="*55)
        print(f"🌡️  Temperature: {weather['temperature']}°C")
        print(f"🤔 Feels like: {weather['feels_like']}°C")
        print(f"💧 Humidity: {weather['humidity']}%")
        print(f"📊 Pressure: {weather['pressure']} hPa")
        print(f"💨 Wind Speed: {weather['wind_speed']} m/s")
        print(f"☁️  Conditions: {weather['description'].upper()}")
        print("="*55)
    
    def display_forecast(self, forecast: List[Dict]):
        """Display 5-day forecast"""
        if not forecast:
            print("\n❌ No forecast data available")
            return
        
        if 'error' in forecast[0]:
            print(f"\n❌ {forecast[0]['error']}")
            return
        
        print("\n" + "📅 5-DAY FORECAST".center(55))
        print("="*55)
        
        for day in forecast:
            date_obj = datetime.strptime(day['date'], "%Y-%m-%d %H:%M:%S")
            date_str = date_obj.strftime("%A, %B %d")
            
            print(f"\n📆 {date_str}")
            print(f"   🌡️  {day['temperature']}°C")
            print(f"   ☁️  {day['description'].upper()}")
            print(f"   💧 Humidity: {day['humidity']}%")
            print(f"   💨 Wind: {day['wind_speed']} m/s")
            print("-"*40)
    
    def show_history(self):
        """Show search history"""
        if not self.history:
            print("\n📜 No search history yet")
            return
        
        print("\n" + "📜 RECENT SEARCHES".center(55))
        print("="*55)
        for i, entry in enumerate(self.history[-5:], 1):
            print(f"{i}. {entry['city']}, {entry['country']}")
            print(f"   🌡️  {entry['temperature']}°C - {entry['description']}")
            print(f"   📅 {entry['timestamp']}")
            print()

def main():
    """Main program"""
    YOUR_API_KEY = "657d7ece4179a5e387a5eb0315e475f6"
    
    print("\n" + "🌤️  WEATHER DASHBOARD 🌤️".center(55))
    print("="*55)
    print("Get real-time weather for any city in the world!")
    print("="*55)
    
    dashboard = WeatherDashboard(YOUR_API_KEY)
    
    while True:
        print("\n" + "📋 MENU".center(55))
        print("-"*55)
        print("1. 🌡️  Current Weather")
        print("2. 📅 5-Day Forecast")
        print("3. 📜 Search History")
        print("4. ❌ Exit")
        print("-"*55)
        
        choice = input("\n👉 Choose (1-4): ").strip()
        
        if choice == '1':
            city = input("\n🏙️  Enter city name: ").strip()
            if city:
                weather = dashboard.get_weather(city)
                dashboard.display_weather(weather)
                input("\nPress Enter to continue...")
            else:
                print("❌ Please enter a city name")
        
        elif choice == '2':
            city = input("\n🏙️  Enter city name: ").strip()
            if city:
                forecast = dashboard.get_forecast(city)
                dashboard.display_forecast(forecast)
                input("\nPress Enter to continue...")
            else:
                print("❌ Please enter a city name")
        
        elif choice == '3':
            dashboard.show_history()
            input("\nPress Enter to continue...")
        
        elif choice == '4':
            print("\n👋 Thank you for using Weather Dashboard!")
            print("⭐ Star this project on GitHub!")
            break
        
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
