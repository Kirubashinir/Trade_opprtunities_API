# Trade Opportunities API

A production-ready FastAPI service that analyzes market data and provides AI-powered trade opportunity insights for specific sectors in India.

## 🎯 Features

✅ **FastAPI Backend** - Async handling with proper error responses and comprehensive documentation
✅ **AI Integration** - Google Gemini API for intelligent market analysis
✅ **Web Search** - DuckDuckGo integration for real-time market data collection
✅ **Security** - JWT authentication with session management
✅ **Rate Limiting** - Per-session rate limiting to prevent abuse
✅ **Input Validation** - Pydantic models for request validation
✅ **Markdown Reports** - Generate structured market analysis reports
✅ **Clean Architecture** - Modular separation of concerns (routes, services, utils)
✅ **Comprehensive Logging** - Debug-friendly logging throughout the application
✅ **API Documentation** - Auto-generated Swagger UI and ReDoc documentation

## 📋 Prerequisites

- Python 3.9+
- pip or poetry
- Google Gemini API Key (free tier available at [Google AI Studio](https://makersuite.google.com/app/apikey))

## 🚀 Quick Start

### 1. Clone the Repository

```bash
cd trade-opportunities-api
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root:

```env
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# JWT Configuration
SECRET_KEY=your-secret-key-change-in-production

# Rate Limiting
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW_SECONDS=60

# Session Configuration
SESSION_TIMEOUT_MINUTES=30
```

**Getting Gemini API Key:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the generated key to your `.env` file

### 5. Run the Application

```bash
# Development server with auto-reload
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at:
- **API**: `http://localhost:8000`
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 📚 API Endpoints

### 1. Get Access Token

```bash
POST /api/token
```

**Request:**
```json
{
  "user_id": "optional_user_id"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### 2. Analyze Sector (Main Endpoint)

```bash
GET /api/analyze/{sector}?depth=detailed
```

**Parameters:**
- `sector` (required): Sector name (e.g., `pharmaceuticals`, `technology`, `agriculture`)
- `depth` (optional): Analysis depth - `brief` or `detailed` (default: `detailed`)
- `Authorization` (header, optional): Bearer token for authenticated requests

**Supported Sectors:**
- pharmaceuticals
- technology
- agriculture
- textiles
- automotive
- energy
- manufacturing
- real_estate
- finance
- logistics

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/analyze/pharmaceuticals?depth=detailed" \
  -H "Authorization: Bearer your_access_token"
```

**Response:**
```json
{
  "status": "success",
  "sector": "pharmaceuticals",
  "report_markdown": "# Pharmaceuticals Sector Analysis\n\n## Market Overview\n...",
  "timestamp": "2024-01-15T10:30:00.123456",
  "session_id": "12345-67890-abcdef"
}
```

### 3. Get Supported Sectors

```bash
GET /api/supported-sectors
```

**Response:**
```json
{
  "supported_sectors": ["pharmaceuticals", "technology", ...],
  "count": 10
}
```

### 4. Health Check

```bash
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication:

1. **Guest Access**: No token needed; system creates guest sessions automatically
2. **Authenticated Access**: Obtain a token via `/api/token` endpoint
3. **Session Management**: Each user/session is tracked separately for rate limiting

### Example Workflow

```bash
# Step 1: Get token
TOKEN=$(curl -X POST "http://localhost:8000/api/token" -H "Content-Type: application/json" \
  -d '{"user_id":"user123"}' | jq -r '.access_token')

# Step 2: Use token for authenticated request
curl -X GET "http://localhost:8000/api/analyze/pharmaceuticals" \
  -H "Authorization: Bearer $TOKEN"
```

## ⚡ Rate Limiting

The API implements rate limiting per session:

- **Default Limit**: 10 requests per 60 seconds
- **Configurable**: Adjust `RATE_LIMIT_REQUESTS` and `RATE_LIMIT_WINDOW_SECONDS` in `.env`
- **Response**: Returns `429 Too Many Requests` with retry-after information

## 🏗️ Project Structure

```
trade-opportunities-api/
│
├── app/
│   ├── __init__.py                 # App package initialization
│   ├── main.py                     # FastAPI app creation and configuration
│   ├── config.py                   # Settings and configuration
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analyze.py              # API endpoints (analyze, token, health)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_collector.py       # Web search and data collection
│   │   └── ai_analyzer.py          # Gemini AI analysis service
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── auth.py                 # JWT authentication
│   │   ├── rate_limiter.py         # Rate limiting logic
│   │   └── session_store.py        # Session management (in-memory)
│   │
│   └── models/
│       ├── __init__.py
│       └── request_models.py       # Pydantic request/response schemas
│
├── requirements.txt                # Project dependencies
├── .env                            # Environment variables (create this)
├── .env.example                    # Example environment variables
└── README.md                       # This file
```

## 🔍 How It Works

### 1. Request Flow

```
Client Request
    ↓
Authentication (JWT verification)
    ↓
Input Validation (Pydantic)
    ↓
Rate Limiting Check
    ↓
Session Management
    ↓
Data Collection (Web Search)
    ↓
AI Analysis (Gemini API)
    ↓
Markdown Report Generation
    ↓
Response to Client
```

### 2. Data Collection

- Uses **DuckDuckGo API** for web search (no key required)
- Collects recent news and market data for the specified sector
- Falls back to general sector information if real-time data unavailable

### 3. AI Analysis

- Sends collected data to **Google Gemini API**
- Generates structured market analysis with:
  - Executive Summary
  - Market Overview
  - Trade Opportunities
  - Challenges
  - Recommendations
- Falls back to templated report if API unavailable

## 🧪 Testing the API

### Using cURL

```bash
# Get supported sectors
curl http://localhost:8000/api/supported-sectors

# Get health status
curl http://localhost:8000/api/health

# Analyze pharmaceuticals sector
curl "http://localhost:8000/api/analyze/pharmaceuticals?depth=detailed"

# Analyze with custom depth
curl "http://localhost:8000/api/analyze/technology?depth=brief"
```

### Using Python

```python
import httpx
import json

BASE_URL = "http://localhost:8000"

# Get token
response = httpx.post(f"{BASE_URL}/api/token", json={"user_id": "user123"})
token = response.json()["access_token"]

# Analyze sector
headers = {"Authorization": f"Bearer {token}"}
response = httpx.get(
    f"{BASE_URL}/api/analyze/pharmaceuticals?depth=detailed",
    headers=headers
)
result = response.json()

# Print markdown report
print(result["report_markdown"])
```

### Using JavaScript/Node.js

```javascript
const BASE_URL = "http://localhost:8000";

// Get token
const tokenRes = await fetch(`${BASE_URL}/api/token`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ user_id: "user123" })
});
const { access_token } = await tokenRes.json();

