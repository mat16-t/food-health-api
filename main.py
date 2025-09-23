# from fastapi import FastAPI, HTTPException, Depends, File, UploadFile
# from fastapi.middleware.cors import CORSMiddleware
# import firebase_admin
# from firebase_admin import credentials, auth, storage
# import os
# from tempfile import NamedTemporaryFile
# import json
# from datetime import datetime
# from dotenv import load_dotenv
# from pathlib import Path

# # Load environment variables
# load_dotenv()

# # Initialize Firebase Admin SDK
# if os.getenv('FIREBASE_SERVICE_ACCOUNT'):
#     # Use environment variable in production (Render)
#     cred_dict = json.loads(os.getenv('FIREBASE_SERVICE_ACCOUNT', '{}'))
#     cred = credentials.Certificate(cred_dict)
# else:
#     # Use local file in development
#     cred = credentials.Certificate('firebase-service-account.json')

# firebase_admin.initialize_app(cred, {
#     'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET')
# })

# app = FastAPI(title="Food Health Analysis API")

# # Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=json.loads(os.getenv('ALLOWED_ORIGINS', '["*"]')),
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Import model service
# from model_service import ModelService
# model_service = ModelService()

# async def verify_firebase_token(authorization: str):
#     if not authorization or not authorization.startswith("Bearer "):
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid authorization header"
#         )
    
#     token = authorization.split(" ")[1]
#     try:
#         return auth.verify_id_token(token)
#     except Exception as e:
#         raise HTTPException(
#             status_code=401,
#             detail=f"Invalid token: {str(e)}"
#         )

# @app.get("/")
# async def root():
#     """Root endpoint for health check"""
#     return {
#         "status": "healthy",
#         "timestamp": datetime.utcnow().isoformat(),
#         "service": "Food Health Analysis API"
#     }

# @app.post("/predict")
# async def predict(
#     image: UploadFile = File(...),
#     token_data: dict = Depends(verify_firebase_token)
# ):
#     try:
#         # Save uploaded image temporarily
#         with NamedTemporaryFile(delete=False) as temp_file:
#             contents = await image.read()
#             temp_file.write(contents)
#             temp_file.flush()

#             # Upload to Firebase Storage
#             bucket = storage.bucket()
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             blob_path = f"uploads/{token_data['uid']}/{timestamp}_{image.filename}"
#             blob = bucket.blob(blob_path)
#             blob.upload_from_filename(temp_file.name)

#             # Get prediction from model
#             prediction = model_service.predict_from_image(temp_file.name)

#             # Clean up
#             os.unlink(temp_file.name)

#             return {
#                 "success": True,
#                 "user_id": token_data['uid'],
#                 "prediction": prediction,
#                 "image_url": blob.public_url
#             }

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

# if __name__ == "__main__":
#     import uvicorn
#     port = int(os.getenv("PORT", 8000))
#     uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)


from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Food Health Analysis API")

# Add CORS middleware to allow your app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and initialize your model service
from model_service import ModelService
model_service = ModelService()


@app.get("/")
async def root():
    """Root endpoint for health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Food Health Analysis API"
    }


@app.post("/predict")
async def predict_from_data(data: dict = Body(...)):
    """Receives structured data from the Android app and returns a prediction."""
    try:
        prediction = model_service.predict_from_values(nutritional_values=data)
        
        # Format the response to match what the Android app expects
        response = {
            "final_label": prediction.get("final_label"),
            "confidence": prediction.get("confidence"),
            "reasons": prediction.get("reasons", [])
        }
        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")