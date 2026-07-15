import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("==================================================")
    print("TalentSphere Backend API Test Suite")
    print("==================================================")
    
    # 1. Test Admin Login
    print("\n[TEST 1] Admin Login...")
    payload = {"email": "admin@jobportal.com", "password": "admin123"}
    r = requests.post(f"{BASE_URL}/admin/login/", json=payload)
    if r.status_code == 200:
        print("PASS: Admin login successful.")
    else:
        print(f"FAIL: Admin login failed. Status: {r.status_code}, Body: {r.text}")
        sys.exit(1)

    # 2. Test Get Candidates
    print("\n[TEST 2] GET Candidates...")
    r = requests.get(f"{BASE_URL}/candidates/")
    if r.status_code == 200:
        candidates = r.json()
        print(f"PASS: Found {len(candidates)} candidates in system.")
    else:
        print(f"FAIL: GET Candidates failed. Status: {r.status_code}")
        sys.exit(1)

    # 3. Test Add Candidate
    print("\n[TEST 3] POST Candidate Add...")
    import time
    timestamp = int(time.time())
    cand_email = f"testcand_{timestamp}@gmail.com"
    new_cand = {
        "full_name": "Test Candidate",
        "email": cand_email,
        "phone": "9999988888",
        "qualification": "M.Tech CSE",
        "skills": "Python, Django, AWS",
        "experience": 4,
        "password": "testpass123"
    }
    r = requests.post(f"{BASE_URL}/candidates/add/", json=new_cand)
    if r.status_code == 201:
        created_cand = r.json()
        cand_id = created_cand['candidate_id']
        print(f"PASS: Candidate created successfully. candidate_id: {cand_id}")
    else:
        print(f"FAIL: Add Candidate failed. Status: {r.status_code}, Body: {r.text}")
        sys.exit(1)

    # 4. Test Update Candidate
    print("\n[TEST 4] PUT Candidate Update...")
    update_cand = {
        "full_name": "Test Candidate Updated",
        "experience": 5
    }
    r = requests.put(f"{BASE_URL}/candidates/update/{cand_id}/", json=update_cand)
    if r.status_code == 200:
        updated = r.json()
        print(f"PASS: Candidate updated. Name: {updated['full_name']}, Exp: {updated['experience']}")
    else:
        print(f"FAIL: Candidate Update failed. Status: {r.status_code}")
        sys.exit(1)

    # 5. Test Employer Add
    print("\n[TEST 5] POST Employer Add...")
    emp_email = f"hr_{timestamp}@testcorp.com"
    new_emp = {
        "company_name": "TestCorp",
        "hr_name": "HR Manager",
        "email": emp_email,
        "phone": "8888877777",
        "location": "Pune",
        "industry": "Software Services",
        "password": "hrpassword123"
    }
    r = requests.post(f"{BASE_URL}/employers/add/", json=new_emp)
    if r.status_code == 201:
        created_emp = r.json()
        emp_id = created_emp['employer_id']
        print(f"PASS: Employer created. employer_id: {emp_id}")
    else:
        print(f"FAIL: Add Employer failed. Status: {r.status_code}, Body: {r.text}")
        sys.exit(1)

    # 6. Test Job Add
    print("\n[TEST 6] POST Job Add...")
    new_job = {
        "job_title": "Django Backend Dev",
        "company_name": "TestCorp",
        "location": "Pune",
        "job_type": "Full Time",
        "experience_required": 3,
        "salary": 900000,
        "last_date": "2026-10-31",
        "description": "We need a Python developer who knows Django REST frameworks."
    }
    r = requests.post(f"{BASE_URL}/jobs/add/", json=new_job)
    if r.status_code == 201:
        created_job = r.json()
        job_id = created_job['job_id']
        print(f"PASS: Job created. job_id: {job_id}")
    else:
        print(f"FAIL: Job Posting failed. Status: {r.status_code}")
        sys.exit(1)

    # 7. Test Get Recommendations
    print("\n[TEST 7] GET Job Recommendations...")
    r = requests.get(f"{BASE_URL}/jobs/?recommended_for_candidate_id={cand_id}")
    if r.status_code == 200:
        recs = r.json()
        print(f"PASS: Found {len(recs)} recommended jobs matching candidate skills.")
    else:
        print(f"FAIL: GET Recommendations failed. Status: {r.status_code}")
        sys.exit(1)

    # 8. Clean up tests (DELETE created candidate, employer, and job)
    print("\n[CLEANUP] Deleting test records...")
    
    # Delete job
    r_job = requests.delete(f"{BASE_URL}/jobs/delete/{job_id}/")
    # Delete employer
    r_emp = requests.delete(f"{BASE_URL}/employers/delete/{emp_id}/")
    # Delete candidate
    r_cand = requests.delete(f"{BASE_URL}/candidates/delete/{cand_id}/")
    
    if r_job.status_code == 200 and r_emp.status_code == 200 and r_cand.status_code == 200:
        print("PASS: Cleanup of test records completed successfully.")
    else:
        print(f"FAIL: Cleanup encountered issues. Job: {r_job.status_code}, Employer: {r_emp.status_code}, Candidate: {r_cand.status_code}")

    print("\n==================================================")
    print("ALL API TESTS COMPLETED SUCCESSFULLY!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
