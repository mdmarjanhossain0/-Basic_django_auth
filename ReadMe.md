# Project Setup Guide

## Project Run Commands

Build the project:

docker-compose build

Start the project:

docker-compose up

*After running these commands, the project will start successfully.  
However, database migrations still need to be applied.*

### Run test cases
docker-compose run --rm web pyhton manage.py test

---

## Database Migration Commands

Create migrations:

docker-compose run --rm web python manage.py makemigrations

*If no migration files are created, try specifying the app names:*

docker-compose run --rm web python manage.py migrate account

Apply migrations:

docker-compose run --rm web python manage.py migrate

---

## Create Django Superuser

docker-compose exec web python manage.py createsuperuser


## Project structure

```
ATLAS_MOTOR/
├── apps/                       # Django apps
│   ├── account/                # Account management app
├── core/                       # Business logic, utilities, and services
│   ├── ai_processor/           # AI related processing
│   │   ├── gpt_processor.py
│   ├── exceptions/             # Custom exceptions
│   │   └── ApplicationError.py
│
├── src/                        # Django project settings
│   ├── __init__.py
│   ├── asgi.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── .env                        # Environment variables
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── manage.py
├── ReadMe.md
├── requirements.txt



## Important API and workflow

### Auth System

There are JWT token authentication.
1. Email and password and return access and refresh token
    - /api/account/login
2. Google login
    - User login from frontend(React) then it return few info with token
    - Token will send in api
    - /api/account/google_login
    - Backend verify the token and fetch information from google
    - If email exist then return access and refresh token
    - Otherwise create new user and return access and refresh token
3. /api/account/refresh when expire access token then by geting access token by putting refresh token
4. User profile apis there are get, post, put, patch for method related task
5. /api/account/change-password for changing user password
6. For forget password use three apis together to complete the workflow
    - /api/account/forget-password/send-otp/ For send otp to user email
    - /api/account/forget-password/verify-otp/ For verify the otp
    - /api/account/forget-password/reset-password/ for set new password
7. /api/account/tenant/ have get, post, put, patch, delete for related task