from pymongo import MongoClient
from app.core.config import settings

mongo_uri = settings.MONGO_URI
client = MongoClient(mongo_uri)
db = client[settings.MONGO_DB_NAME]
