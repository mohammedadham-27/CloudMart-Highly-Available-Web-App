# CloudMart – Highly Available 3-Tier Web Application

A cloud-ready e-commerce application built with Python, Flask, and SQLAlchemy.

This project demonstrates application development, database management, authentication, inventory control, automated testing, and preparation for deployment on AWS.

## Features

- User registration and login
- Secure password hashing
- Product listing and search
- Shopping cart management
- Checkout and order processing
- Inventory tracking and history
- Admin dashboard
- Product and order management
- Role-based access control
- CSRF protection
- Automated testing using Pytest

## Technology Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-Login
- Flask-WTF
- SQLite (local development)
- MySQL support through PyMySQL
- Pytest
- AWS (planned deployment)

## Project Structure

```text
CloudMart-Highly-Available-Web-App/
│
├── application/
│   ├── routes/
│   ├── templates/
│   ├── static/
│   ├── tests/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   ├── extensions.py
│   └── requirements.txt
│
├── README.md
└── .gitignore
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/CloudMart-Highly-Available-Web-App.git
cd CloudMart-Highly-Available-Web-App/application
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
SECRET_KEY=replace-with-a-secure-secret-key
DATABASE_URL=sqlite:///cloudmart.db
```

Do not upload your `.env` file to GitHub.

### 5. Run the application

```bash
python app.py
```

Open: http://127.0.0.1:5000

## Automated Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

**Current test results: 50 tests passed.**

## Planned AWS Architecture

- Amazon VPC
- Public and private subnets across multiple Availability Zones
- Application Load Balancer
- EC2 Auto Scaling Group
- Amazon RDS
- IAM roles and policies
- Security Groups
- Amazon CloudWatch

AWS infrastructure deployment and architecture documentation will be added as implementation progresses.

## Project Goals

This project is part of a cloud engineering portfolio focused on building practical applications and understanding how to prepare them for scalable and highly available cloud deployment.

## Author

Mohammed Adham Elamida

Cloud Computing Graduate