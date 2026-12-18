# Clear Air Window
Student project for confidence-aware cricket ground air-quality comparisons using OpenAQ v3, Python, React and AWS.

## Local setup
From the repository root, create a Python virtual environment and install `pip install -r backend/requirements.txt`. Copy .env.example to .env and set OPENAQ_API_KEY. Run `python backend/local_server.py` and in a second terminal run `cd frontend && npm install && npm run dev`. Open the Vite URL. Replace example grounds in backend/grounds.json with actual surveyed coordinates.

## Design
Nearby station measurements are ranked by distance and freshness. PM2.5 is compared only in µg/m³, not treated as AQI. The score is a heuristic, not a safety guarantee. No reliable reading means no recommendation. Historical collection supports later practice-time analysis; future forecasting is not implemented.

## AWS
Use AWS SAM CLI to build and deploy template.yaml, providing the OpenAQ key securely when prompted. Set VITE_API_URL to the resulting API endpoint before building the frontend for Amplify. AWS charges may apply. Do not commit secrets. Test with `python -m pytest` from the root.

This is an initial implementation; live API coverage, AWS deployment and browser integration need verification.

