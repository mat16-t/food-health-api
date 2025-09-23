import tensorflow as tf
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
import joblib
import json
import os
from pathlib import Path

class ModelService:
    LABEL_MAP = {0: "Avoid", 1: "Caution", 2: "Suitable"}

    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        self._load_resources()

    def _load_resources(self):
        try:
            base_path = Path(__file__).parent
            
            # Load the model
            model_path = base_path / "model" / "eatwise_model.h5"
            self.model = tf.keras.models.load_model(str(model_path))
            
            # Load the scaler
            scaler_path = base_path / "model" / "scaler.save"
            self.scaler = joblib.load(str(scaler_path))
            
            # Load feature names
            feature_names_path = base_path / "model" / "feature_names.json"
            with open(feature_names_path, 'r') as f:
                self.feature_names = json.load(f)
                
        except Exception as e:
            raise RuntimeError(f"Failed to load model resources: {str(e)}")

    def _align_input_df(self, input_dict: Dict) -> pd.DataFrame:
        """Ensure input has exactly the columns needed in correct order."""
        input_df = pd.DataFrame([input_dict])
        
        # Add missing columns with 0.0
        for col in self.feature_names:
            if col not in input_df.columns:
                input_df[col] = 0.0
                
        # Drop extra columns
        extras = set(input_df.columns) - set(self.feature_names)
        if extras:
            input_df = input_df.drop(columns=list(extras))
            
        # Ensure correct order
        input_df = input_df[self.feature_names]
        
        # Convert to numeric and fill NaN
        input_df = input_df.fillna(0.0)
        input_df = input_df.astype(float)
        
        return input_df

    def _to_mg_if_needed(self, sodium_val: float) -> float:
        """Convert sodium value to mg if needed."""
        if sodium_val == 0.0:
            return 0.0
        if sodium_val > 100:  # probably already in mg
            return sodium_val
        return sodium_val * 1000.0  # convert from g to mg

    def _generate_analysis(self, row: pd.Series, model_label: int, proba: np.ndarray) -> Dict:
        """Generate detailed analysis with recommendations."""
        reasons: List[str] = []
        final_label = int(model_label)
        critical: List[str] = []

        # Extract features
        get = lambda k: float(row[k]) if k in row.index else 0.0
        
        # Nutritional values
        nutrients = {
            "sugars": get("sugars"),
            "trans_fat": get("trans_fat"),
            "saturated_fat": get("saturated_fat"),
            "sodium": self._to_mg_if_needed(get("sodium")),
            "calories": get("calories"),
            "protein": get("protein"),
            "fiber": get("fiber")
        }
        
        # Health conditions (default to 0 if not provided)
        conditions = {
            "is_diabetic": int(get("is_diabetic")) if "is_diabetic" in row.index else 0,
            "is_hypertensive": int(get("is_hypertensive")) if "is_hypertensive" in row.index else 0,
            "is_cholesterol": int(get("is_cholesterol")) if "is_cholesterol" in row.index else 0
        }

        # Analysis rules
        if conditions["is_diabetic"] and nutrients["sugars"] > 10:
            critical.append(f"High sugar content ({nutrients['sugars']}g/100g) - not recommended for diabetics")
        
        if conditions["is_hypertensive"] and nutrients["sodium"] > 1000:
            critical.append(f"High sodium content ({nutrients['sodium']:.0f}mg/100g) - not recommended for hypertension")
        
        if nutrients["trans_fat"] > 1.5:
            critical.append(f"High trans fat content ({nutrients['trans_fat']}g/100g)")
        
        if conditions["is_cholesterol"] and nutrients["saturated_fat"] > 8:
            reasons.append(f"High saturated fat content ({nutrients['saturated_fat']}g/100g) - watch for cholesterol")
            if final_label == 2:
                final_label = 1

        # Positive attributes
        if nutrients["fiber"] >= 5:
            reasons.append(f"Good source of fiber ({nutrients['fiber']}g/100g)")
        if nutrients["protein"] >= 10:
            reasons.append(f"High in protein ({nutrients['protein']}g/100g)")

        # Override to "Avoid" if critical issues found
        if critical:
            final_label = 0
            reasons = critical + reasons

        # Add model confidence information
        conf = float(proba.max())
        reasons.insert(0, f"Model confidence: {conf:.3f}")

        return {
            "final_label": self.LABEL_MAP.get(final_label, str(final_label)),
            "model_label": self.LABEL_MAP.get(model_label, str(model_label)),
            "confidence": conf,
            "reasons": reasons,
            "nutritional_analysis": nutrients,
            "health_impact": {
                "severity": "High" if critical else "Moderate" if reasons else "Low",
                "recommendations": critical + reasons
            }
        }

    def predict_from_image(self, image_path: str) -> Dict:
        """
        Process image and return predictions.
        TODO: Implement image processing to extract nutritional information
        For now, using example values for demonstration
        """
        # Example input values (replace with actual image processing)
        example_input = {
            "calories": 250.0,
            "protein": 8.0,
            "carbohydrates": 30.0,
            "fat": 12.0,
            "saturated_fat": 5.0,
            "trans_fat": 0.0,
            "fiber": 3.0,
            "sugars": 15.0,
            "sodium": 400.0,
            "is_diabetic": 0,
            "is_hypertensive": 0,
            "is_cholesterol": 0
        }

        # Prepare input
        input_df = self._align_input_df(example_input)
        input_scaled = self.scaler.transform(input_df)

        # Get prediction
        proba = self.model.predict(input_scaled)
        pred_class = int(np.argmax(proba, axis=1)[0])

        # Generate detailed analysis
        analysis = self._generate_analysis(
            row=input_df.iloc[0],
            model_label=pred_class,
            proba=proba[0]
        )

        return analysis

    def predict_from_values(self, nutritional_values: Dict) -> Dict:
        """
        Make prediction from provided nutritional values
        """
        input_df = self._align_input_df(nutritional_values)
        input_scaled = self.scaler.transform(input_df)

        proba = self.model.predict(input_scaled)
        pred_class = int(np.argmax(proba, axis=1)[0])

        return self._generate_analysis(
            row=input_df.iloc[0],
            model_label=pred_class,
            proba=proba[0]
        )

