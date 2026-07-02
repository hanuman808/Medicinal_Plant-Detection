from pymongo import MongoClient
import certifi

MONGO_URL = "mongodb+srv://hanumanbavane2565_db_user:Password%401234@cluster0.cy6jq0n.mongodb.net/?appName=Cluster0"




client = MongoClient(
    MONGO_URL,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=5000
)

db = client["plant_ai"]
users_collection = db["users"]
contacts_collection = db["contacts"]