// Analyze sector
const analyzeRes = await fetch(
  `${BASE_URL}/api/analyze/pharmaceuticals?depth=detailed`,
  {
    headers: { "Authorization": `Bearer ${access_token}` }
  }
);
const report = await analyzeRes.json();
console.log(report.report_markdown);
```

## 📝 Response Examples

### Successful Analysis Response

```json
{
  "status": "success",
  "sector": "pharmaceuticals",
  "report_markdown": "# Pharmaceuticals Sector Analysis\n\n## Executive Summary\n...",
  "timestamp": "2024-01-15T10:30:00.123456",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Rate Limit Response

```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds."
}
```

### Invalid Sector Response

```json
{
  "detail": "Unsupported sector. Supported sectors: pharmaceuticals, technology, agriculture, ..."
}
```

## 🐛 Troubleshooting

### Issue: "GEMINI_API_KEY not provided"

**Solution**: Add your Gemini API key to `.env` file. The app will still work with a fallback templated report.

### Issue: "Rate limit exceeded"

**Solution**: Wait for the specified time or use a different session/user ID.

### Issue: "DuckDuckGo search failed"

**Solution**: Check your internet connection. The app will still generate a report with fallback content.

### Issue: "Port 8000 already in use"

**Solution**: Use a different port:
```bash
python -m uvicorn app.main:app --reload --port 8001
```

## 🔒 Security Considerations

### Current Implementation
- ✅ JWT authentication with expiration
- ✅ Input validation with Pydantic
- ✅ Rate limiting per session
- ✅ Sector whitelist to prevent injection

### For Production Deployment
- 🔧 Change `SECRET_KEY` to a strong random value
- 🔧 Use HTTPS only
- 🔧 Implement CORS whitelist (remove `allow_origins=["*"]`)
- 🔧 Add API key authentication for endpoints
- 🔧 Use database instead of in-memory storage
- 🔧 Add request logging and monitoring
- 🔧 Implement GDPR/privacy compliance
- 🔧 Add rate limiting at infrastructure level (nginx, load balancer)

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| fastapi | Web framework |
| uvicorn | ASGI server |
| pydantic | Data validation |
| python-jose | JWT handling |
| google-generativeai | Gemini API client |
| duckduckgo-search | Web search |
| httpx | Async HTTP client |
| python-dotenv | Environment variables |

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Google Gemini API Docs](https://ai.google.dev/)
- [JWT Authentication Guide](https://tools.ietf.org/html/rfc7519)
- [DuckDuckGo Search API](https://github.com/deedy5/duckduckgo_search)

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI, Gemini AI, and Python**
