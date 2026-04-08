ID Document Forgery Detection – Approach

------------------------------------------------------------

Problem
The goal is to build a simple system that checks whether an uploaded ID image looks normal or suspicious. This is not a final verification system. It only highlights possible issues based on image analysis.

What I built: 
I created a FastAPI service that:

- Accepts an image (JPEG or PNG)
- Validates that the file is a real image
- Performs basic image checks:
  - Brightness
  - Noise / texture
  - Edge patterns
- Splits the image into smaller sections (patches)
- Compares patches to find inconsistencies
- Uses Isolation Forest (if available) to detect unusual regions
- Falls back to simple NumPy logic if ML is not available
- Combines all signals into a risk score (0–100)
- Classifies the image as Genuine or Suspicious
- Returns a structured JSON report

Tools used: 

- FastAPI – API development
- Uvicorn – running the server
- Pillow – image validation and loading
- NumPy – image calculations
- scikit-learn – anomaly detection (Isolation Forest)
- Simple HTML + JavaScript – basic UI for testing

How it works :

- Upload image
- Validate image format
- Preprocess image
- Run image checks
- Analyze patches
- Calculate score
- Generate report

Output

Example (real fields only — no extra keys; `remarks` match what the code generates):

{
  "status": "Genuine",
  "risk_score": 22,
  "checks": {
    "edge_anomaly": false,
    "noise_anomaly": true,
    "text_contrast_sufficient": true,
    "brightness_issue": false,
    "patch_region_anomaly": false,
    "patch_outlier_fraction": 0.062
  },
  "remarks": [
    "Noise / texture variance inconsistent with a typical scan"
  ]
}

Limitations

- No real OCR or text validation
- No training dataset used
- Rules and thresholds are manually defined
- Not production-ready
- Advanced edits may not be detected

Future improvements

- Use labeled data to train a proper model
- Add OCR for text validation
- Improve scoring using machine learning
- Add logging and versioning
- Support document-specific validation

Summary

The system follows a simple approach:
validate → analyze → score → report

The focus is on identifying suspicious patterns and clearly explaining them.