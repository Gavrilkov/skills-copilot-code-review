# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- View active announcements and, when signed in, manage all announcements

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Run the application:

   ```
   uvicorn src.app:app
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| POST   | `/auth/login` | Sign in with a JSON body containing `username` and `password`; sets an HTTP-only session cookie |
| GET    | `/auth/check-session` | Get the signed-in user from the session cookie |
| POST   | `/auth/logout` | Revoke the current session and clear its cookie |
| GET    | `/announcements` | List announcements active today |
| GET    | `/announcements/manage` | List all announcements (sign-in required) |
| POST   | `/announcements` | Create an announcement (sign-in required) |
| PUT    | `/announcements/{id}` | Replace an announcement (sign-in required) |
| DELETE | `/announcements/{id}` | Delete an announcement (sign-in required) |

Announcement writes accept JSON with `message` (1–1000 characters), optional
`start_date`, and required `expiration_date` in `YYYY-MM-DD` format. Dates are
inclusive UTC calendar dates; the start date must not be after expiration.
The public endpoint only returns active entries. A sample announcement is
created once during database initialization, and deleting it is permanent.
Authentication uses a 12-hour server-side session. Login now accepts JSON
instead of query parameters, and checking a session no longer accepts a username
as proof of identity.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Data is stored in MongoDB at `localhost:27017` in the `mergington_high` database.
Run the commands above from the repository root with MongoDB running.
