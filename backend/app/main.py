from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Encyclopedia of Gojjam API",
    description="Backend API for the Encyclopedia of Gojjam",
    version="1.0.0",
)

# Frontend development server
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to the Encyclopedia of Gojjam API",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
