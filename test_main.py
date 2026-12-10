import os
os.environ["DB_NAME"] = "recruitment_test"

import bcrypt
import pytest
from database import get_connection, insert_user
from main import app, UserDetails
from fastapi.testclient import TestClient

client = TestClient(app)

def get_hr_token():
    data = {"email" : "pytest_hr@gmail.com",
            "password" : "Test123"}
    
    response = client.post("/logins", json=data)

    assert response.status_code == 200

    token = response.json()["access_token"]

    return token


def get_candidate_token():
    data = {"email" : "pytest_user@gmail.com",
            "password" : "Test123"}
    
    response = client.post("/logins", json=data)

    assert response.status_code == 200

    token = response.json()["access_token"]

    return token


@pytest.fixture(scope="session", autouse= True)
def clean_test_database():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("DELETE FROM applications")
        cursor.execute("DELETE FROM jobs")
        cursor.execute("DELETE FROM users")
        
        connection.commit()

    finally:
        cursor.close()
        connection.close()

    user = UserDetails(user_name = "pytest_hr",
                       email = "pytest_hr@gmail.com",
                       password = "Test123")
    
    hased_password = bcrypt.hashpw("Test123".encode("UTF-8"),bcrypt.gensalt()).decode("UTF-8")

    insert_user(user, hased_password, "HR")

    
def test_register_success():
    response = client.post("/register",
                           json={"user_name" : "pytest_user",
                                 "email" : "pytest_user@gmail.com",
                                 "password" : "Test123" } )
    
    assert response.status_code == 200 


def test_register_duplicate_email():
    data = {"user_name" : "duplicate_user",
            "email" : "duplicate@gmail.com",
            "password" : "Test123"}
    
    client.post("/register", json = data)

    response = client.post("/register", json = data)

    assert response.status_code == 409


def test_register_missing_username():
    data = {"email" : "missinguser@gmail.com",
            "password" : "Test123"}
    
    response = client.post("/register", json = data)

    assert response.status_code == 422


def test_register_missing_email():
    data = {"username" : "missing email",
            "password" : "Test123"}
    
    response = client.post("/register", json = data)

    assert response.status_code == 422


def test_register_missing_password():
    data = {"username" : "missing email",
            "email" : "missingpass@gmail.com"}
    
    response = client.post("/register", json = data)

    assert response.status_code == 422



def test_login_success():
    data = {"email" : "pytest_user@gmail.com",
            "password" : "Test123"}
    
    response = client.post("/logins", json = data)

    assert response.status_code == 200


def test_login_wrong_password():
    data = {"email" : "pytest_user@gmail.com",
            "password" : "Wrong123"}
    
    response = client.post("/logins", json = data)

    assert response.status_code == 401


def test_login_unregisterd_email():
    data = {"email" : "unknown@gmail.com",
            "password" : "Test123"}
    
    response = client.post("/logins", json = data)

    assert response.status_code == 404


def test_login_missing_email():
    data = {"password" : "Test123"}

    response = client.post("/logins", json = data)

    assert response.status_code == 422


def test_login_missing_password():
    data = {"email" : "pytest_user@gmail.com"}

    response = client.post("/logins", json = data)

    assert response.status_code == 422


def test_hr_login_success():
    token = get_hr_token()
    assert token is not None



def test_create_jobs_success():
    token = get_hr_token()
    headers = {"Authorization" : f"Bearer {token}" }

    job_data = { "Job_title" : "python developer",
                 "Job_description" : "Looking for a python developer",
                 "Required_skills" : "Python, FastAPI, MySQL",
                 "Experience" : "0-2 years",
                 "Location" : "Bangalore",
                 "Employment_type" : "Full-time" }
    
    response = client.post("/job", json=job_data, headers=headers)

    assert response.status_code == 200


