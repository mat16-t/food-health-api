# Deployment Guide

## Prerequisites

1. GitHub account and repository
2. Render.com account
3. Firebase project with service account key

## Deployment Steps

### 1. Prepare Model Files

Copy these files to the `model/` directory:
```
model/
├── eatwise_model.h5
├── scaler.save
└── feature_names.json
```

### 2. Configure Environment Variables

You'll need to set these in Render's dashboard:

```
FIREBASE_SERVICE_ACCOUNT={"type": "service_account", ...}  # Your entire service account JSON
FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
ALLOWED_ORIGINS=["https://your-flutter-app-domain.com"]
```

### 3. Deploy to Render

1. Go to Render Dashboard
2. Click "New +" and select "Web Service"
3. Connect your GitHub repository
4. Fill in the following details:
   - Name: `food-health-api` (or your preferred name)
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Instance Type: Choose based on your needs (start with free tier)

### 4. Upload Model Files

Since the model files are ignored by git, you'll need to upload them to Render:

1. In your Render dashboard, go to your web service
2. Navigate to the "Files" tab
3. Create the `model` directory
4. Upload your model files to this directory

### 5. Verify Deployment

1. Check the deployment logs in Render dashboard
2. Test the API endpoints using the provided URL
3. Verify Firebase authentication is working
4. Test file uploads and predictions

### 6. Update Flutter App

Update your Flutter app's API endpoint to the new Render URL:
```dart
final String apiUrl = 'https://your-app-name.onrender.com';
```

## Troubleshooting

1. If the model fails to load, check:
   - Model files are in the correct location
   - File permissions are correct
   - Memory limits are sufficient

2. If Firebase auth fails:
   - Verify service account JSON is properly formatted
   - Check Firebase project settings
   - Verify allowed origins are correctly set

3. For slow cold starts:
   - Consider upgrading to a paid plan
   - Optimize model loading
   - Use caching strategies