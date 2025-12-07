from fastapi import Request
import time

async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start_time = time.time()
    print(f"→ {request.method} {request.url}")
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    print(f"← {request.method} {request.url} - {response.status_code} ({duration:.3f}s)")
    
    return response