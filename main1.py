from flask import Flask, request, jsonify, render_template_string
import pandas as pd

# Load the card data directly from the CSV file
data_path = "cards_data.csv"
cards_data = pd.read_csv(data_path)

# Initialize Flask app
app = Flask(__name__)

# HTML content for frontend
html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Card Fraud Detection</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f9f9f9;
            text-align: center;
        }
        .container {
            max-width: 400px;
            margin: 50px auto;
            background: #fff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #333;
        }
        .form-group {
            margin-bottom: 15px;
            text-align: left;
        }
        label {
            display: block;
            font-weight: bold;
            margin-bottom: 5px;
        }
        input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 4px;
            box-sizing: border-box;
        }
        .btn {
            background-color: #007bff;
            color: #fff;
            padding: 10px 15px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        .btn:hover {
            background-color: #0056b3;
        }
        .result {
            margin-top: 20px;
            font-size: 18px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Card Fraud Detection</h1>
        <form id="cardForm" onsubmit="return validateForm(event)">
            <div class="form-group">
                <label for="card_number">Card Number</label>
                <input type="text" id="card_number" name="card_number" placeholder="Enter Card Number" required>
            </div>
            <button type="submit" class="btn">Check Card</button>
        </form>
        <div class="result" id="result"></div>
    </div>

    <script>
        function validateForm(event) {
            event.preventDefault(); // Prevent form refresh

            // Collect form data
            const cardNumber = document.getElementById('card_number').value;

            // Call the backend API
            checkCard(cardNumber);
        }

        async function checkCard(cardNumber) {
            const resultDiv = document.getElementById('result');

            try {
                const response = await fetch('/check_card', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ card_number: cardNumber })
                });

                const result = await response.json();

                if (response.ok) {
                    resultDiv.textContent = `Result: ${result.message}`;
                    resultDiv.style.color = result.is_fraud ? 'red' : 'green';
                } else {
                    resultDiv.textContent = `Error: ${result.error}`;
                    resultDiv.style.color = 'orange';
                }
            } catch (error) {
                resultDiv.textContent = 'Error connecting to the server. Please try again.';
                resultDiv.style.color = 'orange';
            }
        }
    </script>
</body>
</html>'''

@app.route('/', methods=['GET'])
def home():
    return render_template_string(html_content)

@app.route('/check_card', methods=['POST'])
def check_card():
    try:
        # Parse JSON request
        data = request.get_json()
        card_number = data.get("card_number")

        # Validate input
        if not card_number:
            return jsonify({"error": "Card number is required"}), 400

        # Check if card exists and if it's flagged as fraudulent
        card_info = cards_data[cards_data['card_number'] == card_number]

        if not card_info.empty:
            is_fraud = card_info['has_chip'].iloc[0] == 'Yes'
            message = "Fraudulent" if is_fraud else "Legitimate"
            return jsonify({"message": message, "is_fraud": is_fraud})
        else:
            return jsonify({"message": "Card not found in the dataset", "is_fraud": False})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Run the Flask app
if __name__ == '__main__':
    app.run(debug=True)
