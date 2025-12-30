# medvise
AI-Based web app built with Django and Google Gemini AI to extract, correct, and analyze handwritten medical prescriptions and vaccination records, generating structured patient data, BMI calculations, weight status, and AI medical recommendations.

---

## Features

- **User Authentication**
  - Combined login, signup, and password reset.
  - Secure password management.
  
- **Image Upload & Analysis**
  - Upload handwritten medical prescriptions or vaccination records.
  - Extract text from images using **Google Gemini AI**.
  - Correct errors in the extracted text.
  - Structure data into JSON format (e.g., weight, height, age, patient name, birth date).

- **Medical Analysis**
  - Calculate BMI and classify weight status.
  - Provide AI-generated medical advice and recommendations.

- **PDF Reports**
  - Generate downloadable PDF summaries for each uploaded record.

---

## Tech Stack

- **Backend:** Django, Django REST Framework  
- **Frontend:** Django Templates (can be extended with React if needed)  
- **AI Integration:** Google Gemini AI (`gemini-1.5-flash`)  
- **Database:** SQLite (default, can be configured for PostgreSQL/MySQL)  
- **Other Tools:** Python `dotenv` for environment variables, FileSystemStorage for file uploads  

---

## Installation and project running :
- python -m venv venv
- venv\Scripts\activate
- pip install Django djangorestframework djangorestframework-simplejwt google-generativeai python-dotenv Pillow reportlab scikit-learn numpy
- python manage.py migrate
- python manage.py runserver
