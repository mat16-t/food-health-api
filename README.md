# Food Health Analysis API

A FastAPI-based REST API that analyzes food products using machine learning to provide health recommendations.

## Features

- Food image analysis
- Health score prediction
- Personalized recommendations based on health conditions
- Firebase authentication and storage integration

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in .env:
```
FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
ALLOWED_ORIGINS=["https://your-flutter-app-domain.com"]
```

3. Add your Firebase service account key:
- Get the service account key from Firebase Console
- Save as `firebase-service-account.json` (for local development)
- Add the content as an environment variable in Render

4. Add model files to `model/` directory:
- `eatwise_model.h5`
- `scaler.save`
- `feature_names.json`

## Local Development

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST /predict

Analyzes a food image and returns health recommendations.

Request:
- Multipart form data with image file
- Bearer token authentication required

Response:
```json
{
    "final_label": "Suitable/Caution/Avoid",
    "confidence": 0.95,
    "reasons": ["Detailed reasons..."],
    "nutritional_analysis": {
        "calories": 250.0,
        "protein": 8.0,
        ...
    },
    "health_impact": {
        "severity": "Low/Moderate/High",
        "recommendations": ["Health-specific recommendations..."]
    }
}
```

## Deployment

This API is configured for deployment on Render.com. See deployment instructions in DEPLOY.md.