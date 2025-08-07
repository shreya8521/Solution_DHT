from flask import Flask, jsonify, render_template
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

@app.route('/lookup/<int:key>/<int:starting_node>', methods=['GET'])
def lookup_api(key, starting_node): 
    try:
        starting_service_name = f"chord-node-service-{starting_node}" 
        starting_address = f"http://{starting_service_name}.default.svc.cluster.local:8080/lookup/{key}"

        response = requests.get(starting_address, allow_redirects=True)

        if response.status_code == 200:
            return response.json()
        else:
            return jsonify({'error': f"Failed to get response"}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 400
    
@app.route('/')
def index():
    return render_template('index.html')

def main():
    app.run(host='0.0.0.0', port=8080)
    
if __name__ == '__main__':
    main()

