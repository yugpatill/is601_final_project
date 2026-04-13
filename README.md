# Final Project — Advanced Feature Integration with FastAPI, SQLAlchemy, Playwright, and Docker

This final project extends the Module 14 FastAPI Calculator Application by implementing a new **Advanced User Profile Feature**, improving the full-stack functionality, and ensuring all backend, frontend, and CI/CD systems work seamlessly.

---

# 🚀 New Feature Implemented — **User Profile & Password Change**

A complete **User Profile Management System** has been added to the application.

## ✔ Profile Update
Users can now update:
- First name  
- Last name  
- Email  
- Username  

## ✔ Secure Password Change
The application now supports secure password change:
- Verifies the user's **current password**
- Hashes the **new password**
- Ensures both new password fields match
- Updates DB safely

### Workflow Supported in E2E:
1. Login  
2. Navigate to Profile  
3. Update fields  
4. Change password  
5. Re-login using new password  

All logic is fully validated using:
- **Unit tests**
- **Integration tests**
- **E2E Playwright tests**

---

# 🧩 Summary of All Features in This Project

### 🔢 Calculator BREAD Operations (Existing)
- Add Calculation  
- Browse Calculations  
- Edit Calculation  
- Delete Calculation  
- Read Calculation  

### 👤 New Advanced Feature (Final Project)
- Update profile information  
- Change password securely  
- JWT authentication maintained  
- Full test suite coverage added  

### 🖥 Frontend Enhancements
- New `profile.html` page  
- Forms for updating profile & changing password  
- Client-side validation  
- Error and success messages  

---

# Screenshot folder

https://github.com/yugpatill/is601_final_project/tree/main/Screenshots

folder contains
- screenshot of docker hub
- screenshot of GitHub Actions Workflow
- Application Functionality
- New feature Functionality
---

# 🧪 Test Coverage

This project includes complete test layers:

### ✔ Unit Tests
- Password hashing  
- Password verification  
- Calculation functions  

### ✔ Integration Tests
- Profile update  
- Password change  
- User authentication  
- Calculation database logic  

### ✔ E2E Playwright Tests
- Register → Login → Profile  
- Update Profile  
- Change Password  
- Login with new password  
- All calculator BREAD flows  

---

# 🐳 Docker & CI/CD

GitHub Actions automatically:
1. Installs dependencies  
2. Runs **unit + integration + Playwright E2E** tests  
3. Builds Docker image  
4. Pushes image to Docker Hub when tests succeed  

### Docker Hub Repository  
https://hub.docker.com/repository/docker/yugpatil/601_final_project

### Pull the latest image
```bash
docker pull yugpatil/601_final_project:latest
```

### Run the container
```bash
docker run -p 8000:8000 yugpatil/601_final_project
```

---

# 🧪 Running Tests Locally

```bash
# 1. Create & activate venv
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL
docker compose up -d db

# 4. Run all tests
pytest
```

---

# ▶️ Running the Application Locally

```bash
docker compose up --build
```
---


# 📝 Reflection

The main objective of this project was to implement full BREAD (Browse, Read, Edit, Add, Delete) functionality for user-specific calculations within a FastAPI web application. This required developing robust backend endpoints, updating front-end interfaces, and ensuring that the application worked smoothly through automated testing and CI/CD workflows.

Working on the BREAD operations helped me understand how to design clean and secure RESTful routes while managing user-specific data. The Browse endpoint required filtering data based on the authenticated user, ensuring privacy and correct authorization. The Read endpoint involved fetching a specific calculation by ID and validating user ownership, which reinforced the importance of access control in web applications.

For the final extension of the project, I implemented a User Profile & Password Change feature—an enhancement that significantly improved the practicality and usability of the application.

This feature adds new authenticated routes where a user can update their personal information (first name, last name, email, and username) and securely change their password. To achieve this, I updated the FastAPI routes, created new Pydantic schemas, and implemented password hashing and verification logic inside the User model. The feature also required new frontend templates, including forms for updating profile details and entering new password information.

Completing this project gave me valuable experience in full-stack development, automated testing, and DevOps practices. The combination of BREAD operations, a new user profile feature, Docker deployment, and continuous integration provided a realistic simulation of software engineering workflows. Overcoming the difficulties helped strengthen my problem-solving skills and deepened my understanding of building secure, maintainable, and production-ready applications.

---

# ✅ Final Submission Includes:
- Updated project repository  
- Full test suite (Unit + Integration + E2E)  
- Functional user profile feature  
- Updated README  
- Docker Hub deployment  
- Reflection section  # test change
