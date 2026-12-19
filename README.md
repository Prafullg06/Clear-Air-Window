# Clear Air Window

Find nearby cricket grounds in India and check air quality, fog, visibility and distance. The React interface and Python server run locally without an AWS account.

For the protected AWS demo, see the [deployment guide](deploy/README.md).

## Start on Windows

Use Python 3.11+ and Node.js 24. From PowerShell in the project folder, run these commands.

```powershell
npm.cmd ci
npm.cmd start
```

Open [the dashboard](http://127.0.0.1:8765/). Press Ctrl+C to stop the server. After the initial build, `python server.py` starts the existing build. After changing the frontend, run `npm.cmd run build` and reload the page. Run `npm.cmd test` for the offline tests. Python uses only the standard library.

If another copy is already running on port 8765, run `python server.py --port 8766` after building and open [the second local preview](http://127.0.0.1:8766/).

## Find nearby cricket grounds

The starting screen searches India for nearby grounds from a single location. Type a town or neighbourhood and press Enter, then select a search result. You can also paste coordinates, pin your starting point or choose **Use my location**. Start with 15 km and switch to 5 or 25 km if needed. For a city search, distance starts at the mapped point for that city.

The local server uses your starting coordinates to calculate straight-line distances and rounds the search centre to two decimal places for the map query. [OpenStreetMap](https://www.openstreetmap.org/copyright) data comes from the [Asia Overpass endpoint](https://ovp.dresel.systems/) with a smaller named-place fallback through Photon. It screens up to eight nearby venues, prioritising cricket grounds. Listings can be incomplete. Verify access and permission before travelling.

The app checks [Open-Meteo visibility and weather codes](https://open-meteo.com/en/docs), [CAMS regional air-quality estimates via Open-Meteo](https://open-meteo.com/en/docs/air-quality-api) and nearby OpenAQ monitors. Venue coordinates go to these services. Weather and air estimates can be shared across many grounds. The app checks again after five minutes while in use.

The [screening logic](backend/nearby.py) withholds a pick if it detects fog, adverse weather, visibility below 2 km, regional US AQI above 100, PM2.5 above 35 µg/m³ or PM10 above 100 µg/m³. A pick also requires a recent qualifying station PM2.5 reading, adequate weather and regional air data, and evidence of cricket use. It ranks qualifying venues by [US AQI category](https://www.airnow.gov/aqi/aqi-basics/), then AQI and PM2.5 in bands of five, then visibility at least 5 km and finally distance. The US scale differs from the Indian AQI. These app filters do not establish safe exposure limits. Check local advisories and on-site conditions. The finder does not assess every playing hazard.

On the map, A marks the starting point and B marks the selected ground. Select another result in the list or tap its numbered marker to view its distance and readings. Road distances can be longer. The map loads tiles from OpenStreetMap. The server sends place searches to [Photon](https://github.com/komoot/photon) and caches recent results in memory.

## Connect OpenAQ

On Windows run `python -m backend.credentials` to save or replace the key with hidden input. It is encrypted for your Windows account and stored in `%LOCALAPPDATA%\ClearAirWindow\openaq.dpapi` outside this project. The backend checks the environment first, followed by a local .env file and then the encrypted key. Without a key you can search for grounds, but the app cannot verify station readings or recommend a ground. For a session-only key, stop the existing server and use PowerShell 7 in the same folder.

```powershell
$env:OPENAQ_API_KEY = Read-Host 'OpenAQ API key' -MaskInput
python server.py
```

The backend sends ground coordinates to OpenAQ to find stations. Keep your key private. It never belongs in a React file or a Git commit. Failed requests show an error and missing coverage stays empty.

## Reading the results

- Select a ground to see fog, visibility, regional US AQI, modelled particulates and local measurements. When a monitor is available, open **Station details** for its provider, reading time and confidence score. PM10 appears only when its timestamp matches PM2.5.
- The Python client searches within 10 km of each ground and collects the three nearest fixed PM2.5 monitors per search, sharing candidates across grounds. Requests for the same station are combined. The five-minute cache is local to the running server.
- [The scoring rules](backend/recommendation.py) give up to 50 points for proximity and 50 for freshness. Points fall linearly with distance and age. Readings at least four hours old, beyond 10 km or scoring below 60 are excluded. Confidence describes the evidence available, not a probability. Several grounds can share one station.

## Project files

| File | Purpose |
| --- | --- |
| [server.py](server.py) | Serve the UI and handle `/api/search` and `/api/nearby` locally |
| [backend/openaq_client.py](backend/openaq_client.py) | Authenticate, find monitors, match sensors and fetch recent readings |
| [backend/nearby.py](backend/nearby.py) | Find, screen and rank nearby venues |
| [src/Nearby.jsx](src/Nearby.jsx) | Show nearby grounds and current conditions |
| [src/style.css](src/style.css) | Desktop and mobile layouts |
| [tests/test_recommendation.py](tests/test_recommendation.py) | Test scoring and OpenAQ response handling offline |

The integration follows OpenAQ v3 documentation for [authentication](https://docs.openaq.org/using-the-api/api-key), [stations](https://docs.openaq.org/resources/locations) and [latest values](https://docs.openaq.org/resources/latest). Check provider attribution and licensing before publishing live readings.
