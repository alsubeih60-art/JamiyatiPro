from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from routers.users import router as users_router
from routers.groups import router as groups_router
from routers.cycles import router as cycles_router

from database import init_db
from auth import hash_password, verify_token, get_user_by_token, get_current_user

# ================= FastAPI App =================
app = FastAPI(title="JamiyatiPro Backend")

# ================= CORS =================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # مؤقت للتطوير
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= HTTP Bearer Security =================
bearer_scheme = HTTPBearer()

# ================= Routers =================
app.include_router(users_router)
app.include_router(groups_router)
app.include_router(cycles_router)

# ================= Startup =================
@app.on_event("startup")
def startup_event():
    init_db(hash_password)

# ================= Root =================
@app.get("/")
def read_root():
    return {"message": "Welcome to JamiyatiPro backend!"}

# ================= OpenAPI Bearer Auth =================
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="JamiyatiPro Backend",
        version="1.0",
        description="API Documentation with HTTP Bearer Auth",
        routes=app.routes,
    )

    # إضافة الـ Bearer Security
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }

    # تطبيقها على كل المسارات افتراضياً
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi