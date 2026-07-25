

'''
Created on 

Course work: 

@author: raja

Source:
    https://github.com/kactlabs/featurepreneur-db-configuration/blob/master/collection_update.py
'''

import os
import sys
from dotenv import load_dotenv
import pymongo
from datetime import date, datetime
import pymongo.errors as pymon_err
from pymongo import MongoClient

# Add parent directory to path for db module import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

def get_mongo_uri():
    
    mongo_uri = os.environ['MONGO_URI']
    # print(mongo_uri)

    return mongo_uri

F12R_MONGO_URI = get_mongo_uri()

# creating a MongoClient object  
client = MongoClient(F12R_MONGO_URI)  

# accessing the database  
DB_NAME = os.environ['DB_NAME']
database = client[DB_NAME]

def get_users():

    import pprint

    users = database['f2_user_extra']

    for post in users.find().limit(1)  :
        pprint.pprint(post)

def get_collections():

    collections = database.list_collection_names()

    for collect in collections: 
        print(collect) 

def create_unique_collection(
    collection_name,
    unique_entry_name,
    collection_dict, 
):

    new_collection = database[collection_name]

    database[collection_name].create_index([
        (unique_entry_name, pymongo.ASCENDING)
    ], unique = True)

    current_datetime = datetime.now()

    try:
        x = new_collection.insert_one(collection_dict)
        print(x)

        return True
    except pymon_err.DuplicateKeyError as e:
        # print(e)
        print('Duplicate Error')

        return False

def create_unique_course():
    """
    Create a course in k2_course collection with chapters and topics.
    Each course can have one or more chapters.
    Each chapter can have one or more topics.
    
    Structure:
    - course: course name/identifier
    - title: course title
    - description: course description
    - thumbnail: course thumbnail image path
    - chapters: list of chapters
        - id: chapter identifier
        - title: chapter title
        - topics: list of topics
            - id: topic identifier
            - title: topic title
            - videoId: video identifier
            - platform: video platform (youtube, vimeo, etc.)
    """

    current_datetime = datetime.now()
  
    course_dict = {
        "course"        : "hands-on-genai-with-csp",
        "title"         : "Hands On GenAI - With CSP",
        "description"   : "Learn LangChain from basics to advanced",
        "thumbnail"     : "/static/images/courses/learning-langchain.png",
        "chapters"      : [
            {
                "id": "chapter01",
                "title": "Hands On LangChain by CSP",
                "topics": [
                    {
                        "id": "topic01",
                        "title": "Article Summary Generator with LangChain",
                        "videoId": "kh3P4HIIFtU",
                        "platform": "youtube"
                    }
                ]
            },
            {
                "id": "chapter02",
                "title": "Vimeo Test",
                "topics": [
                    {
                        "id": "topic01",
                        "title": "Vimeo Test",
                        "videoId": "1142260793",
                        "platform": "vimeo"
                    }
                ]
            }
        ],
        "added_at"      : current_datetime, 
        "updated_at"    : current_datetime,
    }

    create_unique_collection(
        "k2_course",
        "course",
        course_dict
    )

def create_unique_user():

    current_datetime = datetime.now()
  
    user_dict = {
        "user_id"       : 120001,         
        "username"      : "user988",
        "password"      : "ToronnoHuttle78*",
        "user_roles"    : ["user"],  # Default role
        "added_at"      : current_datetime, 
        "updated_at"    : current_datetime,
    }

    create_unique_collection(
        "k2_user",
        "user_id",
        user_dict
    )

def update_existing_users_with_roles():
    """
    Update all existing users in k2_user collection to add user_roles field.
    Default role is ["user"] for users who don't have the field.
    
    Valid roles (enum): superadmin, admin, mentor, user
    Users can have multiple roles like: ["user", "mentor"]
    """
    
    users_collection = database['k2_user']
    current_datetime = datetime.now()
    
    # Update all users that don't have user_roles field
    result = users_collection.update_many(
        {"user_roles": {"$exists": False}},  # Find users without user_roles
        {
            "$set": {
                "user_roles": ["user"],  # Set default role
                "updated_at": current_datetime
            }
        }
    )
    
    print(f"Updated {result.modified_count} users with default user_roles")
    return result.modified_count

def make_user01_admin():
    """
    Add 'admin' role to user01, making them have both 'user' and 'admin' roles.
    """
    
    users_collection = database['k2_user']
    current_datetime = datetime.now()
    
    # Find user01
    user = users_collection.find_one({"username": "user01"})
    
    if not user:
        print("User 'user01' not found")
        return False
    
    # Get current roles
    current_roles = user.get('user_roles', ['user'])
    
    # Add admin role if not already present
    if 'admin' not in current_roles:
        current_roles.append('admin')
        
        # Update user with new roles
        result = users_collection.update_one(
            {"username": "user01"},
            {
                "$set": {
                    "user_roles": current_roles,
                    "updated_at": current_datetime
                }
            }
        )
        
        print(f"user01 roles updated: {current_roles}")
        return result.modified_count > 0
    else:
        print("user01 already has admin role")
        return False


def setup_course_collection_index():
    """
    Create unique index on course field in k2_course collection
    """
    try:
        database['k2_course'].create_index([
            ('course', pymongo.ASCENDING)
        ], unique=True)
        print("Created unique index on 'course' field in k2_course collection")
        return True
    except Exception as e:
        print(f"Error creating index: {e}")
        return False


def startpy():

    # get_users()

    # get_collections()

    # Setup course collection with unique index (run once)
    # setup_course_collection_index()

    # Create a sample course
    # create_unique_course()

    # create_unique_user()

    # Update existing users with user_roles field
    # update_existing_users_with_roles()


    # Make user01 an admin
    # make_user01_admin()

    pass


if __name__ == '__main__':
    startpy()