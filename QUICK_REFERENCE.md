# IT Support System - Quick Reference Guide

## 🚀 Quick Start

### Start the Application
```powershell
# From project root (d:\ITSS)
docker compose --env-file .env.docker up -d
```

### Stop the Application
```powershell
docker compose down
```

### View Logs
```powershell
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
```

## 📍 Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | React application |
| Backend API | http://localhost:8000 | Django REST API |
| API Documentation | http://localhost:8000/api/docs/ | Swagger/ReDoc |
| Admin Panel | http://localhost:8000/admin/ | Django Admin |
| WebSocket | ws://localhost:8000/ws/tickets/ | Real-time updates |

## 👥 Test Accounts

| Role | Username | Password | Location | Description |
|------|----------|----------|----------|-------------|
| Admin | admin | admin123 | HQ | Full system access |
| Manager | manager_ctp | manager123 | CTP | Team management |
| Agent | agent_ctp_1 | agent123 | CTP | Ticket handling |
| User | user_ctp | user123 | CTP | Create tickets |

**Additional Test Users**: agent_cth_1, user_cth (same password pattern)

## 🎯 Key Features by Role

### 👤 User (End User)
- **Dashboard**: View my tickets, stats, quick actions
- **Create Ticket**: AI-powered classification
- **Track Tickets**: Real-time status updates
- **View KB**: Search knowledge base

### 🛠️ Agent
- **Dashboard**: My queue, unassigned queue, SLA warnings
- **Manage Tickets**: Assign, update status, resolve
- **AI Assistance**: Get resolution suggestions
- **Comments**: Internal and public communication

### 👔 Manager
- **Dashboard**: Team stats, agent workload, SLA breaches
- **Team Management**: Monitor performance, reassign tickets
- **Analytics**: Resolution times, ticket trends
- **SLA Monitoring**: Real-time breach warnings

### 🔧 Admin
- **Dashboard**: System-wide analytics
- **User Management**: Create/edit users, roles, locations
- **SLA Configuration**: Define policies
- **System Settings**: Shifts, categories, priorities

## 📊 Main Pages

### Dashboards
- `/dashboard` - Role-based dashboard (auto-redirects)
- `/dashboard/user` - User dashboard
- `/dashboard/agent` - Agent dashboard
- `/dashboard/manager` - Manager dashboard
- `/dashboard/admin` - Admin dashboard

### Tickets
- `/tickets` - All tickets list (with filters)
- `/tickets/create` - Create new ticket
- `/tickets/:id` - Ticket detail page

### Other
- `/knowledge-base` - Knowledge base articles
- `/login` - Login page

## 🔌 API Endpoints

### Authentication
```http
POST /api/token/              # Login (get access token)
POST /api/token/refresh/      # Refresh access token
POST /api/users/              # Register new user
GET  /api/users/me/           # Get current user profile
```

### Tickets
```http
GET    /api/tickets/                    # List tickets (with filters)
POST   /api/tickets/                    # Create ticket
GET    /api/tickets/{id}/               # Get ticket details
PUT    /api/tickets/{id}/               # Update ticket
DELETE /api/tickets/{id}/               # Delete ticket

# Special Actions
POST   /api/tickets/{id}/assign/        # Assign ticket
POST   /api/tickets/{id}/resolve/       # Resolve ticket
POST   /api/tickets/{id}/close/         # Close ticket
POST   /api/tickets/{id}/reopen/        # Reopen ticket

# AI Features
POST   /api/tickets/classify/           # AI classify ticket
POST   /api/tickets/{id}/ai-suggest/    # Get AI resolution suggestion

# Related Data
GET    /api/tickets/{id}/comments/      # Get comments
POST   /api/tickets/{id}/comments/      # Add comment
GET    /api/tickets/{id}/history/       # Get ticket history
```

### Knowledge Base
```http
GET    /api/knowledge/                  # List articles
GET    /api/knowledge/{id}/             # Get article
POST   /api/knowledge/                  # Create article (staff only)
POST   /api/knowledge/search/           # Search articles
```

### SLA
```http
GET    /api/sla/                        # List SLA policies
GET    /api/sla/{id}/                   # Get SLA policy
POST   /api/sla/                        # Create SLA policy (admin only)
```

### Users
```http
GET    /api/users/                      # List users (staff only)
GET    /api/users/{id}/                 # Get user details
PUT    /api/users/{id}/                 # Update user
```

## 🌐 WebSocket Events

### Client → Server
```javascript
// Ping/Pong for connection health
{ type: 'ping' }
```

### Server → Client
```javascript
// Ticket Created
{
  type: 'TICKET_CREATED',
  data: {
    ticket_id: 123,
    ticket_number: 'TKT-2024-01-00001',
    action: 'created',
    user: { id: 1, full_name: 'John Doe' }
  },
  timestamp: '2024-01-15T10:30:00Z'
}

// Ticket Updated
{
  type: 'TICKET_UPDATED',
  data: {
    ticket_id: 123,
    ticket_number: 'TKT-2024-01-00001',
    action: 'status_changed',
    user: { id: 2, full_name: 'Jane Smith' }
  },
  timestamp: '2024-01-15T10:31:00Z'
}

// Ticket Assigned
{
  type: 'TICKET_ASSIGNED',
  data: {
    ticket_id: 123,
    ticket_number: 'TKT-2024-01-00001',
    action: 'assigned',
    user: { id: 2, full_name: 'Jane Smith' }
  },
  timestamp: '2024-01-15T10:32:00Z'
}

// Comment Added
{
  type: 'TICKET_COMMENTED',
  data: {
    ticket_id: 123,
    ticket_number: 'TKT-2024-01-00001',
    action: 'commented',
    user: { id: 2, full_name: 'Jane Smith' }
  },
  timestamp: '2024-01-15T10:33:00Z'
}

// SLA Warning
{
  type: 'SLA_WARNING',
  data: {
    ticket_id: 123,
    ticket_number: 'TKT-2024-01-00001',
    breach_type: 'RESOLUTION',
    time_remaining: 3600
  },
  timestamp: '2024-01-15T10:34:00Z'
}
```

