from fastapi import Request, HTTPException, status
import time

# simple in-memory rate limiter tracking failed login attempts
# dictionary structure: { "ip_address": { "count": int, "window_start": float } }
failed_login_attempts: dict = {}

MAX_ATTEMPTS = 5
WINDOW_SECONDS = 60

def check_login_rate_limit(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    current_time = time.time()
    
    attempts = failed_login_attempts.get(client_ip)
    
    if attempts:
        # if the window has expired, the count is irrelevant
        if current_time - attempts["window_start"] > WINDOW_SECONDS:
            return
            
        if attempts["count"] >= MAX_ATTEMPTS:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed login attempts. Please try again in a minute."
            )
        
def record_failed_login(request: Request):
    """Call this function when a login fails to increment the counter for the IP."""
    client_ip = request.client.host if request.client else "unknown"
    current_time = time.time()
    
    attempts = failed_login_attempts.get(client_ip)
    
    # start a new tracking window if none exists or the old one expired
    if not attempts or current_time - attempts["window_start"] > WINDOW_SECONDS:
        failed_login_attempts[client_ip] = {"count": 1, "window_start": current_time}
    else:
        failed_login_attempts[client_ip]["count"] += 1

def reset_failed_login(request: Request):
    """Optional: Reset the tracking counter upon a successful login."""
    client_ip = request.client.host if request.client else "unknown"
    if client_ip in failed_login_attempts:
        del failed_login_attempts[client_ip]
