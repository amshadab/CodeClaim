from fastapi import Depends,HTTPException,status
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from jwt import PyJWKClient
import jwt
from server.config import settings

JWKS_URL = f"{settings.SUPABASE_URL}/auth/v1/.well-known/jwks.json"

ISSUER = f"{settings.SUPABASE_URL}/auth/v1"

security=HTTPBearer()
jwks_client=PyJWKClient(JWKS_URL)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token=credentials.credentials
    
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        
        payload=jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256"],
            audience="authenticated",
            issuer=ISSUER
        )
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

def get_current_user_id(
    user: dict = Depends(get_current_user)
):
    return user["sub"]