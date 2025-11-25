from fastapi import FastAPI, HTTPException

app = FastAPI()

movies = [
    { "id": 1, "title": "Inception", "director": "Christopher Nolan", "year": 2010 },
    { "id": 2, "title": "The Godfather", "director": "Francis Ford Coppola", "year": 1972 },
    { "id": 3, "title": "Pulp Fiction", "director": "Quentin Tarantino", "year": 1994 }
]


def get_next_id():
    return max((m["id"] for m in movies), default=0) + 1

def validate_movie(data):
    if not data.get("title") or not isinstance(data.get("title"), str):
        return "Title is required and must be a string."
    if not data.get("director") or not isinstance(data.get("director"), str):
        return "Director is required and must be a string."
    year = data.get("year")
    if not isinstance(year, int) or year < 1888 or year > 2025:
        return "Year must be an integer between 1888 and 2025."
    return None


@app.get("/", summary="Root endpoint")
def read_root():
    return {"message": "Welcome to the Movie Management API (FastAPI)"}

@app.get("/movies")
def get_movies(title: str = None, year: int = None, director: str = None):
    result = movies.copy()
    if title:
        result = [m for m in result if title.lower() in m["title"].lower()]
    if year:
        result = [m for m in result if m["year"] == year]
    if director:
        result = [m for m in result if director.lower() in m["director"].lower()]
    return result

@app.get("/movies/{id}")
def get_movie(id: int):
    for movie in movies:
        if movie["id"] == id:
            return movie
    raise HTTPException(status_code=404, detail="Movie not found")

@app.post("/movies", status_code=201)
def add_movie(movie: dict):
    error = validate_movie(movie)
    if error:
        raise HTTPException(status_code=400, detail=error)
    new_movie = {
        "id": get_next_id(),
        "title": movie["title"],
        "director": movie["director"],
        "year": movie["year"]
    }
    movies.append(new_movie)
    return new_movie

@app.patch("/movies/{id}")
def update_movie(id: int, new_data: dict):
    for i, movie in enumerate(movies):
        if movie["id"] == id:
            # Merging updates into movie
            updated = {**movie, **new_data}
            error = validate_movie(updated)
            if error:
                raise HTTPException(status_code=400, detail=error)
            movies[i] = updated
            return updated
    raise HTTPException(status_code=404, detail="Movie not found")

@app.delete("/movies/{id}", status_code=204)
def delete_movie(id: int):
    for i, movie in enumerate(movies):
        if movie["id"] == id:
            movies.pop(i)
            return
    raise HTTPException(status_code=404, detail="Movie not found")