# Recruitment Management System

A Recruitment Management System developed using Python, FastAPI and MySQL. The application provides user authentication, role-based access control, job management, job applications, resume uploads and application status management.

It also includes automated API testing using Pytest to verify application functionality, authentication and error handling.

### Live Deployement

**Live Application :** https://recruitment-management-system-1-ifdk.onrender.com

**API Documentation :** https://recruitment-management-system-1-ifdk.onrender.com/docs


### Features

#### 1. User Authentication

- Candidate registration and login.
- HR account creation.
- Password hashing using bcrypt.
- JWT-based authentication.
- Role-based access control for candidates and HR.

#### 2. Job Management

- HR can create job postings.
- View all available jobs.
- View individual job details.
- Store job information such as title, description, required skills, experience range, location and employment type.

#### 3. Job Applications

- Candidates can apply for available jobs.
- Upload resumes in PDF format.
- View their own applications.
- HR can view all applications.
- HR can update application statuses, such as Applied and Shortlisted.

#### 4. Security and Validation

- Passwords are stored as hashed values.
- JWT access tokens protect authorized endpoints.
- Role-based authorization.
- PDF file validation.
- Resume upload size limited to 5 MB.
- Environment variables used for sensitive configuration.

#### 5. Automated Testing

- API testing using Pytest and FastAPI TestClient.
- Tests for successful requests and error scenarios.
- Separate test database to avoid affecting application data.
- 26 automated tests passing.

### Technologies Used

- Python|  Application development
- FastAPI| API development
- MySQL|  Database management
- mysql-connector-python| Database connectivity
- bcrypt| Password hashing
- JWT| Authentication
- Pytest| Automated testing
- HTTPX| API testing
- Swagger UI| API documentation and testing
- python-dotenv| Environment variable management

### API Endpoints

- POST| "/register"| Register a candidate
- POST| "/login"| User login
- POST| "/job"| Create a job (HR only)
- GET| "/view_jobs"| View all jobs
- GET| "/view_jobs/{job_id}"| View job details
- POST| "/jobs/{job_id}/apply"| Apply for a job
- GET| "/my_applications"| View candidate applications
- GET| "/all_applications"| View all applications (HR only)
- PUT| "/hr/applications/{application_id}"| Update application status (HR only)

### Project Structure

Recruitment-Management-System/
│
├── main.py
├── database.py
├── create_hr.py
├── test_main.py
├── .gitignore
└── README.md


### Installation and Setup

1. Clone the repository

2. Create a virtual environment
 
3. Activate the virtual environment (Windows PowerShell)

4. Install dependencies

5. Configure environment variables

6. Set up the database

7. Run the application
   
8. Access API documentation

Open the following URL in your browser:

http://127.0.0.1:8000/docs

Swagger UI can be used to explore and test the API endpoints.

### Running Automated Tests

Configure a separate test database named "recruitment_test" with the required tables.

Run the test suite:

#### pytest -v

The automated tests cover authentication, job management, applications, authorization and validation scenarios.

### Future Improvements

- Containerization using Docker.
- Additional application features and enhancements.

### Author

Naseefa

B.Tech Graduate | Aspiring Software Developer

GitHub: https://github.com/Naseefa01
