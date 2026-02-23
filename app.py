"""
Flask Web Application — Phone Number Lookup
============================================
Web server that provides a UI and API for looking up
Indian mobile number information.
"""

from flask import Flask, render_template, request, jsonify
from phone_lookup import lookup

app = Flask(__name__)


@app.route("/")
def index():
    """Serve the main search page."""
    return render_template("index.html")


@app.route("/api/lookup", methods=["POST"])
def api_lookup():
    """
    API endpoint to look up phone number info.
    Expects JSON: { "number": "+919876543210" }
    Returns JSON with carrier, location, country, etc.
    """
    data = request.get_json(silent=True)

    if not data or not data.get("number"):
        return jsonify({"error": "Please provide a phone number."}), 400

    number = data["number"].strip()
    if not number:
        return jsonify({"error": "Please provide a phone number."}), 400

    try:
        result = lookup(number)
        return jsonify({"success": True, "data": result})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500


if __name__ == "__main__":
    print("\n  📱  Phone Lookup Web App")
    print("  ────────────────────────")
    print("  Running at: http://localhost:5000\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
