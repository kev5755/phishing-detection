
# This code is intended to be run in a separate Python environment, NOT in Google Colab.
# Modified for Hugging Face Spaces deployment

from flask import Flask, request, render_template_string
import joblib
import os

# Define the paths where you saved your model and vectorizer
# Assuming app.py is in the same directory as the model and vectorizer files
MODEL_FILENAME = 'trained_phishing_model.pkl'
VECTORIZER_FILENAME = 'tfidf_vectorizer.pkl'

# Construct the full paths to the model and vectorizer
# This assumes the script is run from the directory containing the files
MODEL_PATH = os.path.join(os.path.dirname(__file__), MODEL_FILENAME)
VECTORIZER_PATH = os.path.join(os.path.dirname(__file__), VECTORIZER_FILENAME)


# Load the trained model and vectorizer
try:
    model = joblib.load(MODEL_PATH)
    tfidf_vectorizer = joblib.load(VECTORIZER_PATH)
    print("Model and vectorizer loaded successfully.")
except FileNotFoundError:
    print(f"Error: Make sure '{MODEL_FILENAME}' and '{VECTORIZER_FILENAME}' are in the same directory as '{os.path.basename(__file__)}'.")
    model = None
    tfidf_vectorizer = None
except Exception as e:
    print(f"An error occurred while loading the model or vectorizer: {e}")
    model = None
    tfidf_vectorizer = None


app = Flask(__name__)

# Simple HTML template for the web page - Corrected formatting
HTML_TEMPLATE = """
<!doctype html>
<html>
<head><title>Phishing Detector</title></head>
<body>
  <h1>Phishing Email Detector</h1>
  <form method="post">
    <textarea name="email_text" rows="10" cols="50" placeholder="Enter email text here"></textarea><br><br>
    <input type="submit" value="Predict">
  </form>
  {% if prediction is not none %}
    <h2>Prediction: {{ prediction }}</h2>
  {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    prediction = None
    if request.method == 'POST':
        if model and tfidf_vectorizer:
            email_text = request.form['email_text']
            # Preprocess and vectorize the input text (you might need more sophisticated preprocessing)
            email_vectorized = tfidf_vectorizer.transform([email_text])
            # Make prediction
            pred = model.predict(email_vectorized)
            prediction = "PHISHING" if pred[0] == 1 else "NOT PHISHING"
        else:
            prediction = "Error: Model or vectorizer not loaded."

    return render_template_string(HTML_TEMPLATE, prediction=prediction)

# Note: The app.run() block is removed for Hugging Face Spaces deployment.
# The Space environment will handle running the Flask application.
