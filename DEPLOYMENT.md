# Trade Opportunities API - Deployment Guide

## Local Development Setup

### 1. Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Git
- Google Gemini API key (optional, free tier available)

### 2. Clone and Setup

```bash
# Navigate to project directory
cd trade-opportunities-api

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# Add your Gemini API key:
# GEMINI_API_KEY=your_key_here
```

### 4. Run Development Server

```bash
# Simple start
python run.py

# With auto-reload (for development)
python run.py --reload

# Custom port
python run.py --port 8001

# With specific log level
python run.py --log-level debug
```

Access the API at: `http://localhost:8000`

---

## Production Deployment

### Option 1: Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - SECRET_KEY=${SECRET_KEY}
      - RATE_LIMIT_REQUESTS=20
      - RATE_LIMIT_WINDOW_SECONDS=60
    restart: unless-stopped
```

Build and run:

```bash
docker-compose up -d
```

### Option 2: AWS Deployment (EC2 + Gunicorn + Nginx)

1. **Launch EC2 Instance**
   - AMI: Ubuntu 22.04 LTS
   - Instance type: t3.micro or larger

2. **Install Dependencies**

```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx supervisor -y

# Clone project
git clone <your-repo-url>
cd trade-opportunities-api

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt gunicorn
```

3. **Configure Supervisor**

Create `/etc/supervisor/conf.d/trade-api.conf`:

```ini
[program:trade-api]
command=/home/ubuntu/trade-opportunities-api/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
directory=/home/ubuntu/trade-opportunities-api
user=ubuntu
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/trade-api.log
environment=PATH="/home/ubuntu/trade-opportunities-api/venv/bin",GEMINI_API_KEY="your_key"
```

4. **Configure Nginx**

Create `/etc/nginx/sites-available/trade-api`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

5. **Start Services**

```bash
sudo systemctl start supervisor
sudo systemctl enable supervisor
sudo systemctl start nginx
sudo systemctl enable nginx
```

### Option 3: Heroku Deployment

1. **Create Procfile:**

```
web: gunicorn -w 4 app.main:app
```

2. **Create requirements.txt** (already done)

3. **Deploy:**

```bash
heroku create your-app-name
heroku config:set GEMINI_API_KEY=your_key
git push heroku main
```

### Option 4: Google Cloud Run

1. **Create Dockerfile** (see Docker section)

2. **Deploy:**

```bash
gcloud run deploy trade-opportunities-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars GEMINI_API_KEY=your_key \
  --allow-unauthenticated
```

---

## Production Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `GEMINI_API_KEY` environment variable
- [ ] Configure HTTPS/SSL certificate
- [ ] Set up database for session storage (optional)
- [ ] Enable CORS whitelist (remove `allow_origins=["*"]`)
- [ ] Set up monitoring and logging (CloudWatch, Datadog, etc.)
- [ ] Configure backups for any persistent data
- [ ] Set up rate limiting at infrastructure level
- [ ] Enable request logging and audit trails
- [ ] Configure health checks for load balancer
- [ ] Set up alerting for errors
- [ ] Test all endpoints in production environment
- [ ] Document API changes and versioning strategy

---

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancer Setup**
   - Use AWS ELB, Google Cloud Load Balancing, or NGINX
   - Configure health checks to `/api/health`
   - Enable session stickiness for rate limiting

2. **Multiple Instances**
   - Deploy API to multiple servers
   - Share rate limiting data using Redis
   - Use database for session persistence

3. **Database Migration**

Replace in-memory storage with persistent database:

```python
# services/session_storage.py
from sqlalchemy import create_engine
# ... database implementation
```

### Caching

- Cache Gemini API responses using Redis
- Cache web search results for common sectors
- Implement TTL-based cache invalidation

### Monitoring

```bash
# Install monitoring tools
pip install prometheus-client

# Add metrics to FastAPI
from prometheus_client import Counter, Histogram

request_count = Counter('requests_total', 'Total requests')
request_duration = Histogram('request_duration_seconds', 'Request duration')
```

---

## Performance Optimization

1. **Async Operations**
   - All I/O operations are already async
   - Consider async database queries if using database

2. **Caching Strategy**
   - Cache sector metadata
   - Cache Gemini responses for 1 hour
   - Use Redis for distributed caching

3. **API Concurrency**
   - Increase worker count based on CPU cores
   - Formula: `workers = (2 × CPU cores) + 1`

4. **Resource Limits**
   - Set timeouts for external API calls
   - Implement request size limits
   - Use connection pooling

---

## Monitoring and Logging

### Logging

```python
import logging
from logging.handlers import RotatingFileHandler

# Configure rotating file handler
handler = RotatingFileHandler(
    'api.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)
```

### Health Monitoring

Use `/api/health` endpoint with monitoring tools:

- **AWS CloudWatch:** Create alarms on endpoint failures
- **Datadog:** Monitor API response times and error rates
- **New Relic:** Track application performance

### Error Tracking

Integrate Sentry for error monitoring:

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()]
)
```

---

## Security Hardening

1. **API Key Management**
   - Use AWS Secrets Manager or Google Secret Manager
   - Rotate keys regularly
   - Never commit keys to version control

2. **HTTPS/TLS**
   - Obtain SSL certificate (Let's Encrypt free option)
   - Force HTTPS redirect
   - Set HSTS headers

3. **Rate Limiting Enhancement**
   - Use Redis for distributed rate limiting
   - Implement IP-based rate limiting
   - Add CAPTCHA for suspicious patterns

4. **Input Validation**
   - Already implemented with Pydantic
   - Consider additional sanitization for sector input

5. **CORS Configuration**
   ```python
   # Production CORS
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://yourdomain.com"],
       allow_credentials=True,
       allow_methods=["GET", "POST"],
       allow_headers=["Authorization", "Content-Type"],
   )
   ```

---

## Troubleshooting

### High Memory Usage

- Increase cleanup frequency for expired sessions
- Implement session persistence with Redis
- Monitor and profile application

### Slow Response Times

- Check external API performance (Gemini, DuckDuckGo)
- Enable caching
- Increase worker count
- Consider CDN for static content

### Rate Limiting Issues

- Verify rate limiter configuration
- Check for clock skew between servers
- Consider moving to Redis-based rate limiting

---

## Support and Resources

- **FastAPI Docs:** https://fastapi.tiangolo.com/deployment/
- **Python Logging:** https://docs.python.org/3/library/logging.html
- **Uvicorn Settings:** https://www.uvicorn.org/settings/
- **Docker Best Practices:** https://docs.docker.com/develop/dev-best-practices/