def test_candidate_cannot_create_job():
    token = get_candidate_token()
    headers = { "Authorization" : f"Bearer {token}" }

    job_data = { "Job_title" : "python developer",
                 "Job_description" : "Looking for a python developer",
                 "Required_skills" : "Python, FastAPI, MySQL",
                 "Experience" : "0-2 years",
                 "Location" : "Bangalore",
                 "Employment_type" : "Full-time" }
    
    response = client.post("/job", json=job_data, headers=headers)

    assert response.status_code == 403


def test_create_job_without_token():
    job_data = { "Job_title" : "python developer",
                 "Job_description" : "Looking for a python developer",
                 "Required_skills" : "Python, FastAPI, MySQL",
                 "Experience" : "0-2 years",
                 "Location" : "Bangalore",
                 "Employment_type" : "Full-time" }
    
    response = client.post("/job", json=job_data)

    assert response.status_code == 401



def test_view_jobs_success():
    response = client.get("/view_jobs")
    assert response.status_code == 200

def test_view_jobs_by_id_success():
    jobs_response = client.get("/view_jobs")
    jobs = jobs_response.json()
    job_id = jobs[0]["Job_id"]

    response = client.get(f"/view_jobs/{job_id}")

    assert response.status_code == 200 


def test_apply_job_success():
    token = get_candidate_token()
    headers = { "Authorization" : f"Bearer {token}" }

    jobs_response = client.get("/view_jobs")
    jobs = jobs_response.json()
    job_id = jobs[0]["Job_id"]

    data = { "phone_number" : "8176993639",
            "education" : "B.Tech"}
    
    files = { "resume" : ("resume.pdf", b"%PDF-1.4 sample resume content", "application/pdf") }

    
    response = client.post(f"/jobs/{job_id}/apply",headers=headers, data=data, files=files)

    assert response.status_code == 200


def test_apply_job_not_found():
    token = get_candidate_token()
    headers = { "Authorization" : f"Bearer {token}" }

    data = { "phone_number" : "9492805578",
            "education" : "B.Tech"}
    
    files = { "resume" : ("resume.pdf", b"%PDF-1.4 sample resume content", "application/pdf") }

    
    response = client.post("/jobs/99999/apply",headers=headers, data=data, files=files)

    assert response.status_code == 404


def test_apply_job_without_token():
    data = { "phone_number" : "8176993639",
            "education" : "B.Tech"}
    
    files = { "resume" : ("resume.pdf", b"%PDF-1.4 sample resume content", "application/pdf") }

    
    response = client.post("/jobs/1/apply", data=data, files=files)

    assert response.status_code == 401



def test_my_application_success():
    token = get_candidate_token()
    headers = { "Authorization" : f"Bearer {token}" }

    response = client.get("/get_applications", headers=headers)

    assert response.status_code == 200


def test_my_application_without_token():

    response = client.get("/get_applications")

    assert response.status_code == 401


def test_hr_view_all_application_success():
    token = get_hr_token()
    headers = { "Authorization" : f"Bearer {token}" }

    response = client.get("/all_applications", headers=headers)

    assert response.status_code == 200


def test_candidate_cannot_view_all_applications():
    token = get_candidate_token()
    headers = { "Authorization" : f"Bearer {token}" }

    response = client.get("/all_applications", headers=headers)

    assert response.status_code == 403


def test_hr_view_all_applications_without_token():
   response = client.get("/get_applications")

   assert response.status_code == 401


def test_hr_update_application_status_success():
    token = get_hr_token()
    headers = {"Authorization" : f"Bearer {token}" }
   
    response = client.get("/all_applications", headers=headers)

    applications = response.json()

    application_id = applications[0]["application_id"]

    data = {"Status" : "Shortlisted"}

    response = client.put(f"/hr/applications/{application_id}", json=data, headers=headers)

    assert response.status_code == 200


def test_candidate_cannot_update_application_status():
    token = get_candidate_token()
    headers = {"Authorization" : f"Bearer {token}" }
   
    data = {"Status" : "Shortlisted"}

    response = client.put(f"/hr/applications/1", json=data, headers=headers)

    assert response.status_code == 403