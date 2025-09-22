from flask import Flask, request, jsonify
from pymongo import MongoClient

app = Flask(__name__)

# MongoDB connection
connection_string = "mongodb+srv://nsalunkhe22it_db_user:Nikhil0914test@candid.l2zulpl.mongodb.net/testdb?retryWrites=true&w=majority"
client = MongoClient(connection_string)
db = client["testdb"]
users_collection = db["users"]

@app.route('/api/save-user', methods=['POST'])
def save_user():
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    users_collection.insert_one(data)
    return jsonify({"message": "User saved successfully"}), 201

if __name__ == "__main__":
    app.run(port=5000, debug=True)
