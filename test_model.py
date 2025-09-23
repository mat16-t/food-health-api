#!/usr/bin/env python3
"""
Test script for ModelService with OpenFoodFacts API
Run this to test your model with real product data
"""

from model_service import ModelService
import json
import requests

def fetch_product_by_label(label: str):
    """Fetch product from OpenFoodFacts API"""
    url = "https://world.openfoodfacts.org/cgi/search.pl"
    params = {
        "search_terms": label,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": 1
    }
    try:
        r = requests.get(url, params=params, timeout=12)
        if r.status_code != 200:
            return None
        products = r.json().get("products", [])
        return products[0] if products else None
    except Exception as e:
        print(f"Error fetching {label}: {e}")
        return None

def product_to_feature_dict(product_json: dict, user_profile: dict):
    """Convert OpenFoodFacts product to model input format"""
    if not product_json:
        return None
    
    # Initialize with user profile
    features = user_profile.copy()
    
    # Extract nutritional data
    nutr = product_json.get("nutriments", {})
    
    def get_nutr(key_variants):
        for k in key_variants:
            val = nutr.get(k)
            if val is not None:
                try:
                    return float(val)
                except Exception:
                    pass
        return 0.0
    
    # Map nutritional values
    nutritional_mapping = {
        "calories": ["energy-kcal_100g", "energy-kcal"],
        "protein": ["proteins_100g", "protein"],
        "carbohydrates": ["carbohydrates_100g", "carbohydrates"],
        "total_fat": ["fat_100g", "fat"],
        "saturated_fat": ["saturated-fat_100g", "saturated-fat"],
        "trans_fat": ["trans-fat_100g", "trans-fat"],
        "fiber": ["fiber_100g", "fiber"],
        "sugars": ["sugars_100g", "sugars"],
        "sodium": ["sodium_100g", "salt_100g", "sodium"],
        "cholesterol": ["cholesterol_100g", "cholesterol"],
        "vitamin_c": ["vitamin-c_100g", "vitamin-c"],
        "vitamin_d": ["vitamin-d_100g", "vitamin-d"],
        "vitamin_a": ["vitamin-a_100g", "vitamin-a"]
    }
    
    for feature, keys in nutritional_mapping.items():
        features[feature] = get_nutr(keys)
    
    # Handle ingredients allergens
    ing = (product_json.get("ingredients_text") or "").lower()
    allergens_keywords = ["milk", "egg", "peanut", "soy", "wheat", "gluten", "nut", "almond", "cashew", "shellfish"]
    features["ingredients_allergens_flags"] = 1.0 if any(k in ing for k in allergens_keywords) else 0.0
    
    return features

