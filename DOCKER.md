# 🐳 Docker Setup Guide - IT Support System

## 📦 What's Included

This Docker setup provides a complete containerized environment with:
- **PostgreSQL 16** - Database
- **Redis 7** - Cache & Celery broker
- **Django Backend** - API server with Daphne (ASGI)
- **Celery Worker** - Background task processor
- **Celery Beat** - Task scheduler
- **React Frontend** - Nginx-served production build

## 🚀 Quick Start (3 Steps)

### Step 1: Set Up Environment Variables

```powershell
# Copy the example file
Copy-Item .env.docker.example .env.docker

# Edit .env.docker and add your Anthropic API key
notepad .env.docker
```

**Required:** Add your Anthropic API key:
```env
ANTHROPIC_API_KEY=your-actual-api-key-here
```

### Step 2: Build and Start All Services

```powershell
# Build and start everything
docker-compose --env-file .env.docker up --build
```

Or run in detached mode (background):
```powershell
docker-compose --env-file .env.docker up --build -d
```

### Step 3: Access the Application

Wait 30-60 seconds for all services to initialize, then access:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
- **API Docs**: http://localhost:8000/api/docs/

**Default Credentials:**
- Admin: `admin` / `admin123`
- Manager (CTP): `manager_ctp` / `manager123`
- Agent (CTP): `agent_ctp_1` / `agent123`
- User (CTP): `user_ctp` / `user123`

## 🛠️ Common Commands

### Start Services
```powershell
# Start all services
docker-compose --env-file .env.docker up

# Start in background
docker-compose --env-file .env.docker up -d

# Rebuild and start
docker-compose --env-file .env.docker up --build
```

### Stop Services
```powershell
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes data)
docker-compose down -v
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f celery_worker
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Service Management
```powershell
# Restart a specific service
docker-compose restart backend

# Stop a specific service
docker-compose stop backend

# Start a specific service
docker-compose start backend

# Rebuild a specific service
docker-compose up --build backend
```

### Execute Commands in Containers
```powershell
# Django management commands
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py shell

# Database access
docker-compose exec db psql -U postgres -d itss_db

# Redis CLI
docker-compose exec redis redis-cli

# Frontend shell
docker-compose exec frontend sh
```

## 🔍 Container Status

```powershell
# View running containers
docker-compose ps

# View container stats (CPU, memory)
docker stats

# Inspect a specific container
docker inspect itss_backend
```

## 🗄️ Database Management

### Backup Database
```powershell
# Create backup
docker-compose exec db pg_dump -U postgres itss_db > backup_$(Get-Date -Format "yyyy-MM-dd").sql

# Or with docker directly
docker exec itss_postgres pg_dump -U postgres itss_db > backup.sql
```

### Restore Database
```powershell
# Restore from backup
Get-Content backup.sql | docker-compose exec -T db psql -U postgres itss_db
```

### Reset Database
```powershell
# Stop services
docker-compose down

# Remove database volume
docker volume rm itss_postgres_data

# Start fresh
docker-compose --env-file .env.docker up --build
```

## 🐛 Troubleshooting

### Issue: Services won't start
```powershell
# Check what's running on required ports
netstat -ano | findstr "8000 3000 5432 6379"

# Stop conflicting services or change ports in docker-compose.yml
```

### Issue: Database connection errors
```powershell
# Check if PostgreSQL is healthy
docker-compose exec db pg_isready -U postgres

# View database logs
docker-compose logs db
```

### Issue: Celery tasks not running
```powershell
# Check Celery worker status
docker-compose logs celery_worker

# Restart Celery
docker-compose restart celery_worker celery_beat
```

### Issue: Frontend can't connect to backend
```powershell
# Check backend is running
docker-compose logs backend

# Check nginx configuration
docker-compose exec frontend cat /etc/nginx/conf.d/default.conf
```

### Issue: Build fails
```powershell
# Clean everything and rebuild
docker-compose down -v
docker system prune -a
docker-compose --env-file .env.docker up --build
```

## 📊 Service Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     User Browser                         │
│                   (localhost:3000)                       │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────┐
│              Frontend (Nginx + React)                   │
│                    Port: 3000                           │
│  - Serves built React app                              │
│  - Proxies /api/ to backend                            │
│  - Proxies /ws/ for WebSockets                         │
└────────────┬──────────────────────┬────────────────────┘
             │                      │
             ▼                      ▼
┌────────────────────┐    ┌────────────────────┐
│   Backend (Django) │    │   WebSocket (WS)   │
│   Port: 8000       │    │   Port: 8000       │
│  - REST API        │    │  - Real-time       │
│  - Admin panel     │    │    notifications   │
└─────┬──────────────┘    └────────────────────┘
      │
      ├─────────────┬─────────────┬─────────────┐
      ▼             ▼             ▼             ▼
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│PostgreSQL│  │  Redis   │  │  Celery  │  │  Celery  │
│   DB     │  │  Cache   │  │  Worker  │  │   Beat   │
│Port: 5432│  │Port: 6379│  │Background│  │Scheduler │
└──────────┘  └──────────┘  └──────────┘  └──────────┘
```

## 🔒 Security Notes

### Development Mode
- Current setup uses development settings
- Debug mode is ON
- Default credentials provided
- Database passwords are simple

### Production Mode
To prepare for production:

1. **Set DEBUG=False** in docker-compose.yml
2. **Generate strong SECRET_KEY**
3. **Change all default passwords**
4. **Set proper ALLOWED_HOSTS**
5. **Use environment secrets** (not in compose file)
6. **Enable HTTPS/SSL**
7. **Set up proper logging**
8. **Configure backup strategy**
9. **Use docker secrets** for sensitive data
10. **Implement rate limiting**

## 📈 Performance Tuning

### For Production
```yaml
# Add to docker-compose.yml services:
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
    restart: always
```

### Scaling Workers
```powershell
# Scale Celery workers
docker-compose up --scale celery_worker=3
```

## 🧹 Cleanup

### Remove Everything
```powershell
# Stop and remove containers, networks, volumes
docker-compose down -v

# Remove all unused Docker resources
docker system prune -a --volumes

# Remove specific images
docker rmi itss_backend itss_frontend
```

## 📝 Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| ANTHROPIC_API_KEY | (required) | Claude AI API key |
| DEBUG | True | Django debug mode |
| SECRET_KEY | (generated) | Django secret key |
| DB_NAME | itss_db | PostgreSQL database name |
| DB_USER | postgres | PostgreSQL username |
| DB_PASSWORD | postgres123 | PostgreSQL password |
| REDIS_URL | redis://redis:6379/0 | Redis connection URL |
| INIT_SAMPLE_DATA | true | Initialize sample data on startup |

## 🎯 Next Steps After Setup

1. ✅ **Test the system**: Create tickets, test AI features
2. ✅ **Customize data**: Add your users, departments, locations
3. ✅ **Configure SLA**: Set up your SLA policies
4. ✅ **Test integrations**: Verify AI responses, notifications
5. ✅ **Monitor logs**: Watch for any errors or issues
6. ✅ **Backup database**: Set up regular backup schedule
7. ✅ **Security audit**: Review security settings for production

## 🆘 Getting Help

If you encounter issues:
1. Check logs: `docker-compose logs -f`
2. Verify all containers are running: `docker-compose ps`
3. Check environment variables: `.env.docker`
4. Review this guide's troubleshooting section
5. Restart services: `docker-compose restart`

## 🎉 Success!

Your IT Support System is now running in Docker! All services are containerized and orchestrated with docker-compose.

**One command to rule them all:**
```powershell
docker-compose --env-file .env.docker up --build
```

Happy coding! 🚀
