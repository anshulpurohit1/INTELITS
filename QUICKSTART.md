# 🚀 Quick Start Guide - Google Gemini AI Support System

## ✅ System Status

**AI Provider:** Google Gemini 1.5 Pro  
**API Key:** Already configured in `.env.docker`  
**Status:** Ready to deploy!

## 🎯 One-Command Startup

```powershell
# Start everything (first time)
docker-compose --env-file .env.docker up --build -d

# Or use the setup script
.\docker-setup.ps1
```

## 🌐 Access URLs (After Startup)

| Service | URL | Credentials |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | - |
| **Backend API** | http://localhost:8000/api/ | - |
| **API Docs** | http://localhost:8000/api/docs/ | Interactive Swagger UI |
| **Admin Panel** | http://localhost:8000/admin | admin / admin123 |

## 👥 Default User Accounts

| Role | Username | Password | Location |
|------|----------|----------|----------|
| Admin | admin | admin123 | CTP |
| Manager | manager_ctp | manager123 | CTP |
| Manager | manager_mohali | manager123 | MOHALI |
| Agent | agent_ctp_1 | agent123 | CTP |
| Agent | agent_mohali_1 | agent123 | MOHALI |
| User | user_ctp | user123 | CTP |
| User | user_mohali | user123 | MOHALI |

## 🤖 AI Features Available

### 1. **Auto-Classification**
When a ticket is created, Gemini AI automatically:
- ✅ Categorizes: HARDWARE, SOFTWARE, NETWORK, ACCESS, EMAIL, OTHER
- ✅ Assigns priority: LOW, MEDIUM, HIGH, CRITICAL
- ✅ Extracts keywords
- ✅ Detects security issues

### 2. **Auto-Response** (85% confidence threshold)
For common issues in SOFTWARE, ACCESS, EMAIL categories:
- ✅ Generates detailed step-by-step solutions
- ✅ Provides troubleshooting steps
- ✅ Estimates resolution time
- ✅ Auto-sends if confidence ≥ 85%

### 3. **Smart Knowledge Base Search**
- ✅ Semantic search using Gemini
- ✅ Relevance scoring
- ✅ Context-aware recommendations

### 4. **Agent Resolution Suggestions**
Helps agents with:
- ✅ Step-by-step resolution procedures
- ✅ Alternative approaches
- ✅ Risk assessments
- ✅ Time estimates

### 5. **Escalation Prediction**
AI analyzes if ticket should be escalated based on:
- ✅ Priority and age
- ✅ SLA breach risk
- ✅ Complexity assessment
- ✅ User impact

## 🔗 API Endpoints

### Authentication
```bash
# Login
POST http://localhost:8000/api/auth/login/
{
  "username": "admin",
  "password": "admin123"
}

# Response includes access and refresh tokens
```

### Tickets
```bash
# Create ticket (AI auto-classifies)
POST http://localhost:8000/api/tickets/
Authorization: Bearer <your_token>
{
  "title": "Printer not working",
  "description": "HP LaserJet printer won't print. Shows offline status.",
  "department": "IT"
}

# AI will auto-set: category=HARDWARE, priority=MEDIUM

# Get AI suggestions for ticket
GET http://localhost:8000/api/tickets/{id}/ai_suggest/
Authorization: Bearer <your_token>
```

### Knowledge Base
```bash
# Search KB (uses Gemini)
GET http://localhost:8000/api/knowledge/?search=printer+offline
Authorization: Bearer <your_token>
```

## 🐳 Docker Commands

```powershell
# Start all services
docker-compose --env-file .env.docker up -d

# Stop all services
docker-compose down

# View logs (all services)
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f celery_worker

# Restart a service
docker-compose restart backend

# Run Django commands
docker-compose exec backend python manage.py shell
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py migrate

# Check running containers
docker-compose ps

# View resource usage
docker stats
```

## 🧪 Testing AI Integration

