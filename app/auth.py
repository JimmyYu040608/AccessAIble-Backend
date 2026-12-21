from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

router = APIRouter()

# Demo account accepted by login. There is no user store
DEMO_EMAIL = "demo@accessaible.test"
DEMO_PASSWORD = "demo"
DEMO_TOKEN = "accessaible-demo-token"


# JSON body for the demo login route
class LoginBody(BaseModel):
    email: str
    password: str


# Reads a Bearer token from an Authorization header
def read_bearer_token(authorization: str | None) -> str | None:
    if authorization is None:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return token.strip()


# Returns the demo email when the token matches, otherwise raises 401
def require_demo_user(authorization: str | None) -> str:
    token = read_bearer_token(authorization)
    if token != DEMO_TOKEN:
        raise HTTPException(status_code=401, detail="Login required")
    return DEMO_EMAIL


# Returns the demo email for a valid token, or None when the header is absent
def optional_demo_user(authorization: str | None) -> str | None:
    if authorization is None or authorization.strip() == "":
        return None
    return require_demo_user(authorization)


# Accepts the one demo email and password and returns the demo token
@router.post("/auth/login")
def login(body: LoginBody):
    if body.email != DEMO_EMAIL or body.password != DEMO_PASSWORD:
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    return {"token": DEMO_TOKEN, "email": DEMO_EMAIL}


# Rejects every sign-up attempt. This prototype does not create accounts
@router.post("/auth/signup")
def signup():
    raise HTTPException(status_code=400, detail="Account creation is not available")


# Returns the signed-in demo account for a valid token
@router.get("/auth/me")
def current_user(authorization: str | None = Header(default=None)):
    email = require_demo_user(authorization)
    return {"email": email}


# Ends the client session. The demo token is not stored on the server
@router.post("/auth/logout")
def logout():
    return Response(status_code=204)
