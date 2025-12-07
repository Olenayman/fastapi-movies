import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "moviesDB")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "movies")

client = AsyncIOMotorClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
db = client[DB_NAME]
movies_collection = db[COLLECTION_NAME]