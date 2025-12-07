from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from routes import movies, auth
from middleware.logger import log_requests

app = FastAPI(
    title="Movie Management API with JWT Auth",
    description="FastAPI with MongoDB and JWT authentication"
)

# Add logging middleware
app.middleware("http")(log_requests)

# Register routers
app.include_router(auth.router)
app.include_router(movies.router)

@app.get("/", summary="Root endpoint")
def read_root():
    return {"message": "Welcome to the Movie Management API (FastAPI) - JWT Auth enabled"}

# Custom OpenAPI with Bearer security applied to protected endpoints
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Movie Management API",
        version="1.0.0",
        description="FastAPI with MongoDB and JWT Bearer authentication",
        routes=app.routes,
    )
    
    # Define Bearer token security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter JWT token from /auth/login",
        }
    }
    
    # Apply security to protected endpoints (/movies POST, PATCH, DELETE, GET {id})
    protected_paths = {
        "/movies/": ["post"],  # POST /movies
        "/movies/{id}": ["get", "patch", "delete"]  # GET, PATCH, DELETE /movies/{id}
    }
    
    for path, methods in protected_paths.items():
        if path in openapi_schema["paths"]:
            for method in methods:
                if method in openapi_schema["paths"][path]:
                    openapi_schema["paths"][path][method]["security"] = [{"bearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi