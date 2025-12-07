from fastapi import APIRouter, Query, Depends, HTTPException
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, validator
from typing import Optional
from bson import ObjectId
from db import movies_collection
from utils.security import verify_token

router = APIRouter(prefix="/movies", tags=["movies"])
security = HTTPBearer()

# Pydantic models (equivalent to Joi schemas)
class MovieCreate(BaseModel):
    """Joi-equivalent: validation schema for creating a movie"""
    title: str = Field(..., min_length=1, description="Movie title (required)")
    director: str = Field(..., min_length=1, description="Director name (required)")
    year: int = Field(..., ge=1888, le=2025, description="Year between 1888 and 2025")
    
    @validator('title')
    def title_not_empty(cls, v):
        if not v or not isinstance(v, str):
            raise ValueError('Title must be a non-empty string')
        return v
    
    @validator('director')
    def director_not_empty(cls, v):
        if not v or not isinstance(v, str):
            raise ValueError('Director must be a non-empty string')
        return v
    
    @validator('year')
    def year_valid(cls, v):
        if not isinstance(v, int) or v < 1888 or v > 2025:
            raise ValueError('Year must be an integer between 1888 and 2025')
        return v

class MovieUpdate(BaseModel):
    """Joi-equivalent: validation schema for updating a movie (all fields optional)"""
    title: Optional[str] = Field(None, min_length=1)
    director: Optional[str] = Field(None, min_length=1)
    year: Optional[int] = Field(None, ge=1888, le=2025)

class MovieResponse(BaseModel):
    """Response schema"""
    id: str
    title: str
    director: str
    year: int

def movie_helper(movie: dict) -> dict:
    return {
        "id": str(movie["_id"]),
        "title": movie.get("title"),
        "director": movie.get("director"),
        "year": movie.get("year"),
    }

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Extract and verify JWT from Bearer token"""
    token = credentials.credentials
    try:
        user = verify_token(token)
        return user
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/", response_model=list[MovieResponse])
async def get_movies(
    title: Optional[str] = Query(None),
    year: Optional[int] = Query(None),
    director: Optional[str] = Query(None)
):
    """Public endpoint - no auth required. List all movies with optional filters."""
    query = {}
    if title:
        query["title"] = {"$regex": title, "$options": "i"}
    if year is not None:
        query["year"] = year
    if director:
        query["director"] = {"$regex": director, "$options": "i"}
    
    cursor = movies_collection.find(query)
    movies = [movie_helper(doc) async for doc in cursor]
    return movies

@router.get("/{id}", response_model=MovieResponse)
async def get_movie(id: str, user: dict = Depends(get_current_user)):
    """Protected endpoint - requires JWT Bearer token. Get movie by ID."""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=404, detail="Movie not found")
    doc = await movies_collection.find_one({"_id": ObjectId(id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie_helper(doc)

@router.post("/", status_code=201, response_model=MovieResponse)
async def add_movie(movie: MovieCreate, user: dict = Depends(get_current_user)):
    """Protected endpoint - requires JWT Bearer token. Create a new movie.
    
    Validation: Pydantic automatically validates:
    - title: required, non-empty string
    - director: required, non-empty string
    - year: required, integer between 1888 and 2025
    """
    result = await movies_collection.insert_one(movie.dict())
    new_doc = await movies_collection.find_one({"_id": result.inserted_id})
    return movie_helper(new_doc)

@router.patch("/{id}", response_model=MovieResponse)
async def update_movie(id: str, new_data: MovieUpdate, user: dict = Depends(get_current_user)):
    """Protected endpoint - requires JWT Bearer token. Update an existing movie.
    
    Validation: Pydantic validates partial updates (all fields optional).
    """
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=404, detail="Movie not found")
    
    existing = await movies_collection.find_one({"_id": ObjectId(id)})
    if not existing:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    # Only update provided fields
    update_dict = {k: v for k, v in new_data.dict().items() if v is not None}
    
    await movies_collection.update_one({"_id": ObjectId(id)}, {"$set": update_dict})
    updated = await movies_collection.find_one({"_id": ObjectId(id)})
    return movie_helper(updated)

@router.delete("/{id}", status_code=204)
async def delete_movie(id: str, user: dict = Depends(get_current_user)):
    """Protected endpoint - requires JWT Bearer token. Delete a movie."""
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=404, detail="Movie not found")
    result = await movies_collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Movie not found")
    return None