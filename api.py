# api.py
from flask import Flask, request, jsonify, render_template
from src.inference import predict_comment

app = Flask(__name__)

# Route for the simple Web UI
@app.route('/')
def index():
    # You will create a simple index.html file to host the form
    return render_template('index.html')

# API endpoint that the JavaScript will call
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    comment = data.get('comment', '')

    if not comment:
        return jsonify({"result": "error", "message": "No comment provided."}), 400
    
    # Call your core prediction function
    prediction_result = predict_comment(comment)

    # The predict_comment function should be updated to return a structured dictionary
    # e.g., {'label': 'abusive', 'confidence': 0.98} 
    
    # For now, let's assume predict_comment returns only the label string ('abusive', 'non-abusive', 'uncertain')
    
    # We will refine the output here based on the desired restriction logic
    if prediction_result == 'abusive':
        return jsonify({
            "status": "ABUSIVE",
            "message": "Content Restricted: This text contains highly inappropriate language.",
            "block_post": True # Signal to the frontend to block the submission
        })
    elif prediction_result == 'uncertain':
        return jsonify({
            "status": "UNCERTAIN",
            "message": "Warning: This message contains sensitive language. Review before sending.",
            "block_post": False # Allow submission after user acknowledges warning (Optional)
        })
    else:
        return jsonify({
            "status": "CLEAN",
            "message": "Message is clear.",
            "block_post": False
        })

if __name__ == '__main__':
    # You will need to create a 'templates' folder and place index.html inside it
    app.run(debug=True, port=5000)