### Test 1: Create a Ticket via API
```powershell
# Get auth token
$login = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login/" -Method Post -Body (@{username="admin"; password="admin123"} | ConvertTo-Json) -ContentType "application/json"
$token = $login.access

# Create ticket
$headers = @{Authorization = "Bearer $token"}
$ticket = @{
    title = "Cannot access email"
    description = "Getting password error when trying to login to Outlook"
    department = "Sales"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/tickets/" -Method Post -Headers $headers -Body $ticket -ContentType "application/json"

# Check response - should have AI-classified category and priority
```

### Test 2: View AI Response in Database
```powershell
docker-compose exec backend python manage.py shell

# In Django shell:
from apps.ai_service.models import AIResponse
AIResponse.objects.all().values('ticket__ticket_number', 'response_type', 'confidence_score')
```

### Test 3: Monitor AI Logs
```powershell
docker-compose logs -f backend | Select-String -Pattern "Gemini|AI|classification"
```

## 📊 Monitoring

### Check Service Health
```powershell
# All services status
docker-compose ps

# Database health
docker-compose exec db pg_isready -U postgres

# Redis health
docker-compose exec redis redis-cli ping

# Backend health
curl http://localhost:8000/admin/
```

### View Celery Tasks
```powershell
# Celery worker logs (background tasks)
docker-compose logs -f celery_worker

# Celery beat logs (scheduler)
docker-compose logs -f celery_beat
```

## 🛠️ Troubleshooting

### AI Not Working?

1. **Check API key:**
```powershell
cat .env.docker | Select-String GOOGLE_API_KEY
```

2. **Test API key:**
```powershell
docker-compose exec backend python manage.py shell
```
```python
import google.generativeai as genai
genai.configure(api_key="YOUR_KEY")
model = genai.GenerativeModel('gemini-1.5-pro')
response = model.generate_content("Hello, Gemini!")
print(response.text)
```

3. **Check logs:**
```powershell
docker-compose logs backend | Select-String -Pattern "Error|Exception|Gemini"
```

### Containers Won't Start?

```powershell
# Check what's using the ports
netstat -ano | findstr :8000
netstat -ano | findstr :3000
netstat -ano | findstr :5432

# Clean restart
docker-compose down -v
docker-compose --env-file .env.docker up --build
```

### Database Issues?

```powershell
# Reset database
docker-compose down -v
docker volume rm itss_postgres_data
docker-compose --env-file .env.docker up -d db
docker-compose exec backend python manage.py migrate
```

## 📈 Performance

**Expected Response Times (with Gemini):**
- Ticket classification: 1-2 seconds
- Auto-response generation: 2-4 seconds
- KB search: 1-3 seconds
- Resolution suggestions: 2-4 seconds

**API Rate Limits (Free Tier):**
- 15 requests per minute
- 1,500 requests per day
- 1 million tokens per minute

## 🔒 Security Notes

1. **Change default passwords** before production deployment
2. **API key** is stored in `.env.docker` (not in version control)
3. **JWT tokens** expire after 60 minutes (configurable)
4. **CORS** is configured for localhost (update for production)

## 📚 Documentation

- **Full Setup:** [SETUP.md](SETUP.md)
- **Docker Guide:** [DOCKER.md](DOCKER.md)
- **Gemini Migration:** [GEMINI_MIGRATION.md](GEMINI_MIGRATION.md)
- **Project Summary:** [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- **API Docs:** http://localhost:8000/api/docs/ (after startup)

## 🎉 Next Steps

1. ✅ System is building (wait for containers to start)
2. ✅ Access http://localhost:3000 in browser
3. ✅ Login with admin credentials
4. ✅ Create a test ticket
5. ✅ Watch AI auto-classify and respond
6. ✅ Check admin panel for AI responses

---

**Questions?** Check logs with: `docker-compose logs -f`

**Ready to develop?** The frontend is at `frontend/src/` - let's build the UI next! 🚀
