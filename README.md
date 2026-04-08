ID Document Forgery Check (Prototype):

---------------------------------------------------------------------

This is a small demo project where you can upload an ID image and get a basic risk report.

It doesn’t try to say if the document or Image is officially real or fake. The idea is just to check for anything that looks unusual in the image, like inconsistent areas, strange lighting, or possible edits.

What it does

- Takes an image upload (JPG or PNG)
- Makes sure it’s a valid image
- Runs simple checks like brightness, noise, and edges
- Splits the image into smaller parts and compares them
- Flags anything that looks different from the rest
- Generates a risk score and some remarks

The commands used to run:

- python -m venv venv
- .\venv\Scripts\activate
- pip install -r requirements.txt
- uvicorn app.main:app --reload

Then open:
http://127.0.0.1:8000/


and then used UI in the browser and uploaded an image.

or also use Swagger for testing without front end:
http://127.0.0.1:8000/docs


Example output (same shape the API returns; values depend on your image):

{
  "status": "Genuine",
  "risk_score": 18,
  "checks": {
    "edge_anomaly": false,
    "noise_anomaly": false,
    "text_contrast_sufficient": true,
    "brightness_issue": false,
    "patch_region_anomaly": false,
    "patch_outlier_fraction": 0.062
  },
  "remarks": []
}

Project structure:

- app/main.py → starts the app
- app/routes/analyze.py → handles upload and processing
- app/services → validation, scoring, and detection logic
- app/static/index.html → simple upload page

