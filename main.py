from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import bcrypt
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from fastapi import Form, File, UploadFile
import os
from dotenv import load_dotenv
from database import insert_user, details, insert_jobs, get_all_jobs, get_job_by_id, submit_application, get_my_application, get_hr_applications, update_application_status

load_dotenv()

app = FastAPI()

Secret_key = os.getenv("SECRET_KEY")
Algorithm = "HS256"
Access_token_expire_minutes = 30

bearer_scheme = HTTPBearer()

@app.get("/")
def home():     
    return {"message" : "Hello, Welcome!"}

class UserDetails(BaseModel):
    user_name : str
    email : str
    password : str

@app.post("/register")
def user_details(user : UserDetails):
    hased_password = bcrypt.hashpw(user.password.encode("UTF-8"), bcrypt.gensalt()).decode("UTF-8")
    
    result = insert_user(user, hased_password, "candidate")

    if not result:
        raise HTTPException(
            status_code = 409,
            detail = "Email already registered"
        )

    return { 
        "message" : "Registration details received",
        "username" : user.user_name,
        "email" : user.email }

class User_Details(BaseModel):
    email : str
    password : str

@app.post("/logins")
def login(credentials : User_Details):
    entered_password = credentials.password.encode("UTF-8")
    existing_details = details(credentials)

    if existing_details is None:
        raise HTTPException(status_code=404, detail = "Email not found")
    
    stored_passwords = existing_details[1].encode("utf-8")
    user_id = existing_details[0]
    role = existing_details[2]

    password_match = bcrypt.checkpw(entered_password, stored_passwords)

    if not password_match:
        raise HTTPException(status_code= 401, detail = "Incorrect password")
    
    token_data = {"user_id" : user_id,
                  "email" : credentials.email,
                  "role" : role}
    
    access_token = create_access_token(token_data)

    return {"message" : "Login successful",           
            "access_token" : access_token,
            "token_type" : "bearer "}

            
def create_access_token(data : dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes = Access_token_expire_minutes)

    to_encode.update({"exp" : expire})

    encoded_jwt = jwt.encode(
        to_encode,
        Secret_key,
        algorithm= Algorithm
    )
    return encoded_jwt

def verify_access_token(token : str):
    try:
        payload = jwt.decode(
            token,
            Secret_key,
            algorithms= [Algorithm]
        )

        return payload
    
    except JWTError:
        raise HTTPException(status_code= 401, detail="Invalid or expired token")
    
def get_current_user(credentials : HTTPAuthorizationCredentials = Depends(bearer_scheme)):

    token = credentials.credentials
    return verify_access_token(token)

def get_current_hr(current_user : dict = Depends(get_current_user)):
    if current_user.get("role") != "HR":
        raise HTTPException(status_code= 403, detail = "Only HR can access this resource")
    
    return current_user


class Jobs(BaseModel):
    Job_title : str
    Job_description : str
    Required_skills : str
    Experience : str
    Location : str
    Employment_type : str

@app.post("/job")
def job_details(jobs : Jobs, current_hr : dict = Depends(get_current_hr)):
    result = insert_jobs(jobs)

    if not result:
        raise HTTPException(status_code=500, detail= "Failed to  create job")

    return {
        "message" : "Jobs information added succesfully",
    }

@app.get("/view_jobs")
def view_job():
    jobs = get_all_jobs()

    if not jobs:
        return {"message" : "No open jobs available"}
    
    return jobs

@app.get("/view_jobs/{job_id}")
def get_job(job_id : int):

    result = get_job_by_id(job_id)

    if not result:
        raise HTTPException(status_code=404, detail = "Job not found")
    
    return result

@app.post("/jobs/{job_id}/apply")
def apply_for_job(job_id : int,
                  phone_number : str = Form(...),
                  education : str = Form(...),
                  resume : UploadFile = File(...),
                  current_user : dict = Depends(get_current_user)):
    
    candidate_id = current_user.get("user_id")

    if not candidate_id:
        raise HTTPException(
            status_code=401, detail= "User ID missing from token. Please login again")
        
    job = get_job_by_id(job_id)

    if not job or job.get("Status") != "Open":
        raise HTTPException(status_code= 404, detail= "Job not found or no longer open")
    
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail= "only pdf resumes are allowed")
    
    resume_content = resume.file.read(5 * 1024 * 1024 + 1)

    if not resume_content.startswith(b"%PDF-"):
        raise HTTPException(status_code= 400, detail= "Invalid PDF file")
    
    if len(resume_content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail= "Resume must be 5 MB or smaller")
    
    os.makedirs("uploads", exist_ok=True)

    resume_path = f"uploads/{resume.filename}"

    with open(resume_path, "wb") as file:
        file.write(resume_content)

    result = submit_application(job_id, candidate_id, phone_number, education, resume_path)

    if not result:
        raise HTTPException(status_code=500, detail="Failed to submit application")
    
    return {"message" : "Application submitted successfully"}


@app.get("/get_applications")
def my_applications(current_user : dict = Depends(get_current_user)):
    candidate_id = current_user.get("user_id")

    if not candidate_id:
        raise HTTPException(status_code= 401, detail= "User ID missing from token. Please log in again")
    
    result = get_my_application(candidate_id)

    if not result:
        return {"message" : "You haven't applied for any jobs yet"}
    
    return result


@app.get("/all_applications")
def get_all_applications(current_hr : dict = Depends(get_current_hr)):

    result = get_hr_applications()    

    if not result:
        return {"message" : "No applications received yet"}

    return result                               


class ApplicationStatus(BaseModel):
    Status : str

@app.put("/hr/applications/{application_id}")
def update_application(application_id : int, application : ApplicationStatus, current_hr : dict = Depends(get_current_hr) ):

    result = update_application_status(application_id, application.Status)

    if not result:
        raise   HTTPException(status_code= 404, detail= "Application not found")
    
    return {"message" : "Application status updated successfully"}

















