def test_real_products_with_variable_users():
    """Test real products with different user profiles"""
    print("🧪 Testing ModelService with OpenFoodFacts API...")
    
    # Initialize the service
    service = ModelService()
    print("✅ Model loaded successfully!")
    
    # Real product names to test
    test_products = [
        "Coca Cola",           # High sugar drink
        "Quaker Oats",         # Healthy breakfast  
        "Maggi Noodles",       # High sodium processed food
        "Britannia Biscuits",  # Sweet snack
        "Amul Milk",          # Dairy product
        "Lay's Chips",        # Salty snack
        "Kellogg's Cornflakes", # Breakfast cereal
        "Patanjali Honey"     # Natural sweetener
    ]
    
    # Variable user profiles
    user_profiles = [
        {
            "name": "Healthy Young Adult",
            "age": 25.0,
            "bmi": 22.0,
            "is_diabetic": 0,
            "is_hypertensive": 0,
            "is_cholesterol": 0,
            "has_kidney_disease": 0,
            "has_liver_disease": 0,
            "is_pregnant": 0,
            "sleep_hours": 8.0,
            "stress_level": 1.0,
            "physical_activity_level": 4.0,
            "water_intake": 3.0,
            "allergy_nuts": 0,
            "allergy_gluten": 0,
            "allergy_dairy": 0,
            "allergy_soy": 0,
            "allergy_eggs": 0
        },
        {
            "name": "Diabetic Senior",
            "age": 65.0,
            "bmi": 28.0,
            "is_diabetic": 1,  # Diabetic
            "is_hypertensive": 1,  # Also hypertensive
            "is_cholesterol": 1,
            "has_kidney_disease": 0,
            "has_liver_disease": 0,
            "is_pregnant": 0,
            "sleep_hours": 6.0,
            "stress_level": 3.0,
            "physical_activity_level": 1.0,
            "water_intake": 2.0,
            "allergy_nuts": 0,
            "allergy_gluten": 0,
            "allergy_dairy": 0,
            "allergy_soy": 0,
            "allergy_eggs": 0
        },
        {
            "name": "Pregnant Woman",
            "age": 30.0,
            "bmi": 24.0,
            "is_diabetic": 0,
            "is_hypertensive": 0,
            "is_cholesterol": 0,
            "has_kidney_disease": 0,
            "has_liver_disease": 0,
            "is_pregnant": 1,  # Pregnant
            "sleep_hours": 7.0,
            "stress_level": 2.0,
            "physical_activity_level": 2.0,
            "water_intake": 3.5,
            "allergy_nuts": 1,  # Allergic to nuts
            "allergy_gluten": 0,
            "allergy_dairy": 0,
            "allergy_soy": 0,
            "allergy_eggs": 0
        },
        {
            "name": "Athlete with Allergies",
            "age": 28.0,
            "bmi": 20.0,
            "is_diabetic": 0,
            "is_hypertensive": 0,
            "is_cholesterol": 0,
            "has_kidney_disease": 0,
            "has_liver_disease": 0,
            "is_pregnant": 0,
            "sleep_hours": 9.0,
            "stress_level": 1.0,
            "physical_activity_level": 5.0,  # Very active
            "water_intake": 4.0,
            "allergy_nuts": 0,
            "allergy_gluten": 1,  # Gluten allergy
            "allergy_dairy": 1,   # Dairy allergy
            "allergy_soy": 0,
            "allergy_eggs": 0
        }
    ]
    
    results_summary = []
    
    for product_name in test_products:
        print(f"\n🔍 Fetching product: {product_name}")
        print("=" * 60)
        
        # Fetch product from OpenFoodFacts
        product_data = fetch_product_by_label(product_name)
        
        if not product_data:
            print(f"❌ Product '{product_name}' not found in OpenFoodFacts")
            continue
            
        product_display_name = product_data.get('product_name', product_name)
        print(f"✅ Found: {product_display_name}")
        
        # Show nutritional info
        nutr = product_data.get("nutriments", {})
        print(f"📊 Nutrition (per 100g):")
        nutrition_keys = ["energy-kcal_100g", "sugars_100g", "sodium_100g", "fiber_100g", "proteins_100g"]
        for key in nutrition_keys:
            if key in nutr:
                print(f"  • {key}: {nutr[key]}")
        
        product_results = {"product": product_display_name, "user_results": []}
        
        # Test with each user profile
        for user in user_profiles:
            print(f"\n👤 Testing for: {user['name']}")
            print("-" * 40)
            
            # Convert product to model input
            model_input = product_to_feature_dict(product_data, user)
            
            if model_input:
                # Get prediction
                result = service.predict_from_values(model_input)
                
                print(f"Recommendation: {result['final_label']}")
                print(f"Model Prediction: {result['model_label']}")
                print(f"Confidence: {result['confidence']:.3f}")
                print(f"Health Impact: {result['health_impact']['severity']}")
                
                # Show key reasons (first 3)
                key_reasons = [r for r in result['reasons'] if not r.startswith('Model confidence')][:3]
                if key_reasons:
                    print("Key Reasons:")
                    for reason in key_reasons:
                        print(f"  • {reason}")
                
                product_results["user_results"].append({
                    "user": user['name'],
                    "recommendation": result['final_label'],
                    "model_prediction": result['model_label'],
                    "confidence": result['confidence'],
                    "severity": result['health_impact']['severity']
                })
        
        results_summary.append(product_results)
    
    # Print comparison summary
    print(f"\n📋 COMPARISON SUMMARY")
    print("=" * 80)
    
    for product_result in results_summary:
        print(f"\n🍽️ {product_result['product']}")
        print("-" * 50)
        for user_result in product_result['user_results']:
            recommendation = user_result['recommendation']
            confidence = user_result['confidence']
            emoji = "✅" if recommendation == "Suitable" else "⚠️" if recommendation == "Caution" else "❌"
            print(f"{emoji} {user_result['user']:<20} → {recommendation:<8} (confidence: {confidence:.2f})")
    
    print(f"\n✅ Testing completed with {len(results_summary)} products and {len(user_profiles)} user profiles!")

