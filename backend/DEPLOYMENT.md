# Deployment Configuration Guide

## Overview

This application is configured to work seamlessly in both **local development** and **production** environments with different async modes and optional Redis message queues.

---

## Environment Configurations

### Local Development
- **Async Mode**: `eventlet` (default)
- **Message Queue**: None (not needed for single-process development)
- **Command**: `python run.py`

### Production (Railway)
- **Async Mode**: `gevent` (via environment variable)
- **Message Queue**: Redis (optional, for multi-worker deployments)
- **Command**: `gunicorn run:app --worker-class gevent -w 1`

---

## Environment Variables

### Required for Production

Add these to your Railway environment variables:

1. **SOCKETIO_ASYNC_MODE** (Required for Railway)
   ```
   SOCKETIO_ASYNC_MODE=gevent
   ```
   - This tells the app to use `gevent` which matches the gunicorn worker class

2. **REDIS_URL** (Optional - only if using multiple workers)
   ```
   REDIS_URL=redis://your-redis-host:6379
   ```
   - **When to use**: If you change `-w 1` to `-w 4` (multiple workers)
   - **Purpose**: Enables WebSocket message broadcasting across workers
   - **Current setup**: Not needed (only 1 worker)

### Other Required Variables (already in your .env)
- SECRET_KEY
- JWT_SECRET_KEY
- JWT_REFRESH_SECRET_KEY
- SENDGRID_API_KEY
- SENDER_EMAIL
- GOOGLE_CLIENT_ID
- GOOGLE_CLIENT_SECRET
- GEMINI_API_KEY

---

## What Happens During Deployment

### 1. Build Phase
```bash
pip install -r requirements.txt
```
- Installs both `eventlet` and `gevent` (both are needed)
- Installs all other dependencies

### 2. Start Phase
```bash
gunicorn run:app --bind 0.0.0.0:$PORT --worker-class gevent -w 1
```

**Breakdown**:
- `gunicorn run:app` - Runs the Flask app via Gunicorn
- `--worker-class gevent` - Uses gevent worker type
- `-w 1` - Spawns 1 worker process
- `--bind 0.0.0.0:$PORT` - Binds to Railway's port

### 3. Application Initialization

The app automatically detects the environment:

```python
# run.py line 27
ASYNC_MODE = os.getenv('SOCKETIO_ASYNC_MODE', 'eventlet')
```

**Local**: Uses `eventlet` (default)  
**Production**: Uses `gevent` (from env var)

```python
# run.py line 79-85
redis_url = os.getenv('REDIS_URL')
if redis_url:
    socketio.init_app(app, message_queue=redis_url)
else:
    socketio.init_app(app)
```

**Local**: No message queue  
**Production (1 worker)**: No message queue  
**Production (multiple workers)**: Redis message queue

---

## Scaling Scenarios

### Current Setup: 1 Worker (No Redis Needed)
```json
"startCommand": "gunicorn run:app --bind 0.0.0.0:$PORT --worker-class gevent -w 1"
```
✅ Works for most use cases  
✅ No Redis required  
✅ Simpler configuration  
⚠️ Limited to vertical scaling only

### Scaling to Multiple Workers (Redis Required)

**Step 1**: Add Redis to Railway
1. Go to your Railway project
2. Add a Redis service
3. Copy the Redis URL

**Step 2**: Update Environment Variables
```
REDIS_URL=redis://your-redis-url:6379
```

**Step 3**: Update railway.json
```json
"startCommand": "gunicorn run:app --bind 0.0.0.0:$PORT --worker-class gevent -w 4"
```

**Why Redis is needed**:
- Multiple workers run separate processes
- WebSocket connections are stateful per worker
- Redis broadcasts messages between workers
- Ensures all connected clients receive updates

---

## Troubleshooting

### Error: "Invalid async_mode specified"

**Cause**: Mismatch between code and deployment config

**Solution**: Ensure these match:
- `railway.json`: `--worker-class gevent`
- Environment: `SOCKETIO_ASYNC_MODE=gevent`
- `requirements.txt`: Has `gevent` installed

### Error: "Connection to Redis failed"

**Cause**: Redis URL is set but Redis isn't accessible

**Solutions**:
1. Check Redis service is running in Railway
2. Verify `REDIS_URL` environment variable is correct
3. For local dev: Remove `REDIS_URL` from `.env`

### WebSocket Disconnects Frequently

**Possible causes**:
- Railway's free tier timeout limits
- Network instability
- Need to adjust ping intervals

**Solution**: Already configured in code:
```python
ping_timeout=60
ping_interval=25
```

---

## Testing Locally

### Without Redis (Standard)
```bash
cd backend
source venv/bin/activate
python run.py
```

### With Redis (Optional)
```bash
# Terminal 1: Start Redis
docker run -p 6379:6379 redis

# Terminal 2: Start app with Redis
export REDIS_URL=redis://localhost:6379
python run.py
```

---

## Production Checklist

Before deploying, ensure:

- [ ] All environment variables are set in Railway
- [ ] `SOCKETIO_ASYNC_MODE=gevent` is set
- [ ] Database migrations are applied
- [ ] API keys are valid (Gemini, SendGrid, Google OAuth)
- [ ] CORS settings allow your frontend domain
- [ ] SSL/TLS is enabled for WebSocket security

---

## Performance Considerations

### Single Worker (Current)
- **Pros**: Simple, no Redis needed, easier debugging
- **Cons**: CPU-bound by single process
- **Best for**: Development, small user base (<100 concurrent)

### Multiple Workers + Redis
- **Pros**: Horizontal scaling, handles more concurrent users
- **Cons**: More complex, requires Redis, higher cost
- **Best for**: Production with many concurrent users (>100)

---

## Summary

The current configuration is **environment-aware** and **production-ready**:

✅ **Local Development**: Works with eventlet, no Redis  
✅ **Production**: Automatically uses gevent with gunicorn  
✅ **Scalable**: Can easily add Redis for multi-worker setup  
✅ **Railway**: Configured via `railway.json` and env vars  

No code changes needed when deploying! Just set the environment variables.

