from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv
from flask_cors import CORS

load_dotenv()

app = Flask(__name__, template_folder='../frontend/templates')

CORS(app, resources={r"/*": {"origins": "*"}})

# MongoDB Atlas Connection
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("MONGO_URI is not set in .env file!")

# Connect to MongoDB Atlas
client = MongoClient(MONGO_URI, 
                    tls=True, 
                    tlsAllowInvalidCertificates=False)

db = client["todo_db"]                    # Database name
todos_collection = db["todos"]            # Collection name

# Serve Frontend
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():
    try:
        data = request.get_json()
        print("📥 Received Data:", data)

        item_name = data.get('itemName')
        item_description = data.get('itemDescription', '')

        if not item_name:
            return jsonify({"success": False, "error": "itemName is required"}), 400

        todo_item = {
            "itemName": item_name.strip(),
            "itemDescription": item_description.strip(),
        }

        result = todos_collection.insert_one(todo_item)

        return jsonify({
            "success": True,
            "message": "Task added successfully!",
            "id": str(result.inserted_id)
        }), 201

    except Exception as e:
        print("❌ MongoDB Error:", str(e))
        return jsonify({"success": False, "error": "Database connection failed"}), 500


@app.route('/gettodos', methods=['GET'])
def get_todos():
    todos = list(todos_collection.find({}, {"_id": 0}).sort("createdAt", -1))
    return jsonify({"success": True, "todos": todos})


if __name__ == '__main__':
    print("🚀 ToDoApp Running on http://127.0.0.1:8000")
    print("🌐 Connected to MongoDB Atlas")
    app.run(debug=True, port=8000)