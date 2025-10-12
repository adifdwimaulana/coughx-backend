from pymongo import MongoClient
import os

from dotenv import load_dotenv
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
print("MONGO_URI:", MONGO_URI)
client = MongoClient(MONGO_URI)
db = client["coughx-db"]