# AI Image Generator

A full-stack AI image generation platform built with React, FastAPI, and MongoDB.
Users can generate AI images from text prompts using the Hugging Face FLUX.1-schnell model.
It provides secure JWT authentication and chat-based image organization.

User signup and login with email/password.
JWT-based secure authentication.
AI image generation from text prompts.
Multiple chats for organizing generated images.
Image and prompt history tracking.
Download generated images.
Rename and delete chats.
REST API secured with bearer tokens.
React + Vite frontend.
FastAPI + PyMongo backend.

## Tech Stack

- **Backend:** FastAPI, PyMongo (MongoDB), PyJWT, bcrypt, huggingface_hub
- **Frontend:** React, Vite, Axios



### Prerequisites

 Python 3.10+
 Node.js 18+
 A MongoDB connection string 
 A Hugging Face token with Inference Providers permission
### Backend


cd backend
python -m venv venv
venv\Scripts\activate       
pip install -r requirements.txt

Copy `.env.example` to `.env` and fill in the values:

```
MONGO_URL=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
HF_TOKEN=your_huggingface_token
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:8000
```

on Backend
uvicorn main:app --reload --port 8000



### frontend
on frontend
cd frontend
npm install


npm run dev


The app will be available at `http://localhost:5173`.