## 🎨 Ticket Properties

### Status
- `NEW` - Just created
- `OPEN` - Acknowledged by agent
- `IN_PROGRESS` - Being worked on
- `WAITING_CUSTOMER` - Waiting for user response
- `WAITING_AGENT` - Waiting for agent action
- `RESOLVED` - Solution provided
- `CLOSED` - Ticket closed

### Priority
- `LOW` - Can wait
- `MEDIUM` - Normal priority
- `HIGH` - Needs attention
- `CRITICAL` - Urgent

### Category
- `HARDWARE` - Hardware issues
- `SOFTWARE` - Software problems
- `NETWORK` - Network/connectivity
- `ACCOUNT` - Access/permissions
- `OTHER` - Miscellaneous

### Location
- `HQ` - Headquarters
- `CTP` - Cyber Towers Pune
- `CTH` - Cyber Towers Hyderabad
- `REMOTE` - Remote workers

## 🤖 AI Features

### Auto-Classification
```http
POST /api/tickets/classify/
Content-Type: application/json

{
  "title": "Cannot connect to VPN",
  "description": "Getting timeout error when connecting to corporate VPN"
}

# Response
{
  "category": "NETWORK",
  "priority": "HIGH",
  "confidence": 0.92
}
```

### Resolution Suggestion
```http
POST /api/tickets/{id}/ai-suggest/

# Response
{
  "resolution_steps": [
    {"step": 1, "action": "Verify VPN client version"},
    {"step": 2, "action": "Check firewall settings"},
    {"step": 3, "action": "Test with different network"}
  ],
  "confidence": 0.88,
  "estimated_time_minutes": 30
}
```

## 🔍 Search & Filters

### Ticket List Filters
```http
GET /api/tickets/?status=OPEN&priority=HIGH&category=NETWORK
GET /api/tickets/?search=VPN&ordering=-created_at
GET /api/tickets/?assigned_agent=2&location=CTP
GET /api/tickets/?requester=5
```

### Knowledge Base Search
```http
POST /api/knowledge/search/
Content-Type: application/json

{
  "query": "VPN connection"
}
```

## 🛠️ Development Commands

### Database
```powershell
# Access Django shell
docker compose exec backend python manage.py shell

# Create migrations
docker compose exec backend python manage.py makemigrations

# Apply migrations
docker compose exec backend python manage.py migrate

# Create superuser
docker compose exec backend python manage.py createsuperuser
```

### Rebuild Containers
```powershell
# Rebuild all
docker compose --env-file .env.docker up -d --build

# Rebuild specific service
docker compose --env-file .env.docker up -d --build frontend
```

## 📦 Project Structure

```
ITSS/
├── backend/                 # Django backend
│   ├── apps/
│   │   ├── ai_service/     # Gemini AI integration
│   │   ├── tickets/        # Ticket management
│   │   ├── users/          # User management
│   │   ├── knowledge/      # Knowledge base
│   │   ├── sla/            # SLA policies
│   │   ├── shifts/         # Work shifts
│   │   └── analytics/      # Analytics
│   └── config/             # Django settings
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API & WebSocket
│   │   ├── store/         # State management
│   │   └── types/         # TypeScript types
│   └── public/
├── docker-compose.yml      # Docker orchestration
└── .env.docker            # Environment variables
```

## 🚨 Troubleshooting

### Container Won't Start
```powershell
# Check logs
docker compose logs backend

# Restart service
docker compose restart backend

# Full restart
docker compose down
docker compose --env-file .env.docker up -d
```

### Database Issues
```powershell
# Reset database (WARNING: Deletes all data)
docker compose down -v
docker compose --env-file .env.docker up -d
```

### Frontend Build Errors
```powershell
# Clear npm cache and rebuild
docker compose down
docker volume rm itss_node_modules
docker compose --env-file .env.docker up -d --build frontend
```

### WebSocket Not Connecting
1. Check backend logs: `docker compose logs backend`
2. Verify token in browser DevTools → Network → WS
3. Check Redis is running: `docker compose ps redis`

## 📚 Additional Resources

- **Django REST Framework**: https://www.django-rest-framework.org/
- **React Query**: https://tanstack.com/query/latest
- **Django Channels**: https://channels.readthedocs.io/
- **Gemini API**: https://ai.google.dev/gemini-api/docs
- **TailwindCSS**: https://tailwindcss.com/docs

---

**Last Updated**: Phase 3 - WebSocket Integration Complete
**System Version**: v1.0.0
**Tech Stack**: Django 5 + React 18 + PostgreSQL 16 + Redis 7 + Gemini 1.5 Pro
