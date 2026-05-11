from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np
import os
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Load the trained model
model_path = 'fraud_detection_model.pkl'  # Update this path if needed

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        logger.info("Prediction request received")
        
        # Load the model
        if not os.path.exists(model_path):
            logger.error(f"Model file not found: {model_path}")
            return render_template('error.html', error=f"Model file not found: {model_path}")
        
        try:
            logger.info("Loading model...")
            model = pickle.load(open(model_path, 'rb'))
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return render_template('error.html', error=f"Failed to load model: {e}")
        
        # Get input values from form
        try:
            transaction_type = int(request.form['type'])
            amount = float(request.form['amount'])
            old_balance = float(request.form['oldbalance'])
            new_balance = float(request.form['newbalance'])
            logger.info(f"Input values: type={transaction_type}, amount={amount}, old_balance={old_balance}, new_balance={new_balance}")
        except Exception as e:
            logger.error(f"Error processing form data: {e}")
            return render_template('error.html', error=f"Invalid form data: {e}")
        
        # Make prediction
        try:
            features = np.array([[transaction_type, amount, old_balance, new_balance]])
            logger.info(f"Input features shape: {features.shape}")
            prediction = model.predict(features)
            logger.info(f"Raw prediction result: {prediction}, type: {type(prediction[0])}")
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return render_template('error.html', error=f"Prediction failed: {e}")
        
        # Handle the prediction result properly based on its type
        if isinstance(prediction[0], (int, np.integer)):
            result = "Fraud" if prediction[0] == 1 else "No Fraud"
        else:
            result = prediction[0]
            
        logger.info(f"Final prediction: {result}")
        
        return render_template('result.html', 
                              prediction=result,
                              transaction_type=get_transaction_type(transaction_type),
                              amount=amount,
                              old_balance=old_balance,
                              new_balance=new_balance)
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return render_template('error.html', error=str(e))

def get_transaction_type(type_code):
    types = {
        1: "CASH_OUT",
        2: "PAYMENT",
        3: "CASH_IN",
        4: "TRANSFER",
        5: "DEBIT"
    }
    return types.get(type_code, "Unknown")

