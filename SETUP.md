# AI-Powered IT Support System - Complete Setup Guide

## 🎯 Project Overview

This is an enterprise-grade AI-powered IT helpdesk system featuring:
- Intelligent ticket management with Claude Sonnet 4.5
- Automated responses and ticket classification
- Multi-location support (CTP, MOHALI)
- Role-based access control
- Real-time WebSocket notifications
- SLA management and breach alerts
- Comprehensive analytics dashboard

## 📋 Prerequisites

### System Requirements
- Python 3.10+ 
- Node.js 18+
- PostgreSQL 16+
- Redis 7+
- Git

### API Keys Required
- Anthropic Claude API Key (for AI features)

## 🚀 Backend Setup (Django)

### Step 1: Navigate to Backend Directory
```powershell
cd d:\ITSS\backend
```

### Step 2: Create Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure:
```env
# Django
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (Install PostgreSQL first)
DB_NAME=itss_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

# Redis (Install Redis first)
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# AI Configuration (REQUIRED)
ANTHROPIC_API_KEY=your-anthropic-api-key-here
CLAUDE_MODEL=claude-sonnet-4-20250514
AI_CONFIDENCE_THRESHOLD=0.85

# Email (Optional - use console backend for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Application Settings
AUTO_RESPONSE_CATEGORIES=SOFTWARE,ACCESS,EMAIL
SLA_CHECK_INTERVAL_MINUTES=5
MAX_TICKET_ATTACHMENTS=10
MAX_ATTACHMENT_SIZE_MB=25
BUSINESS_HOURS_START=9
BUSINESS_HOURS_END=18

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Step 5: Create PostgreSQL Database
```powershell
# Using PostgreSQL CLI
psql -U postgres

# In PostgreSQL prompt:
CREATE DATABASE itss_db;
CREATE USER itss_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE itss_db TO itss_user;
\q
```

### Step 6: Run Migrations
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Create Superuser
```powershell
python manage.py createsuperuser
```

### Step 8: Create Initial Data (Optional)
Create a file `create_sample_data.py` in the backend directory:
```python
# Run with: python manage.py shell < create_sample_data.py
from django.contrib.auth import get_user_model
from apps.sla.models import SLAPolicy
from apps.shifts.models import ShiftTemplate

User = get_user_model()

# Create sample agents
agent1 = User.objects.create_user(
    username='agent1',
    email='agent1@example.com',
    password='password123',
    role='AGENT',
    location='CTP',
    department='IT Support',
    first_name='John',
    last_name='Agent'
)

# Create SLA policies
SLAPolicy.objects.create(
    name='Critical Priority SLA',
    location='ALL',
    priority_level='CRITICAL',
    response_time_minutes=15,
    resolution_time_minutes=120,
    business_hours_only=False,
    is_active=True
)

SLAPolicy.objects.create(
    name='High Priority SLA',
    location='ALL',
    priority_level='HIGH',
    response_time_minutes=30,
    resolution_time_minutes=240,
    business_hours_only=True,
    is_active=True
)

print("Sample data created successfully!")
```

### Step 9: Start Development Server
```powershell
python manage.py runserver
```

Server will run at: http://localhost:8000

### Step 10: Start Celery Worker (New Terminal)
```powershell
cd d:\ITSS\backend
.\venv\Scripts\activate
celery -A config worker -l info --pool=solo
```

### Step 11: Start Celery Beat (New Terminal)
```powershell
cd d:\ITSS\backend
.\venv\Scripts\activate
celery -A config beat -l info
```

### Step 12: Access Admin Panel
Navigate to: http://localhost:8000/admin
Login with superuser credentials

## 🎨 Frontend Setup (React + TypeScript)

### Step 1: Navigate to Frontend Directory
```powershell
cd d:\ITSS\frontend
```

### Step 2: Install Dependencies
```powershell
npm install
```

If you encounter errors, try:
```powershell
npm install --legacy-peer-deps
```

### Step 3: Configure Environment
```powershell
Copy-Item .env.example .env
```

Content should be:
```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_BASE_URL=ws://localhost:8000/ws
```

### Step 4: Start Development Server
```powershell
npm run dev
```

Frontend will run at: http://localhost:3000

## 📦 Additional Frontend Files Needed

The following files need to be created in the frontend:

### Authentication Store (`src/store/authStore.ts`)
```typescript
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: number
  username: string
  email: string
  role: string
  location: string
  full_name: string
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
  setUser: (user: User) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      login: async (username: string, password: string) => {
        // Implement login logic
        const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/auth/login/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username, password }),
        })
        const data = await response.json()
        set({ user: data.user, token: data.access, isAuthenticated: true })
      },
      logout: () => {
        set({ user: null, token: null, isAuthenticated: false })
      },
      setUser: (user: User) => {
        set({ user })
      },
    }),
    {
      name: 'auth-storage',
    }
  )
)
```

## 🔧 Testing the System

### Test Backend API
```powershell
# Test health endpoint
curl http://localhost:8000/api/

