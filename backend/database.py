import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv("MONGO_URL"))

db = client['ai_image_generator']

user = db["users"]
chats = db["chat_sessions"]
image = db["image_generations"]
