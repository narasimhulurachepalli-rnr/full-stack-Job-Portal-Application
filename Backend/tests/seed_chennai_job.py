from pymongo import MongoClient
import sys

MONGO_URI = "mongodb+srv://rachepallinandini_db_user:Nandini2005@cluster0.dli41nw.mongodb.net/"
DB_NAME = "job_portal_db"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Insert a job in Chennai
job_id = 302
if db['jobs'].count_documents({'location': 'Chennai'}) == 0:
    db['jobs'].insert_one({
        "job_id": job_id,
        "job_title": "Python Developer",
        "company_name": "TCS",
        "location": "Chennai",
        "job_type": "Full Time",
        "experience_required": 1,
        "salary": 600000,
        "last_date": "2026-09-30",
        "description": "Looking for a Python Developer in Chennai with 1+ year of experience. Must know Python, basic SQL, and web technologies."
    })
    print("Successfully inserted Chennai job opening!")
else:
    print("Chennai job opening already exists.")