def test_specific_comparisons():
    """Test specific product-user combinations"""
    print(f"\n🎯 Testing Specific High-Risk Combinations...")
    print("=" * 60)
    
    service = ModelService()
    
    # High-risk combinations to test
    risk_tests = [
        {"product": "Coca Cola", "user": "Diabetic", "risk_factor": "High Sugar"},
        {"product": "Maggi Noodles", "user": "Hypertensive", "risk_factor": "High Sodium"},
        {"product": "Lay's Chips", "user": "Kidney Disease", "risk_factor": "High Sodium + Salt"}
    ]
    
    for test in risk_tests:
        print(f"\n⚠️ Testing: {test['product']} for {test['user']} user")
        print(f"Risk Factor: {test['risk_factor']}")
        print("-" * 40)
        
        # Create high-risk user profile
        if test['user'] == "Diabetic":
            user_profile = {"age": 50, "is_diabetic": 1, "bmi": 30}
        elif test['user'] == "Hypertensive":
            user_profile = {"age": 60, "is_hypertensive": 1, "stress_level": 4}
        else:  # Kidney Disease
            user_profile = {"age": 55, "has_kidney_disease": 1, "is_hypertensive": 1}
        
        # Fetch and test
        product_data = fetch_product_by_label(test['product'])
        if product_data:
            model_input = product_to_feature_dict(product_data, user_profile)
            result = service.predict_from_values(model_input)
            
            print(f"Final Recommendation: {result['final_label']}")
            print(f"Should be 'Avoid' for safety: {'✅' if result['final_label'] == 'Avoid' else '❌'}")

