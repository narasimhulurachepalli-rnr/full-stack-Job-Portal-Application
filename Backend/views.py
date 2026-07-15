import os
from django.conf import settings
from django.http import JsonResponse, FileResponse
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .db import get_db, get_next_id

# Connect to database
db = get_db()

# --- ADMIN AUTH ---
@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def admin_login(request):
    print(">>> admin_login API called!")
    data = request.data
    email = data.get('email')
    password = data.get('password')
    if email == "admin@jobportal.com" and password == "admin123":
        return Response({
            "message": "Admin login successful",
            "role": "admin",
            "email": email
        }, status=status.HTTP_200_OK)
    return Response({"error": "Invalid Admin credentials"}, status=status.HTTP_401_UNAUTHORIZED)


# --- MODULE 1: CANDIDATE MANAGEMENT ---

@api_view(['GET', 'POST'])
def candidate_list_create(request):
    if request.method == 'GET':
        # Retrieve all candidates
        candidates = list(db['candidates'].find({}, {'_id': 0}))
        return Response(candidates, status=status.HTTP_200_OK)
        
    elif request.method == 'POST':
        # Add a candidate
        data = request.data
        email = data.get('email')
        
        # Check if email already exists
        if db['candidates'].find_one({'email': email}):
            return Response({"error": "Candidate with this email already exists"}, status=status.HTTP_400_BAD_REQUEST)
            
        candidate_id = get_next_id('candidates', 101)
        candidate = {
            "candidate_id": candidate_id,
            "full_name": data.get('full_name'),
            "email": email,
            "phone": data.get('phone'),
            "qualification": data.get('qualification'),
            "skills": data.get('skills'),
            "experience": int(data.get('experience', 0)),
            "password": data.get('password')
        }
        db['candidates'].insert_one(candidate)
        
        # Remove _id and password from response
        candidate_res = candidate.copy()
        candidate_res.pop('_id', None)
        candidate_res.pop('password', None)
        return Response(candidate_res, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
def candidate_detail(request, id):
    try:
        candidate_id = int(id)
    except ValueError:
        return Response({"error": "Invalid candidate ID"}, status=status.HTTP_400_BAD_REQUEST)
        
    candidate = db['candidates'].find_one({'candidate_id': candidate_id})
    if not candidate:
        return Response({"error": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        data = request.data
        update_fields = {}
        for field in ['full_name', 'email', 'phone', 'qualification', 'skills', 'experience', 'password']:
            if field in data:
                if field == 'experience':
                    try:
                        update_fields[field] = int(data[field])
                    except ValueError:
                        pass
                else:
                    update_fields[field] = data[field]
                    
        db['candidates'].update_one({'candidate_id': candidate_id}, {'$set': update_fields})
        updated_candidate = db['candidates'].find_one({'candidate_id': candidate_id}, {'_id': 0})
        return Response(updated_candidate, status=status.HTTP_200_OK)
        
    elif request.method == 'DELETE':
        db['candidates'].delete_one({'candidate_id': candidate_id})
        return Response({"message": "Candidate deleted successfully"}, status=status.HTTP_200_OK)

@api_view(['POST'])
def candidate_login(request):
    data = request.data
    email = data.get('email')
    password = data.get('password')
    candidate = db['candidates'].find_one({'email': email, 'password': password}, {'_id': 0})
    if candidate:
        return Response({
            "message": "Candidate login successful",
            "role": "candidate",
            "user": candidate
        }, status=status.HTTP_200_OK)
    return Response({"error": "Invalid Candidate credentials"}, status=status.HTTP_401_UNAUTHORIZED)


# --- MODULE 2: EMPLOYER MANAGEMENT ---

@api_view(['GET', 'POST'])
def employer_list_create(request):
    if request.method == 'GET':
        employers = list(db['employers'].find({}, {'_id': 0}))
        return Response(employers, status=status.HTTP_200_OK)
        
    elif request.method == 'POST':
        data = request.data
        email = data.get('email')
        
        if db['employers'].find_one({'email': email}):
            return Response({"error": "Employer with this email already exists"}, status=status.HTTP_400_BAD_REQUEST)
            
        employer_id = get_next_id('employers', 201)
        employer = {
            "employer_id": employer_id,
            "company_name": data.get('company_name'),
            "hr_name": data.get('hr_name'),
            "email": email,
            "phone": data.get('phone'),
            "location": data.get('location'),
            "industry": data.get('industry'),
            "password": data.get('password', 'employer123')  # Default password if none provided
        }
        db['employers'].insert_one(employer)
        employer_res = employer.copy()
        employer_res.pop('_id', None)
        return Response(employer_res, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
def employer_detail(request, id):
    try:
        employer_id = int(id)
    except ValueError:
        return Response({"error": "Invalid employer ID"}, status=status.HTTP_400_BAD_REQUEST)
        
    employer = db['employers'].find_one({'employer_id': employer_id})
    if not employer:
        return Response({"error": "Employer not found"}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        data = request.data
        update_fields = {}
        for field in ['company_name', 'hr_name', 'email', 'phone', 'location', 'industry', 'password']:
            if field in data:
                update_fields[field] = data[field]
                
        db['employers'].update_one({'employer_id': employer_id}, {'$set': update_fields})
        updated_employer = db['employers'].find_one({'employer_id': employer_id}, {'_id': 0})
        return Response(updated_employer, status=status.HTTP_200_OK)
        
    elif request.method == 'DELETE':
        db['employers'].delete_one({'employer_id': employer_id})
        return Response({"message": "Employer deleted successfully"}, status=status.HTTP_200_OK)

@api_view(['POST'])
def employer_login(request):
    data = request.data
    email = data.get('email')
    password = data.get('password')
    employer = db['employers'].find_one({'email': email, 'password': password}, {'_id': 0})
    if employer:
        return Response({
            "message": "Employer login successful",
            "role": "employer",
            "user": employer
        }, status=status.HTTP_200_OK)
    return Response({"error": "Invalid Employer credentials"}, status=status.HTTP_401_UNAUTHORIZED)


# --- MODULE 3: JOB MANAGEMENT ---

@api_view(['GET', 'POST'])
def job_list_create(request):
    if request.method == 'GET':
        query = {}
        
        # Search filter (title, company, or location)
        search = request.GET.get('search')
        if search:
            query['$or'] = [
                {'job_title': {'$regex': search, '$options': 'i'}},
                {'company_name': {'$regex': search, '$options': 'i'}},
                {'location': {'$regex': search, '$options': 'i'}}
            ]
            
        # Specific filters
        location = request.GET.get('location')
        if location:
            query['location'] = {'$regex': location, '$options': 'i'}
            
        job_type = request.GET.get('job_type')
        if job_type:
            query['job_type'] = job_type
            
        min_salary = request.GET.get('min_salary')
        if min_salary:
            try:
                query['salary'] = {'$gte': int(min_salary)}
            except ValueError:
                pass
                
        company_name = request.GET.get('company_name')
        if company_name:
            query['company_name'] = company_name

        # Job Recommendations (Bonus)
        candidate_id_rec = request.GET.get('recommended_for_candidate_id')
        if candidate_id_rec:
            try:
                candidate = db['candidates'].find_one({'candidate_id': int(candidate_id_rec)})
                if candidate:
                    # Recommendation logic based on skill overlap & max experience required
                    skills = [s.strip().lower() for s in candidate.get('skills', '').split(',') if s.strip()]
                    exp = int(candidate.get('experience', 0))
                    
                    # Create matching parameters
                    rec_query = {
                        'experience_required': {'$lte': exp}
                    }
                    if skills:
                        # Match jobs where title or skills match candidate skills
                        rec_query['$or'] = [
                            {'job_title': {'$regex': '|'.join(skills), '$options': 'i'}},
                            {'description': {'$regex': '|'.join(skills), '$options': 'i'}}
                        ]
                    jobs = list(db['jobs'].find(rec_query, {'_id': 0}))
                    return Response(jobs, status=status.HTTP_200_OK)
            except Exception as e:
                print(f"Error serving recommendations: {e}")
        
        jobs = list(db['jobs'].find(query, {'_id': 0}))
        return Response(jobs, status=status.HTTP_200_OK)
        
    elif request.method == 'POST':
        data = request.data
        job_id = get_next_id('jobs', 301)
        job = {
            "job_id": job_id,
            "job_title": data.get('job_title'),
            "company_name": data.get('company_name'),
            "location": data.get('location'),
            "job_type": data.get('job_type'),
            "experience_required": int(data.get('experience_required', 0)),
            "salary": int(data.get('salary', 0)),
            "last_date": data.get('last_date'),
            "description": data.get('description', 'No description provided.')
        }
        db['jobs'].insert_one(job)
        job_res = job.copy()
        job_res.pop('_id', None)
        return Response(job_res, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
def job_detail(request, id):
    try:
        job_id = int(id)
    except ValueError:
        return Response({"error": "Invalid job ID"}, status=status.HTTP_400_BAD_REQUEST)
        
    job = db['jobs'].find_one({'job_id': job_id})
    if not job:
        return Response({"error": "Job not found"}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        data = request.data
        update_fields = {}
        for field in ['job_title', 'company_name', 'location', 'job_type', 'experience_required', 'salary', 'last_date', 'description']:
            if field in data:
                if field in ['experience_required', 'salary']:
                    try:
                        update_fields[field] = int(data[field])
                    except ValueError:
                        pass
                else:
                    update_fields[field] = data[field]
                    
        db['jobs'].update_one({'job_id': job_id}, {'$set': update_fields})
        updated_job = db['jobs'].find_one({'job_id': job_id}, {'_id': 0})
        return Response(updated_job, status=status.HTTP_200_OK)
        
    elif request.method == 'DELETE':
        db['jobs'].delete_one({'job_id': job_id})
        return Response({"message": "Job deleted successfully"}, status=status.HTTP_200_OK)


# --- MODULE 4: JOB APPLICATION MANAGEMENT ---

@api_view(['GET', 'POST'])
def application_list_create(request):
    if request.method == 'GET':
        query = {}
        
        # Filters
        candidate_id = request.GET.get('candidate_id')
        if candidate_id:
            try:
                query['candidate_id'] = int(candidate_id)
            except ValueError:
                pass
                
        company_name = request.GET.get('company_name')
        if company_name:
            query['company_name'] = company_name
            
        applications = list(db['applications'].find(query, {'_id': 0}))
        return Response(applications, status=status.HTTP_200_OK)
        
    elif request.method == 'POST':
        # Handled via request.POST and request.FILES since file upload is used
        data = request.POST
        
        # Check if file uploaded
        resume_name = "default_resume.pdf"
        if 'resume' in request.FILES:
            resume_file = request.FILES['resume']
            # Make sure folder exists
            upload_dir = os.path.join(settings.MEDIA_ROOT, 'resumes')
            os.makedirs(upload_dir, exist_ok=True)
            
            # Save file
            from django.core.files.storage import FileSystemStorage
            fs = FileSystemStorage(location=upload_dir)
            filename = fs.save(resume_file.name, resume_file)
            resume_name = filename
            
        candidate_id = int(data.get('candidate_id', 0))
        application_id = get_next_id('applications', 401)
        
        application = {
            "application_id": application_id,
            "candidate_id": candidate_id,
            "candidate_name": data.get('candidate_name'),
            "company_name": data.get('company_name'),
            "job_title": data.get('job_title'),
            "applied_date": data.get('applied_date'),
            "resume": resume_name,
            "application_status": data.get('application_status', 'Applied')
        }
        db['applications'].insert_one(application)
        application_res = application.copy()
        application_res.pop('_id', None)
        return Response(application_res, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
def application_detail(request, id):
    try:
        application_id = int(id)
    except ValueError:
        return Response({"error": "Invalid application ID"}, status=status.HTTP_400_BAD_REQUEST)
        
    application = db['applications'].find_one({'application_id': application_id})
    if not application:
        return Response({"error": "Application not found"}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        data = request.data
        update_fields = {}
        for field in ['candidate_name', 'company_name', 'job_title', 'applied_date', 'resume', 'application_status']:
            if field in data:
                update_fields[field] = data[field]
                
        db['applications'].update_one({'application_id': application_id}, {'$set': update_fields})
        updated_app = db['applications'].find_one({'application_id': application_id}, {'_id': 0})
        return Response(updated_app, status=status.HTTP_200_OK)
        
    elif request.method == 'DELETE':
        db['applications'].delete_one({'application_id': application_id})
        return Response({"message": "Application deleted successfully"}, status=status.HTTP_200_OK)

@api_view(['GET'])
def download_resume(request, id):
    """
    Downloads the resume associated with an application.
    """
    try:
        application_id = int(id)
    except ValueError:
        return JsonResponse({"error": "Invalid application ID"}, status=400)
        
    app = db['applications'].find_one({'application_id': application_id})
    if not app:
        return JsonResponse({"error": "Application not found"}, status=404)
        
    filename = app.get('resume')
    filepath = os.path.join(settings.MEDIA_ROOT, 'resumes', filename)
    
    if os.path.exists(filepath):
        # Open and return file stream
        response = FileResponse(open(filepath, 'rb'), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    else:
        return JsonResponse({"error": "Resume file not found on disk"}, status=404)


# --- MODULE 5: INTERVIEW MANAGEMENT ---

@api_view(['GET', 'POST'])
def interview_list_create(request):
    if request.method == 'GET':
        query = {}
        candidate_name = request.GET.get('candidate_name')
        if candidate_name:
            query['candidate_name'] = {'$regex': candidate_name, '$options': 'i'}
            
        company_name = request.GET.get('company_name')
        if company_name:
            query['company_name'] = company_name
            
        candidate_id = request.GET.get('candidate_id')
        if candidate_id:
            try:
                # Find candidate details first to filter by candidate name, or support candidate_id matching
                candidate = db['candidates'].find_one({'candidate_id': int(candidate_id)})
                if candidate:
                    query['candidate_name'] = candidate.get('full_name')
            except ValueError:
                pass
                
        interviews = list(db['interviews'].find(query, {'_id': 0}))
        return Response(interviews, status=status.HTTP_200_OK)
        
    elif request.method == 'POST':
        data = request.data
        interview_id = get_next_id('interviews', 501)
        
        interview = {
            "interview_id": interview_id,
            "candidate_name": data.get('candidate_name'),
            "company_name": data.get('company_name'),
            "interview_date": data.get('interview_date'),
            "interview_time": data.get('interview_time'),
            "interview_mode": data.get('interview_mode'),
            "interview_status": data.get('interview_status', 'Scheduled')
        }
        db['interviews'].insert_one(interview)
        
        # Auto-update job application status to "Interview Scheduled" if there's a match!
        db['applications'].update_one(
            {
                "candidate_name": data.get('candidate_name'),
                "company_name": data.get('company_name')
            },
            {
                "$set": {"application_status": "Interview Scheduled"}
            }
        )
        
        interview_res = interview.copy()
        interview_res.pop('_id', None)
        return Response(interview_res, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
def interview_detail(request, id):
    try:
        interview_id = int(id)
    except ValueError:
        return Response({"error": "Invalid interview ID"}, status=status.HTTP_400_BAD_REQUEST)
        
    interview = db['interviews'].find_one({'interview_id': interview_id})
    if not interview:
        return Response({"error": "Interview not found"}, status=status.HTTP_404_NOT_FOUND)
        
    if request.method == 'PUT':
        data = request.data
        update_fields = {}
        for field in ['candidate_name', 'company_name', 'interview_date', 'interview_time', 'interview_mode', 'interview_status']:
            if field in data:
                update_fields[field] = data[field]
                
        db['interviews'].update_one({'interview_id': interview_id}, {'$set': update_fields})
        updated_int = db['interviews'].find_one({'interview_id': interview_id}, {'_id': 0})
        
        # If interview status changes to "Selected" or "Rejected", update application status too!
        status_map = {
            "Selected": "Selected",
            "Rejected": "Rejected",
            "Completed": "Shortlisted"
        }
        new_int_status = data.get('interview_status')
        if new_int_status in status_map:
            db['applications'].update_one(
                {
                    "candidate_name": updated_int.get('candidate_name'),
                    "company_name": updated_int.get('company_name')
                },
                {
                    "$set": {"application_status": status_map[new_int_status]}
                }
            )
            
        return Response(updated_int, status=status.HTTP_200_OK)
        
    elif request.method == 'DELETE':
        db['interviews'].delete_one({'interview_id': interview_id})
        return Response({"message": "Interview deleted successfully"}, status=status.HTTP_200_OK)
