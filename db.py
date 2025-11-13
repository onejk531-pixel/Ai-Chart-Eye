from motor.motor_asyncio import AsyncIOMotorClient
import os
MONGO_URI = os.getenv('MONGO_URI','mongodb://localhost:27017/chartscanner')
client = AsyncIOMotorClient(MONGO_URI)
def get_db():
    return client.get_default_database()