# Get API documentation
# Navigate to: http://localhost:8000/api/docs/
```

### Test AI Integration
1. Create a ticket via API or admin panel
2. Check logs for AI classification
3. Verify auto-response generation

## 📊 Database Indexes

For production, run these SQL commands on PostgreSQL:

```sql
-- Already included in Django migrations, but verify:
CREATE INDEX idx_ticket_status ON tickets(status);
CREATE INDEX idx_ticket_location ON tickets(location);
CREATE INDEX idx_ticket_assigned_agent ON tickets(assigned_agent_id);
CREATE INDEX idx_ticket_created_at ON tickets(created_at DESC);
CREATE INDEX idx_sla_breach ON tickets(sla_breach_time) WHERE status NOT IN ('RESOLVED', 'CLOSED');

-- Full-text search (if using PostgreSQL)
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_ticket_search ON tickets USING gin(to_tsvector('english', title || ' ' || description));
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Redis Connection Error
```
Error: Cannot connect to Redis
Solution: Make sure Redis is running
Windows: Start Redis service or run redis-server.exe
```

#### 2. PostgreSQL Connection Error
```
Error: Could not connect to PostgreSQL
Solution: 
1. Verify PostgreSQL is running
2. Check database credentials in .env
3. Ensure database exists
```

#### 3. Anthropic API Error
```
Error: Invalid API key
Solution: 
1. Get API key from https://console.anthropic.com/
2. Add to .env: ANTHROPIC_API_KEY=your-key-here
3. Restart Django server
```

#### 4. Celery Import Error
```
Error: Cannot import celery
Solution: Install with: pip install celery[redis]
```

#### 5. Frontend npm Install Errors
```
Error: Dependency conflicts
Solution: npm install --legacy-peer-deps
```

## 🚀 Production Deployment

### Backend Production Settings

1. Set `DEBUG=False` in .env
2. Generate strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Set up proper email backend (SMTP)
5. Use environment-specific settings
6. Set up HTTPS/SSL
7. Configure static files serving
8. Set up Gunicorn/Uvicorn
9. Configure Nginx as reverse proxy
10. Set up supervisor for Celery workers

### Frontend Production Build

```powershell
npm run build
# Serves from dist/ directory
```

## 📝 Next Steps

1. ✅ Backend structure created
2. ✅ Models and APIs defined
3. ✅ AI service integrated
4. ✅ Frontend structure created
5. ⏳ Complete frontend components
6. ⏳ Implement WebSocket consumers
7. ⏳ Add comprehensive tests
8. ⏳ Set up CI/CD pipeline
9. ⏳ Deploy to production

## 📚 API Documentation

Once backend is running, visit:
- Swagger UI: http://localhost:8000/api/docs/
- API Schema: http://localhost:8000/api/schema/

## 🔐 Default Test Users

After running migrations and creating superuser, you can create test users:

| Role | Username | Password | Location |
|------|----------|----------|----------|
| Admin | admin | (your superuser password) | CTP |
| Manager | manager_ctp | password123 | CTP |
| Agent | agent1 | password123 | CTP |
| User | user1 | password123 | CTP |

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review Django logs: `backend/logs/django.log`
3. Check Celery worker logs
4. Verify all services are running

## 🎉 Success Metrics to Track

- Auto-resolution rate > 30%
- Average response time < 5 minutes
- SLA compliance > 95%
- Agent productivity increase > 40%
- User satisfaction score > 4.5/5
