import time
from collections import defaultdict
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN_USAGE_DB = defaultdict(list)
RATE_LIMIT_MAX = 50
TIME_WINDOW_SEC = 60

@app.route('/v1/engines/copilot-codex/completions', methods=['POST'])
def copilot_endpoint():
    # Allow the simulation engine to clear memory between tests
    if request.headers.get("X-Reset-State") == "True":
        TOKEN_USAGE_DB.clear()
        return jsonify({"status": "Memory Cleared"}), 200

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "Bad credentials formatting"}), 401
        
    token = auth_header.split(" ")[1]
    now = time.time()
    
    TOKEN_USAGE_DB[token] = [t for t in TOKEN_USAGE_DB[token] if now - t < TIME_WINDOW_SEC]
    if len(TOKEN_USAGE_DB[token]) >= RATE_LIMIT_MAX:
        return jsonify({"error": "HTTP 429 Too Many Requests"}), 429
        
    TOKEN_USAGE_DB[token].append(now)
    time.sleep(0.075) 
    
    return jsonify({"choices": [{"text": "success"}], "status": "authorized"}), 200

if __name__ == '__main__':
    app.run(port=8080, debug=False)