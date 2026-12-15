import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from server.config import settings
from server.exceptions.app_exception import AppException
from jwt import PyJWKClient

security=HTTPBearer()
jwks_client=PyJWKClient(f"{settings.SUPABASE_URL}/auth/v1/.well-known/jwks.json")

def get_current_user_id(credentials:HTTPAuthorizationCredentials =Depends(security))->str:
    token = credentials.credentials
    try:
        signing_key=jwks_client.get_signing_key_from_jwt(token)
        payload=jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256"],
            audience="authenticated"
        )

        user_id=payload.get("sub")
        
        if not user_id:
            raise AppException("Invalid authentication token", status_code=401)
        
        return user_id
    except jwt.ExpiredSignatureError:
            raise AppException("Token has expired. Please log in again.", status_code=401)
    except jwt.InvalidTokenError:
        raise AppException("Invalid authentication token", status_code=401)