if __name__ == "__main__":
    try:
        test_real_products_with_variable_users()
        test_specific_comparisons()
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        print("Make sure you have internet connection and model files are available.")
    """Test with basic nutritional values"""
    print("🧪 Testing ModelService with sample data...")
    
    # Initialize the service
    service = ModelService()
    print("✅ Model loaded successfully!")
    
    # Sample test data 1: High sugar food for diabetic user
    test_data_1 = {
        "calories": 300.0,
        "protein": 5.0,
        "carbohydrates": 45.0,
        "total_fat": 15.0,
        "saturated_fat": 8.0,
        "trans_fat": 0.2,
        "fiber": 2.0,
        "sugars": 25.0,  # High sugar
        "sodium": 800.0,
        "cholesterol": 30.0,
        "vitamin_c": 0.0,
        "vitamin_d": 0.0,
        # User profile - diabetic user
        "age": 45.0,
        "bmi": 28.5,
        "is_diabetic": 1,  # Diabetic
        "is_hypertensive": 0,
        "is_cholesterol": 0,
        "has_kidney_disease": 0,
        "has_liver_disease": 0,
        "is_pregnant": 0,
        "sleep_hours": 7.0,
        "stress_level": 2.0,
        "physical_activity_level": 2.0,
        "water_intake": 2.5,
        "allergy_nuts": 0,
        "allergy_gluten": 0,
        "allergy_dairy": 0,
        "allergy_soy": 0,
        "allergy_eggs": 0
    }
    
    print("\n📊 Test Case 1: High Sugar Food + Diabetic User")
    print("=" * 50)
    result_1 = service.predict_from_values(test_data_1)
    print(f"Final Recommendation: {result_1['final_label']}")
    print(f"Model Prediction: {result_1['model_label']}")
    print(f"Confidence: {result_1['confidence']:.3f}")
    print("Reasons:")
    for reason in result_1['reasons']:
        print(f"  • {reason}")
    
    # Sample test data 2: Healthy food for normal user
    test_data_2 = {
        "calories": 180.0,
        "protein": 12.0,
        "carbohydrates": 20.0,
        "total_fat": 6.0,
        "saturated_fat": 2.0,
        "trans_fat": 0.0,
        "fiber": 8.0,  # High fiber
        "sugars": 3.0,  # Low sugar
        "sodium": 200.0,  # Low sodium
        "cholesterol": 0.0,
        "vitamin_c": 15.0,  # Has vitamin C
        "vitamin_d": 5.0,
        # User profile - healthy user
        "age": 30.0,
        "bmi": 22.0,
        "is_diabetic": 0,
        "is_hypertensive": 0,
        "is_cholesterol": 0,
        "has_kidney_disease": 0,
        "has_liver_disease": 0,
        "is_pregnant": 0,
        "sleep_hours": 8.0,
        "stress_level": 1.0,
        "physical_activity_level": 4.0,  # Active
        "water_intake": 3.0,
        "allergy_nuts": 0,
        "allergy_gluten": 0,
        "allergy_dairy": 0,
        "allergy_soy": 0,
        "allergy_eggs": 0
    }
    
    print("\n📊 Test Case 2: Healthy Food + Normal User")
    print("=" * 50)
    result_2 = service.predict_from_values(test_data_2)
    print(f"Final Recommendation: {result_2['final_label']}")
    print(f"Model Prediction: {result_2['model_label']}")
    print(f"Confidence: {result_2['confidence']:.3f}")
    print("Reasons:")
    for reason in result_2['reasons']:
        print(f"  • {reason}")
    
    # Sample test data 3: High sodium food for hypertensive user
    test_data_3 = {
        "calories": 220.0,
        "protein": 10.0,
        "carbohydrates": 25.0,
        "total_fat": 8.0,
        "saturated_fat": 3.0,
        "trans_fat": 0.0,
        "fiber": 4.0,
        "sugars": 8.0,
        "sodium": 1500.0,  # Very high sodium
        "cholesterol": 25.0,
        "vitamin_c": 0.0,
        "vitamin_d": 0.0,
        # User profile - hypertensive user
        "age": 55.0,
        "bmi": 26.0,
        "is_diabetic": 0,
        "is_hypertensive": 1,  # Hypertensive
        "is_cholesterol": 0,
        "has_kidney_disease": 0,
        "has_liver_disease": 0,
        "is_pregnant": 0,
        "sleep_hours": 6.0,
        "stress_level": 4.0,  # High stress
        "physical_activity_level": 1.0,
        "water_intake": 2.0,
        "allergy_nuts": 0,
        "allergy_gluten": 0,
        "allergy_dairy": 0,
        "allergy_soy": 0,
        "allergy_eggs": 0
    }
    
    print("\n📊 Test Case 3: High Sodium Food + Hypertensive User")
    print("=" * 50)
    result_3 = service.predict_from_values(test_data_3)
    print(f"Final Recommendation: {result_3['final_label']}")
    print(f"Model Prediction: {result_3['model_label']}")
    print(f"Confidence: {result_3['confidence']:.3f}")
    print("Reasons:")
    for reason in result_3['reasons']:
        print(f"  • {reason}")
    
    print("\n✅ All tests completed!")
    
    # Print detailed analysis for the first test
    print("\n📋 Detailed Analysis (Test Case 1):")
    print("=" * 50)
    print(json.dumps(result_1, indent=2))

def test_minimal_input():
    """Test with minimal input data"""
    print("\n🧪 Testing with minimal input data...")
    
    service = ModelService()
    
    # Minimal input - just basic nutrition
    minimal_data = {
        "calories": 200.0,
        "sugars": 5.0,
        "sodium": 300.0,
        "is_diabetic": 0
    }
    
    print("\n📊 Test Case: Minimal Input")
    print("=" * 50)
    result = service.predict_from_values(minimal_data)
    print(f"Final Recommendation: {result['final_label']}")
    print(f"Model Prediction: {result['model_label']}")
    print(f"Confidence: {result['confidence']:.3f}")

if __name__ == "__main__":
    try:
        test_real_products_with_variable_users()
        test_specific_comparisons()
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        print("Make sure you have internet connection and model files are available.")