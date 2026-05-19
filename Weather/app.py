from flask import Flask, render_template, request
import requests
app = Flask(__name__)

API_KEY = "6be6a9b475364eeb3702f634245490c4"  # ← paste your OpenWeatherMap API key here

@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    forecast = []
    error = None

    if request.method == "POST":
        city = request.form["city"]

        # Current Weather
        current_url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric"
        )
        current_response = requests.get(current_url)

        if current_response.status_code == 200:
            current_data = current_response.json()

            weather = {
                "city"        : current_data["name"],
                "country"     : current_data["sys"]["country"],
                "temp"        : round(current_data["main"]["temp"]),
                "feels_like"  : round(current_data["main"]["feels_like"]),
                "humidity"    : current_data["main"]["humidity"],
                "description" : current_data["weather"][0]["description"].title(),
                "icon"        : current_data["weather"][0]["icon"],
                "wind"        : current_data["wind"]["speed"],
                "pressure"    : current_data["main"]["pressure"],
            }

            # 5-Day Forecast
            forecast_url = (
                f"https://api.openweathermap.org/data/2.5/forecast"
                f"?q={city}&appid={API_KEY}&units=metric"
            )
            forecast_response = requests.get(forecast_url)
            forecast_data = forecast_response.json()

            seen_dates = set()
            for item in forecast_data["list"]:
                date = item["dt_txt"].split(" ")[0]
                time = item["dt_txt"].split(" ")[1]

                if date not in seen_dates and time == "12:00:00":
                    seen_dates.add(date)
                    forecast.append({
                        "date"        : date,
                        "temp"        : round(item["main"]["temp"]),
                        "description" : item["weather"][0]["description"].title(),
                        "icon"        : item["weather"][0]["icon"],
                        "humidity"    : item["main"]["humidity"],
                    })

                if len(forecast) == 5:
                    break
        else:
            error = f"City '{city}' not found. Please check the spelling."

    return render_template("index.html", weather=weather, forecast=forecast, error=error)


if __name__ == "__main__":
    app.run(debug=True)