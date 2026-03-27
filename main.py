import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Backend URL - this will be the Cloud Service Mesh hostname
# BACKEND_URL = os.environ.get('BACKEND_URL', 'http://backend.mesh')
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://hat-demo-be')

@app.route('/')
def index():
    return render_template('index.html', backend_url=BACKEND_URL)

# --- NEW PROXY ROUTE ---
@app.route('/debug/fetch', methods=['GET', 'POST'])
def debug_fetch():
    target_url = request.args.get('location')
    
    # 1. Catch missing target URLs immediately
    if not target_url:
        return jsonify({"error": "Missing 'location' query parameter"}), 400

    try:
        # 2. Dynamically route POST vs GET
        if request.method == 'POST':
            # Safely grab the incoming JSON payload (defaults to {} if empty)
            payload = request.get_json(silent=True) or {}
            response = requests.post(target_url, json=payload)
        else:
            response = requests.get(target_url)
            
        # 3. Return the exact status code from the backend, even if it's an error like 404
        try:
            return jsonify(response.json()), response.status_code
        except ValueError:
            # Fallback if the backend returns an HTML error page (like a 500) instead of JSON
            return response.text, response.status_code
            
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Proxy fetch failed: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))