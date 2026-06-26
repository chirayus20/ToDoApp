from flask import Flask, request, jsonify, render_template, redirect, url_for
from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv
from flask_cors import CORS

# Load .env from backend folder
load_dotenv(dotenv_path='../backend/.env')

app = Flask(__name__, template_folder='templates')

CORS(app)

# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("MONGO_URI is not set in .env file!")

client = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=False)
db = client["todo_db"]
todos_collection = db["todos"]

# Home Page
@app.route('/')
def index():
    return render_template('index.html')


# Submit Todo (Simple Form Style)
@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():
    try:
        # Form data from HTML
        item_name = request.form.get('itemName')
        item_description = request.form.get('itemDescription', '')

        if not item_name:
            return render_template('index.html', error="Item Name is required!")

        todo_item = {
            "itemName": item_name.strip(),
            "itemDescription": item_description.strip(),
            "createdAt": datetime.utcnow(),
            "completed": False
        }

        result = todos_collection.insert_one(todo_item)

        print(f"✅ Task Added: {item_name}")

        # Redirect after success (PRG Pattern)
        return redirect(url_for('index'))

    except Exception as e:
        print("❌ Error:", str(e))
        return render_template('index.html', error="Something went wrong. Please try again.")


# Optional: Get all todos (for future use)
@app.route('/gettodos', methods=['GET'])
def get_todos():
    todos = list(todos_collection.find({}, {"_id": 0}).sort("createdAt", -1))
    return jsonify({"success": True, "todos": todos})


if __name__ == '__main__':
    print("🚀 ToDoApp Running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)