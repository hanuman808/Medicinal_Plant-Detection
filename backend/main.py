# from pathlib import Path
# from dotenv import load_dotenv

# # 🔥 Load .env FIRST
# load_dotenv(Path(__file__).resolve().parent / ".env")

# from fastapi import FastAPI, HTTPException, File, UploadFile
# from fastapi.middleware.cors import CORSMiddleware

# from backend.database import users_collection
# from backend.auth import verify_password, create_access_token, hash_password
# from backend.schemas import User
# from backend.model import predict_image

# app = FastAPI()

# # ======================
# # ✅ CORS CONFIG
# # ======================
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # ⚠️ restrict in production
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # ======================
# # ✅ AUTH APIs
# # ======================

# @app.post("/register")
# def register(user: User):
#     # Check existing user
#     if users_collection.find_one({"username": user.username}):
#         raise HTTPException(status_code=400, detail="User already exists")

#     # Password validation (important)
#     if len(user.password.encode("utf-8")) < 6:
#         raise HTTPException(status_code=400, detail="Password too short")

#     try:
#         hashed_password = hash_password(user.password)
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Password hashing failed: {str(e)}")

#     users_collection.insert_one({
#         "username": user.username,
#         "password": hashed_password
#     })

#     return {"message": "User registered successfully"}


# @app.post("/login")
# def login(user: User):
#     db_user = users_collection.find_one({"username": user.username})

#     if not db_user:
#         raise HTTPException(status_code=400, detail="User not found")

#     if not verify_password(user.password, db_user["password"]):
#         raise HTTPException(status_code=401, detail="Invalid password")

#     token = create_access_token({"sub": db_user["username"]})

#     return {
#         "access_token": token,
#         "token_type": "bearer"
#     }


# # ======================
# # 🌿 AI API
# # ======================

# @app.post("/predict")
# async def predict(file: UploadFile = File(...)):
#     try:
#         result = predict_image(file)

#         if "error" in result:
#             raise HTTPException(status_code=500, detail=result["error"])

#         return result

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


# # ======================
# # ✅ TEST ROUTE
# # ======================

# @app.get("/")
# def home():
#     return {"message": "API is running 🚀"}
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).resolve().parent / ".env")

from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.database import users_collection
from backend.auth import verify_password, create_access_token, hash_password
from backend.schemas import User
from backend.model import predict_image

# Contact Router
from backend.contact import router as contact_router

# PlantNet Router
from backend.search import router as search_router
app = FastAPI()

# ======================
# Register Routers
# ======================
app.include_router(search_router)
app.include_router(contact_router, prefix="/api", tags=["Contact"])

# ======================
# CORS CONFIG
# ======================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ======================
# AUTH APIs
# ======================

@app.post("/register")
def register(user: User):
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="User already exists")

    if len(user.password.encode("utf-8")) < 6:
        raise HTTPException(status_code=400, detail="Password too short")

    try:
        hashed_password = hash_password(user.password)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Password hashing failed: {str(e)}"
        )

    users_collection.insert_one({
        "username": user.username,
        "password": hashed_password
    })

    return {"message": "User registered successfully"}


@app.post("/login")
def login(user: User):
    db_user = users_collection.find_one({"username": user.username})

    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")

    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid password")

    token = create_access_token({"sub": db_user["username"]})

    return {
        "access_token": token,
        "token_type": "bearer"
    }

# ======================
# AI Prediction API
# ======================

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        result = predict_image(file)

        if "error" in result:
            raise HTTPException(
                status_code=500,
                detail=result["error"]
            )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

# ======================
# Home Route
# ======================

@app.get("/")
def home():
    return {
        "message": "API is running 🚀"
    }