# Create a test model that can predict both fraud and non-fraud
def create_test_model():
    """Create a simple test model that sometimes predicts fraud"""
    from sklearn.tree import DecisionTreeClassifier
    import numpy as np
    
    # Sample training data - deliberately set to make some cases fraudulent
    X = np.array([
        [1, 1000, 5000, 4000],    # Type 1, small amount - Not Fraud
        [1, 50000, 10000, 0],     # Type 1, large amount emptying account - Fraud
        [2, 2000, 10000, 8000],   # Type 2, normal payment - Not Fraud
        [3, 3000, 5000, 8000],    # Type 3, cash in - Not Fraud
        [4, 20000, 50000, 30000], # Type 4, large transfer - Not Fraud
        [4, 50000, 50000, 0],     # Type 4, emptying account - Fraud
        [5, 1000, 5000, 4000],    # Type 5, small debit - Not Fraud 
    ])
    
    y = np.array(["No Fraud", "Fraud", "No Fraud", "No Fraud", "No Fraud", "Fraud", "No Fraud"])
    
    # Train a simple model
    model = DecisionTreeClassifier(random_state=42)
    model.fit(X, y)
    
    # Save the model
    with open('fraud_detection_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("New test model created that can predict both fraud and non-fraud cases")
    return model

# Create templates directory and files if they don't exist
def create_templates():
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Create index.html
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html>
<head>
    <title>Online Fraud Detection</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            padding: 40px;
            background-color: #f5f5f5;
        }
        .form-container {
            max-width: 600px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h1 {
            text-align: center;
            margin-bottom: 30px;
            color: #333;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="form-container">
            <h1>Online Payment Fraud Detection</h1>
            <form action="/predict" method="post">
                <div class="mb-3">
                    <label for="type" class="form-label">Transaction Type:</label>
                    <select class="form-select" id="type" name="type" required>
                        <option value="" disabled selected>Select transaction type</option>
                        <option value="1">CASH OUT</option>
                        <option value="2">PAYMENT</option>
                        <option value="3">CASH IN</option>
                        <option value="4">TRANSFER</option>
                        <option value="5">DEBIT</option>
                    </select>
                </div>
                
                <div class="mb-3">
                    <label for="amount" class="form-label">Amount:</label>
                    <input type="number" class="form-control" id="amount" name="amount" step="0.01" required>
                </div>
                
                <div class="mb-3">
                    <label for="oldbalance" class="form-label">Old Balance:</label>
                    <input type="number" class="form-control" id="oldbalance" name="oldbalance" step="0.01" required>
                </div>
                
                <div class="mb-3">
                    <label for="newbalance" class="form-label">New Balance:</label>
                    <input type="number" class="form-control" id="newbalance" name="newbalance" step="0.01" required>
                </div>
                
                <div class="d-grid">
                    <button type="submit" class="btn btn-primary">Detect Fraud</button>
                </div>
            </form>
        </div>
    </div>
</body>
</html>''')
    
    # Create result.html - Using "Rs." instead of Rupee symbol
    with open('templates/result.html', 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html>
<head>
    <title>Fraud Detection Result</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            padding: 40px;
            background-color: #f5f5f5;
        }
        .result-container {
            max-width: 600px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h1, h2 {
            text-align: center;
            margin-bottom: 30px;
            color: #333;
        }
        .fraud {
            color: #dc3545;
            font-weight: bold;
        }
        .no-fraud {
            color: #28a745;
            font-weight: bold;
        }
        .details {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="result-container">
            <h1>Fraud Detection Result</h1>
            
            <h2 class="{% if prediction == 'Fraud' %}fraud{% else %}no-fraud{% endif %}">
                {{ prediction }}
            </h2>
            
            <div class="details">
                <h3>Transaction Details:</h3>
                <p><strong>Transaction Type:</strong> {{ transaction_type }}</p>
                <p><strong>Amount:</strong> Rs.{{ amount }}</p>
                <p><strong>Old Balance:</strong> Rs.{{ old_balance }}</p>
                <p><strong>New Balance:</strong> Rs.{{ new_balance }}</p>
            </div>
            
            <div class="d-grid mt-4">
                <a href="/" class="btn btn-primary">Check Another Transaction</a>
            </div>
        </div>
    </div>
</body>
</html>''')
    
    # Create error.html
    with open('templates/error.html', 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html>
<html>
<head>
    <title>Error</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {
            padding: 40px;
            background-color: #f5f5f5;
        }
        .error-container {
            max-width: 600px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h1 {
            text-align: center;
            margin-bottom: 30px;
            color: #dc3545;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="error-container">
            <h1>Error</h1>
            <div class="alert alert-danger">
                {{ error }}
            </div>
            <div class="d-grid">
                <a href="/" class="btn btn-primary">Go Back</a>
            </div>
        </div>
    </div>
</body>
</html>''')

# Create requirements.txt file
def create_requirements():
    with open('requirements.txt', 'w', encoding='utf-8') as f:
        f.write('''flask>=2.0.1
numpy>=1.21.0
pandas>=1.3.0
scikit-learn>=0.24.2
pickle-mixin>=1.0.2
''')

if __name__ == '__main__':
    create_templates()
    create_requirements()
    print("Templates and requirements.txt created successfully!")
    
    # Uncomment the line below to create a test model that can predict both fraud and non-fraud
    # create_test_model()
    
    # Test if model exists
    if not os.path.exists(model_path):
        print(f"WARNING: Model file not found: {model_path}")
        print("Please make sure your model file is in the correct location.")
        print("Creating a test model...")
        create_test_model()
    else:
        print(f"Model file found: {model_path}")
        
        # Test loading the model
        try:
            test_model = pickle.load(open(model_path, 'rb'))
            print("Model loaded successfully for testing")
            
            # Test various inputs to see if any produce "Fraud"
            test_inputs = [
                [1, 10000, 15000, 5000],    # Cash out with large amount
                [4, 50000, 60000, 10000],   # Transfer with large amount
                [5, 20000, 30000, 10000],   # Debit with large amount
                [1, 999999, 1000000, 0],    # Cash out emptying account
                [4, 50000, 50000, 0],       # Transfer emptying account
                [1, 50000, 10000, 0]        # Match a known fraud case from test model
            ]
            
            print("\nTesting model predictions:")
            for i, test_input in enumerate(test_inputs):
                test_pred = test_model.predict(np.array([test_input]))
                print(f"Test {i+1} input: {test_input}, prediction: {test_pred}")
                
            # If none of the test cases predict fraud, suggest creating a new test model
            if all(pred != "Fraud" for pred in [test_model.predict(np.array([test_input]))[0] for test_input in test_inputs]):
                print("\nAll test cases predicted 'No Fraud'. Consider creating a new test model with:")
                print("create_test_model()")
        except Exception as e:
            print(f"ERROR: Failed to load model: {e}")
            print("Creating a test model...")
            create_test_model()
    
    app.run(debug=True)