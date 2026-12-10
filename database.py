import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return mysql.connector.connect(
    host = os.getenv("DB_HOST"),
    user = os.getenv("DB_USER"),
    password = os.getenv("DB_PASSWORD"),
    database = os.getenv("DB_NAME")
)

def insert_user(user, hased_password, role):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("Select user_id from users WHERE email = %s",
                       (user.email,))
        
        existing_user = cursor.fetchone()
        if existing_user:
            return False
        
        cursor.execute("INSERT INTO users (user_name, email, hased_password, role) values (%s, %s, %s, %s)",
                       (user.user_name, user.email, hased_password, role))
        connection.commit()
        return True
    
    finally:
        cursor.close()
        connection.close()
    
def details(credentials):
    connection = get_connection()
    cursor = connection.cursor(buffered=True)
    try:
        cursor.execute("SELECT user_id, hased_password, role FROM users where email = %s",
                   (credentials.email,))
        stored_password = cursor.fetchone()

        return stored_password
    
    finally:
        cursor.close()
        connection.close()

def insert_jobs(jobs):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("INSERT INTO jobs (Job_title, Job_description, Required_skills, Experience, Location, Employment_type) VALUES (%s, %s, %s, %s, %s, %s)",
                   (jobs.Job_title, jobs.Job_description, jobs.Required_skills, jobs.Experience, jobs.Location, jobs.Employment_type) )
    
        connection.commit()
        return True
    
    finally:
        cursor.close()
        connection.close()


def get_all_jobs():
    connection = get_connection()
    cursor = connection.cursor(dictionary= True)

    cursor.execute("SELECT * from jobs where Status = %s",
                       ("Open",))
        
    jobs = cursor.fetchall()
    
    cursor.close()
    connection.close()

    return jobs    
        
def get_job_by_id(job_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary= True)

    cursor.execute("SELECT * FROM jobs where Job_id = %s",
                   (job_id,))
    
    results = cursor.fetchone()

    cursor.close()
    connection.close()

    return results

def submit_application(job_id, candidate_id, phone_number, education, resume_path):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("INSERT INTO applications (Job_id, candidate_id, phone_number, education, resume_path) VALUES (%s, %s, %s, %s, %s)",
                   (job_id, candidate_id, phone_number, education, resume_path) )
    
    results = connection.commit()

    cursor.close()
    connection.close()

    return True

def get_my_application(candidate_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
                   SELECT
                   applications.Job_id,
                   jobs.job_title,
                   applications.applied_at,
                   applications.Status
                   From applications
                   INNER JOIN jobs
                   ON applications.Job_id = jobs.Job_id
                   WHERE applications.candidate_id = %s""",
                     (candidate_id,) )
    
    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


def get_hr_applications():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""SELECT
                   applications.application_id,
                   applications.Job_id,
                   applications.candidate_id,
                   applications.phone_number,
                   applications.education,
                   applications.resume_path,
                   applications.applied_at,
                   applications.Status,
                   jobs.Job_title,
                   users.user_name,
                   users.email
                   FROM applications
                   INNER JOIN jobs ON applications.Job_id = jobs.Job_id
                   INNER JOIN users ON applications.candidate_id = users.user_id""")
    
    result = cursor.fetchall()
    
    cursor.close()
    connection.close()

    return result


def update_application_status(application_id, Status):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT application_id from applications WHERE application_id = %s",
                   (application_id,) )
    

    result = cursor.fetchone()

    if not result:
      cursor.close()
      connection.close()
      return False
    
    cursor.execute("UPDATE applications SET status = %s WHERE application_id = %s",
                   (Status, application_id))
    
    connection.commit()

    cursor.close()
    connection.close()

    return True






















