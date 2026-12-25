import aiohttp

GEO = "https://geocoding-api.open-meteo.com/v1/search"
WEA = "https://api.open-meteo.com/v1/forecast"

COD = {0: "☀️ Céu limpo", 1: "🌤️ Principalmente limpo", 2: "⛅ Parcialmente nublado",
       3: "☁️ Nublado", 45: "🌫️ Neblina", 51: "🌦️ Chuvisco", 61: "🌧️ Chuva leve",
       63: "🌧️ Chuva", 65: "🌧️ Chuva forte", 71: "❄️ Neve", 80: "🌧️ Pancadas",
       95: "⛈️ Trovoada"}


async def buscar(cidade: str):
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(GEO, params={"name": cidade, "count": 1, "language": "pt"}) as r:
                geo = await r.json()
                if not geo.get("results"): return None
                loc = geo["results"][0]
                nome = f"{loc['name']}, {loc.get('country', '')}"
            params = {"latitude": loc["latitude"], "longitude": loc["longitude"],
                      "current": "temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m"}
            async with s.get(WEA, params=params) as r:
                data = await r.json()
                cur = data["current"]
                return {"cidade": nome, "temp": cur["temperature_2m"],
                        "clima": COD.get(cur["weather_code"], "🌡️ --"),
                        "umidade": cur["relative_humidity_2m"], "vento": cur["wind_speed_10m"]}
    except Exception:
        return None