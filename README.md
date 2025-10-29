# Google Calendar Agent API

구글 캘린더 작성 에이전트 애플리케이션 - 자연어로 일정을 입력하면 AI가 자동으로 파싱하여 구글 캘린더에 이벤트를 생성하는 FastAPI 백엔드 애플리케이션입니다.

## 주요 기능

- **🤖 AI 자연어 처리**: OpenAI GPT를 사용하여 한국어 자연어 입력을 자동으로 파싱
- **📅 구글 캘린더 통합**: OAuth 2.0을 통한 구글 캘린더 연동 및 자동 동기화
- **📝 이벤트 관리**: 일정 생성, 조회, 수정, 삭제 (CRUD)
- **🔐 사용자 인증**: JWT 기반 보안 인증 시스템
- **🔄 자동 동기화**: 생성된 이벤트를 구글 캘린더에 자동으로 동기화
- **📊 완전한 API 문서**: Swagger/OpenAPI 자동 문서화

## 기술 스택

- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL with SQLAlchemy (Async)
- **Cache**: Redis
- **AI**: OpenAI GPT-4
- **Authentication**: JWT (JSON Web Tokens)
- **Google Calendar API**: OAuth 2.0
- **Migration**: Alembic
- **Testing**: pytest with async support
- **Containerization**: Docker & Docker Compose

## 프로젝트 구조

```
app/
├── api/                    # API 라우트
│   ├── deps.py            # 공유 의존성
│   └── routes/
│       └── v1/            # API v1 엔드포인트
│           ├── health.py  # 헬스체크
│           ├── auth.py    # 인증
│           ├── users.py   # 사용자 관리
│           ├── events.py  # 이벤트 관리
│           └── calendar.py # 캘린더 연동
├── core/                  # 핵심 설정
│   ├── config.py         # 환경 설정
│   └── security.py       # 보안 유틸리티
├── db/                    # 데이터베이스
│   ├── base.py           # Base 모델
│   ├── session.py        # DB 세션
│   └── models/           # SQLAlchemy 모델
├── schemas/              # Pydantic 스키마
├── services/             # 비즈니스 로직
│   ├── ai_agent.py      # AI 파싱 서비스
│   ├── google_calendar.py # 구글 캘린더 서비스
│   └── event_service.py  # 이벤트 서비스
├── utils/                # 유틸리티
└── main.py              # 애플리케이션 진입점
```

## 설치 및 실행

### 1. 환경 설정

```bash
# 저장소 클론
git clone <repository-url>
cd workspace

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어 필요한 값들을 설정하세요
```

### 2. 필수 환경 변수

`.env` 파일에서 다음 값들을 설정해야 합니다:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/calendar_agent

# Security
SECRET_KEY=your-secret-key-here-change-in-production

# Google OAuth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/calendar/callback

# OpenAI
OPENAI_API_KEY=your-openai-api-key
```

### 3. Docker를 사용한 실행 (권장)

```bash
# 모든 서비스 시작 (API, PostgreSQL, Redis)
docker-compose up -d

# 로그 확인
docker-compose logs -f app

# 서비스 중지
docker-compose down
```

API는 `http://localhost:8000`에서 접근 가능합니다.

### 4. 로컬 개발 환경

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 데이터베이스 마이그레이션
alembic upgrade head

# 개발 서버 실행
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 데이터베이스 마이그레이션

```bash
# 새 마이그레이션 생성
alembic revision --autogenerate -m "Add new table"

# 마이그레이션 적용
alembic upgrade head

# 마이그레이션 롤백
alembic downgrade -1

# 현재 버전 확인
alembic current

# 마이그레이션 히스토리
alembic history
```

## API 사용 예시

### 1. 회원가입

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "홍길동",
    "password": "SecurePass123"
  }'
```

### 2. 로그인

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123"
  }'
```

### 3. 구글 캘린더 연동

```bash
# OAuth URL 가져오기
curl -X GET "http://localhost:8000/api/v1/calendar/auth-url" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# 반환된 URL로 브라우저에서 접속하여 Google 계정 연동
```

### 4. 자연어로 일정 생성

```bash
curl -X POST "http://localhost:8000/api/v1/events" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "natural_language_input": "내일 오후 3시에 팀 미팅"
  }'
```

### 5. 일정 목록 조회

```bash
curl -X GET "http://localhost:8000/api/v1/events" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## API 문서

애플리케이션 실행 후 다음 URL에서 자동 생성된 API 문서를 확인할 수 있습니다:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 자연어 입력 예시

AI가 이해할 수 있는 다양한 한국어 표현:

- "내일 오후 3시에 팀 미팅"
- "다음주 월요일 10시부터 12시까지 프로젝트 회의"
- "오늘 저녁 7시 강남역에서 저녁 약속"
- "12월 25일 오전 9시 연말 파티"
- "매주 화요일 2시 주간 보고"

## 테스트

```bash
# 모든 테스트 실행
pytest

# 커버리지와 함께 실행
pytest --cov=app

# 특정 테스트만 실행
pytest tests/integration/test_auth.py

# Verbose 모드
pytest -v
```

## 보안 고려사항

- ✅ JWT 기반 인증
- ✅ 비밀번호 해싱 (bcrypt)
- ✅ CORS 설정
- ✅ 보안 헤더 적용
- ✅ SQL Injection 방지 (ORM 사용)
- ✅ 입력 검증 (Pydantic)
- ✅ Rate Limiting 지원

## 환경별 설정

### 개발 환경
- DEBUG=true
- 자세한 로깅
- Swagger UI 활성화

### 프로덕션 환경
- DEBUG=false
- 최소한의 로깅
- HTTPS 필수
- 보안 헤더 강화
- Swagger UI 비활성화

## 모니터링

헬스체크 엔드포인트:

```bash
curl http://localhost:8000/api/v1/health
```

응답:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## 문제 해결

### 데이터베이스 연결 오류
```bash
# PostgreSQL 컨테이너 확인
docker-compose ps

# PostgreSQL 로그 확인
docker-compose logs db
```

### OpenAI API 오류
- API 키가 올바른지 확인
- 계정에 충분한 크레딧이 있는지 확인
- 네트워크 연결 확인

### 구글 캘린더 연동 실패
- Google Cloud Console에서 OAuth 2.0 클라이언트 ID 설정 확인
- Redirect URI가 정확히 설정되었는지 확인
- Google Calendar API가 활성화되었는지 확인

## 라이센스

MIT License

## 기여

이슈와 풀 리퀘스트를 환영합니다!

## 지원

문제가 있거나 질문이 있으시면 이슈를 생성해 주세요.
