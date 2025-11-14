# AI-Powered IT Support System

Enterprise-grade IT helpdesk system with intelligent ticket management, automated responses using Claude Sonnet 4.5, multi-location support, and comprehensive agent management.

## 🚀 Quick Start (Docker - Recommended)

**Prerequisites:** Docker Desktop installed

```powershell
# 1. Setup and start all services (one command!)
.\docker-setup.ps1

# 2. Access the application
Frontend:    http://localhost:3000
Backend API: http://localhost:8000/api/docs/
Admin Panel: http://localhost:8000/admin

# Default credentials: admin / admin123
```

**That's it!** Docker will:
- ✅ Set up PostgreSQL, Redis, Django, Celery, and React
- ✅ Run migrations and create database
- ✅ Initialize sample data (users, SLA policies, KB articles)
- ✅ Start all services in containers

See [DOCKER.md](DOCKER.md) for detailed Docker documentation.

## 📦 Manual Setup (Alternative)

If you prefer manual setup without Docker, see [SETUP.md](SETUP.md).

## Tech Stack

### Backend
- Django 5.x
- Django REST Framework
- PostgreSQL 16+
- Redis (Cache & Celery Broker)
- Celery (Background Tasks)
- Django Channels (WebSockets)
- JWT Authentication

### Frontend
- React 18+ with TypeScript
- TailwindCSS
- Shadcn/ui
- WebSocket Client

### AI
- Google Gemini 1.5 Pro API

## Project Structure

```
ITSS/
├── backend/              # Django backend
│   ├── config/          # Project settings
│   ├── apps/            # Django apps
│   │   ├── users/       # User management
│   │   ├── tickets/     # Ticket system
│   │   ├── sla/         # SLA policies
│   │   ├── shifts/      # Shift management
│   │   ├── knowledge/   # Knowledge base
│   │   └── ai/          # AI integration
│   ├── requirements.txt
│   └── manage.py
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── types/
│   ├── package.json
│   └── tsconfig.json
└── README.md
```

## 🐳 Docker Commands

```powershell
# Start all services
docker-compose --env-file .env.docker up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart backend

# Execute Django commands
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py shell

# Database backup
docker-compose exec db pg_dump -U postgres itss_db > backup.sql
```

## 🛠️ Development Workflow

### With Docker (Recommended)
1. Make code changes in `backend/` or `frontend/`
2. Changes are automatically synced to containers
3. Backend: Auto-reloads on file changes
4. Frontend: Rebuild with `docker-compose up --build frontend`

### Without Docker
See [SETUP.md](SETUP.md) for manual setup instructions

## Features

- ✅ Intelligent ticket classification using AI
- ✅ Automated responses with 85%+ confidence
- ✅ Multi-location support (CTP, MOHALI)
- ✅ Role-based access control (Admin, Manager, Agent, End User)
- ✅ SLA management and breach alerts
- ✅ Shift roster management
- ✅ Real-time notifications via WebSocket
- ✅ Knowledge base with semantic search
- ✅ Agent performance analytics
- ✅ Auto-assignment based on workload

## Success Metrics

- Auto-resolution rate > 30%
- Average response time < 5 minutes
- SLA compliance > 95%
- Agent productivity increase > 40%
- User satisfaction score > 4.5/5

## Development Phases

1. **Phase 1**: Foundation (Authentication, Core Models, Basic CRUD)
2. **Phase 2**: Core Features (Ticket Workflow, Comments, SLA)
3. **Phase 3**: AI Integration (Auto-categorization, Auto-response)
4. **Phase 4**: Advanced Features (Shifts, Analytics, Real-time)
5. **Phase 5**: Polish & Deploy (Testing, Optimization, Docs)

## License

Proprietary - Internal Use Only
