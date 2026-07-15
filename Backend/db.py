from pymongo import MongoClient
import sys

MONGO_URI = "mongodb+srv://rachepallinandini_db_user:Nandini2005@cluster0.dli41nw.mongodb.net/"
DB_NAME = "job_portal_db"

try:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    # Ping database to verify connection
    client.admin.command('ping')
    print("Successfully connected to MongoDB Atlas!")
except Exception as e:
    print(f"Error connecting to MongoDB Atlas: {e}")
    sys.exit(1)

def get_db():
    return db

def get_next_id(collection_name, start_id):
    """
    Returns the next auto-incremented integer ID for a given collection.
    Initializes the counter at start_id if not present.
    """
    counter = db['counters'].find_one({'_id': collection_name})
    if not counter:
        db['counters'].insert_one({'_id': collection_name, 'sequence_value': start_id})
        return start_id
    else:
        new_val = counter['sequence_value'] + 1
        db['counters'].update_one({'_id': collection_name}, {'$set': {'sequence_value': new_val}})
        return new_val

def seed_sample_data():
    """
    Seed initial sample data if the collections are empty.
    """
    # 1. Seed Candidates
    if db['candidates'].count_documents({}) == 0:
        db['candidates'].insert_one({
            "candidate_id": 101,
            "full_name": "Rahul Sharma",
            "email": "rahul@gmail.com",
            "phone": "9876543210",
            "qualification": "B.Tech CSE",
            "skills": "Python, Django, JavaScript",
            "experience": 2,
            "password": "rahul123"
        })
        db['counters'].update_one({'_id': 'candidates'}, {'$set': {'sequence_value': 101}}, upsert=True)
        print("Seeded sample candidate.")

    # 2. Seed Employers
    if db['employers'].count_documents({}) == 0:
        db['employers'].insert_one({
            "employer_id": 201,
            "company_name": "Infosys",
            "hr_name": "Priya Reddy",
            "email": "hr@infosys.com",
            "phone": "9988776655",
            "location": "Bangalore",
            "industry": "Information Technology",
            "password": "infosys123"
        })
        db['counters'].update_one({'_id': 'employers'}, {'$set': {'sequence_value': 201}}, upsert=True)
        print("Seeded sample employer.")

    # 3. Seed Jobs
    if db['jobs'].count_documents({}) == 0:
        db['jobs'].insert_one({
            "job_id": 301,
            "job_title": "Python Full Stack Developer",
            "company_name": "Infosys",
            "location": "Bangalore",
            "job_type": "Full Time",
            "experience_required": 2,
            "salary": 800000,
            "last_date": "2026-08-15",
            "description": "We are seeking an experienced Python developer to build web applications using Django, HTML, CSS, and JavaScript. You will collaborate with dynamic teams to deliver high quality code."
        })
        db['counters'].update_one({'_id': 'jobs'}, {'$set': {'sequence_value': 301}}, upsert=True)
        print("Seeded sample job.")

    # 4. Seed Applications
    if db['applications'].count_documents({}) == 0:
        db['applications'].insert_one({
            "application_id": 401,
            "candidate_id": 101,
            "candidate_name": "Rahul Sharma",
            "company_name": "Infosys",
            "job_title": "Python Full Stack Developer",
            "applied_date": "2026-07-15",
            "resume": "rahul_resume.pdf",
            "application_status": "Applied"
        })
        db['counters'].update_one({'_id': 'applications'}, {'$set': {'sequence_value': 401}}, upsert=True)
        print("Seeded sample application.")

    # 5. Seed Interviews
    if db['interviews'].count_documents({}) == 0:
        db['interviews'].insert_one({
            "interview_id": 501,
            "candidate_id": 101,
            "candidate_name": "Rahul Sharma",
            "company_name": "Infosys",
            "interview_date": "2026-07-25",
            "interview_time": "10:30",
            "interview_mode": "Online",
            "interview_status": "Scheduled"
        })
        db['counters'].update_one({'_id': 'interviews'}, {'$set': {'sequence_value': 501}}, upsert=True)
        print("Seeded sample interview.")

# Run seeding
seed_sample_data()
