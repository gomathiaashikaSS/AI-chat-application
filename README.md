# Week 5 Day 5 – Task 2
## Streaming and Rate Limiting

### Objectives
- Implement streaming chat using FastAPI StreamingResponse.
- Store user and assistant messages in PostgreSQL.
- Implement API-key-based rate limiting.
- Allow a maximum of 20 messages per API key per hour.
- Return HTTP 429 with Retry-After when the limit is exceeded.
- Implement Tenacity retries for LLM failures.
- Track token usage and cost per session.
- Verify streaming using curl -N.
- Verify session isolation.

### Technologies
- Python 3.13
- FastAPI
- PostgreSQL
- SQLAlchemy
- Tenacity
- Pytest
- StreamingResponse

### Run the application

```powershell
uvicorn app.main:app --reload
```

### Run tests

```powershell
pytest -v
```

### Run coverage

```powershell
pytest --cov=app --cov-report=term-missing
```

### Expected rate-limit response

HTTP 429:

```json
{
  "detail": "Rate limit exceeded"
}
```

### Learning concepts
Streaming, database persistence, rate limiting, retries, token tracking, cost tracking, and session isolation.