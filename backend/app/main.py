from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.router import router  # import the APIRouter instance

app = FastAPI(title="SQL Chatbot API")

# Include API routes
app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # <-- For dev, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)