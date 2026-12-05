import jwt
from jwt import PyJWKClient
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()

# 1. CORS 설정 (Vue 개발 서버인 localhost:5173 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Keycloak 설정값 (본인의 Realm과 Vue Client ID로 변경하세요)
KEYCLOAK_URL = "http://localhost:8081"
REALM_NAME = "my-service-realm"
CLIENT_ID = "my-web-01"

JWKS_URL = f"{KEYCLOAK_URL}/realms/{REALM_NAME}/protocol/openid-connect/certs"
ISSUER_URL = f"{KEYCLOAK_URL}/realms/{REALM_NAME}"

# 공개키를 캐싱해서 가져오는 클라이언트
jwks_client = PyJWKClient(JWKS_URL, cache_keys=True)
security = HTTPBearer()


# 3. 토큰 검증 의존성 (Dependency)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    try:
        # 토큰 헤더의 kid에 맞는 공개키 조회
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        # 서명, 만료시간(exp), 발급자(iss) 검증
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER_URL,
            options={"verify_aud": False},  # Keycloak 기본 Access Token은 aud가 'account'이므로 아래 azp로 검증
        )

        # 우리 Vue 앱(Client ID)에서 발급된 토큰인지 확인
        if payload.get("azp") != CLIENT_ID:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="허용되지 않은 클라이언트에서 발급된 토큰입니다.",
            )

        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="토큰이 만료되었습니다.",
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"유효하지 않은 토큰입니다: {str(e)}",
        )


# 4. API 엔드포인트 예시
@app.get("/api/public")
def public_endpoint():
    return {"message": "누구나 접근 가능한 공개 API입니다."}


@app.get("/api/me")
def get_my_info(user: dict = Depends(get_current_user)):
    # user 딕셔너리 안에 Keycloak JWT 클레임 정보가 모두 들어있습니다.
    return {
        "message": "인증 성공!",
        "user_id": user.get("sub"),
        "username": user.get("preferred_username"),
        "email": user.get("email"),
        "roles": user.get("realm_access", {}).get("roles", []),
    }