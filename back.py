from flask import Flask, request, jsonify
import joblib
import numpy as np
import os
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Load the trained model
model_path = "fraud_detection_model.pkl"  # Replace with your actual model file path
if not os.path.exists(model_path):
    logging.error(f"Model file not found at: {model_path}")
    raise FileNotFoundError(f"The model file '{model_path}' does not exist.")

try:
    model = joblib.load(model_path)
    logging.info("Model loaded successfully.")
except Exception as e:
    logging.error(f"Error loading model: {e}")
    raise e

# Initialize Flask app
app = Flask(__name__)

# Define expected features
EXPECTED_FEATURES = [
    "cvv", "num_cards_issued", "credit_limit", "year_pin_last_changed",
    "card_brand_Discover", "card_brand_Mastercard", "card_brand_Visa",
    "card_type_Debit", "card_type_Debit (Prepaid)", "has_chip_YES"
]

@app.route('/', methods=['GET'])
def home():
    return "Welcome to the Fraud Detection API. Use the /predict endpoint."

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Parse JSON request
        data = request.get_json()

        # Log the incoming data
        logging.debug(f"Received data: {data}")

        # Validate input
        missing_features = [feat for feat in EXPECTED_FEATURES if feat not in data]
        if missing_features:
            error_message = f"Missing features: {missing_features}"
            logging.warning(error_message)
            return jsonify({"error": error_message}), 400

        # Prepare the input data
        input_data = np.array([data[feat] for feat in EXPECTED_FEATURES], dtype=float).reshape(1, -1)

        # Make prediction
        prediction = model.predict(input_data)[0]
        result = "Fraudulent" if prediction == 1 else "Legitimate"

        # Log the prediction result
        logging.info(f"Prediction result: {result}")

        # Return the result
        return jsonify({"prediction": result})

    except ValueError as ve:
        error_message = f"ValueError: {ve}"
        logging.error(error_message)
        return jsonify({"error": error_message}), 400

    except Exception as e:
        logging.error(f"Error during prediction: {e}")
        return jsonify({"error": str(e)}), 500

# Run the Flask app
if __name__ == '__main__':
    app.run(debug=True)
@app.route('/', methods=['GET'])
def home():
    return "Welcome to the Fraud Detection API. Use the /predict endpoint."
import logging
logging.basicConfig(level=logging.DEBUG)
