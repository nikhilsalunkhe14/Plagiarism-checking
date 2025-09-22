from fastapi import FastAPI, Request
from pymongo import MongoClient

app = FastAPI()

# MongoDB Connection
connection_string = "mongodb+srv://nsalunkhe22it_db_user:Nikhil0914@candid.l2zulpl.mongodb.net/testdb?retryWrites=true&w=majority"
client = MongoClient(connection_string)
db = client["candid"]
users_collection = db["users"]

@app.post("/save-user")
async def save_user(request: Request):
    data = await request.json()
    name = data.get("name")
    email = data.get("email")
    clerk_id = data.get("clerk_id")  # Pass from frontend after Clerk signup

    user = {"name": name, "email": email, "clerk_id": clerk_id}
    users_collection.insert_one(user)
    return {"message": "User saved successfully!"}
