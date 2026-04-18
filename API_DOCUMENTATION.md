# Trade Opportunities API - API Documentation

## Overview

This document provides comprehensive API documentation for the Trade Opportunities API.

## Base URL

```
http://localhost:8000
```

## Authentication

The API supports two authentication modes:

### 1. Guest Mode (No Authentication)
- No token required
- Rate limits apply per guest session
- Limited to default request limits

### 2. JWT Token Authentication
- Obtain token via `/api/token` endpoint
- Include token in `Authorization: Bearer <token>` header
- Higher rate limits and session tracking

## Endpoints

### Health Check

**Endpoint:** `GET /api/health`

**Description:** Check API health status

**Authentication:** Not required

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

**Status Code:** 200

---

### Get Token

**Endpoint:** `POST /api/token`

**Description:** Generate a new JWT access token

**Authentication:** Not required

**Request Body:**
```json
{
  "user_id": "optional_user_id"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Status Codes:**
- 200: Token successfully generated
- 500: Error generating token

---

### Get Supported Sectors

**Endpoint:** `GET /api/supported-sectors`

**Description:** Get list of all supported sector names

**Authentication:** Optional

**Response:**
```json
{
  "supported_sectors": [
    "pharmaceuticals",
    "technology",
    "agriculture",
    "textiles",
    "automotive",
    "energy",
    "manufacturing",
    "real_estate",
    "finance",
    "logistics"
  ],
  "count": 10
}
```

**Status Code:** 200

---

### Analyze Sector (Main Endpoint)

**Endpoint:** `GET /api/analyze/{sector}`

**Description:** Analyze market opportunities for a specific sector

**Authentication:** Optional (Bearer token)

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| sector | string | Yes | Sector name (e.g., pharmaceuticals, technology) |

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| depth | string | detailed | Analysis depth: "brief" or "detailed" |

**Headers:**
| Header | Type | Required | Format |
|--------|------|----------|--------|
| Authorization | string | No | Bearer <token> |

**Response:**
```json
{
  "status": "success",
  "sector": "pharmaceuticals",
  "report_markdown": "# Pharmaceuticals Sector Analysis\n\n## Market Overview\n...",
  "timestamp": "2024-01-15T10:30:00.123456",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Status Codes:**
- 200: Analysis successful
- 400: Invalid sector or parameters
- 401: Authentication required or invalid
- 429: Rate limit exceeded
- 500: Server error

**Error Responses:**

```json
{
  "detail": "Unsupported sector. Supported sectors: pharmaceuticals, technology, ..."
}
```

```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds."
}
```

---

## Rate Limiting

Rate limiting is applied per session/user:

- **Limit:** 10 requests per 60 seconds (configurable)
- **Response Header:** `Retry-After` (seconds)
- **Status Code:** 429 (Too Many Requests)

### Rate Limit Headers

```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 5
X-RateLimit-Reset: 1642252800
```

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Errors

| Code | Error | Cause | Solution |
|------|-------|-------|----------|
| 400 | Invalid sector | Sector not in supported list | Use `/api/supported-sectors` to get valid sectors |
| 401 | Invalid authentication | Missing or invalid token | Obtain token via `/api/token` endpoint |
| 429 | Rate limit exceeded | Too many requests | Wait and retry after the specified time |
| 500 | Internal server error | Unexpected error on server | Check logs and retry |

---

## Examples

### Example 1: Get Token and Analyze

```bash
# Step 1: Get access token
curl -X POST http://localhost:8000/api/token \
  -H "Content-Type: application/json" \
  -d '{"user_id":"trader123"}'

# Step 2: Use token to analyze sector
curl -X GET "http://localhost:8000/api/analyze/pharmaceuticals?depth=detailed" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Example 2: Guest Analysis

```bash
# No token needed for guest mode
curl -X GET "http://localhost:8000/api/analyze/technology?depth=brief"
```

### Example 3: Save Report as Markdown File

```bash
# Get analysis and save to file
curl -X GET "http://localhost:8000/api/analyze/agriculture" \
  -H "Authorization: Bearer YOUR_TOKEN" | jq -r '.report_markdown' > sector_report.md
```

---

## Response Time

Typical response times:
- **Health Check:** < 100ms
- **Token Generation:** 50-200ms
- **Sector Analysis:** 5-30 seconds (includes web search and AI analysis)

---

## Data Retention

- **Sessions:** Expire after 30 minutes of inactivity
- **Reports:** Not stored (generated on request)
- **Logs:** In-memory, cleared on application restart

---

## Rate Limiting Strategy

The API uses a sliding window rate limiting approach:

1. Each session is tracked separately
2. Requests are counted within a 60-second window
3. When limit is reached, requests are rejected until window expires
4. Window resets after 60 seconds

---

## API Versioning

Current API Version: **1.0.0**

- Endpoint: `/api`
- Prefix: All endpoints start with `/api`

Future versions will be backwards compatible or use versioned paths (e.g., `/api/v2`).

---

## Best Practices

1. **Obtain Token:** Get a token via `/api/token` for better session tracking
2. **Check Supported Sectors:** Always verify sector name before making requests
3. **Handle Rate Limits:** Implement exponential backoff for retries
4. **Error Handling:** Always check status codes and handle errors gracefully
5. **Markdown Processing:** Use a markdown parser to render reports beautifully

---

## Changelog

### Version 1.0.0 (Initial Release)
- ✅ Single sector analysis endpoint
- ✅ JWT authentication
- ✅ Rate limiting per session
- ✅ Gemini AI integration
- ✅ Web search integration
- ✅ Markdown report generation
