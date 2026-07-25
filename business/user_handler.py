import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")
ID_STARTING_INDEX = int(os.getenv("ID_STARTING_INDEX", 120001))

# MongoDB client
client = AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]
users_collection = db["k_test_user"]

async def get_all_users_id():
    """
    Fetch all users with only user_id and username fields
    """
    users = []
    cursor = users_collection.find({}, {"user_id": 1, "username": 1, "_id": 0})
    
    async for user in cursor:
        users.append(user)
    
    return users

async def get_all_users_with_roles():
    """
    Fetch all users with their roles for admin dashboard
    """
    users = []
    cursor = users_collection.find(
        {},
        {"_id": 0, "user_id": 1, "username": 1, "user_roles": 1, "added_at": 1}
    )
    
    async for user in cursor:
        users.append(user)
    
    return users

async def get_all_users():
    """
    Fetch all users with userid, name, and city
    """
    users = []
    cursor = users_collection.find({}, {"_id": 0, "userid": 1, "name": 1, "city": 1})
    
    async for user in cursor:
        users.append(user)
    
    return users

async def get_user_by_id(user_id: int):
    """
    Fetch a specific user by userid
    """
    user = await users_collection.find_one(
        {"userid": user_id}, 
        {"_id": 0, "userid": 1, "name": 1, "city": 1}
    )
    return user

async def create_user(name: str, city: str):
    """
    Create a new user with auto-increment userid starting from ID_STARTING_INDEX
    """
    # Get the next userid by finding the maximum existing userid
    last_user = await users_collection.find_one(
        {}, 
        sort=[("userid", -1)]
    )
    
    # Start from ID_STARTING_INDEX if no users exist, otherwise increment from the last userid
    if not last_user or "userid" not in last_user:
        next_userid = ID_STARTING_INDEX
    else:
        next_userid = max(last_user["userid"] + 1, ID_STARTING_INDEX)
    
    user_doc = {
        "userid": next_userid,
        "name": name,
        "city": city
    }
    
    await users_collection.insert_one(user_doc)
    return next_userid

async def update_user(user_id: int, update_data: dict):
    """
    Update an existing user
    """
    if not update_data:
        return False
    
    result = await users_collection.update_one(
        {"userid": user_id},
        {"$set": update_data}
    )
    
    return result.modified_count > 0

async def delete_user(user_id: int):
    """
    Delete a user by userid
    """
    result = await users_collection.delete_one({"userid": user_id})
    return result.deleted_count > 0