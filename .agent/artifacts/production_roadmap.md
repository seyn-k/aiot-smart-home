# AIoT Smart Home - Production Roadmap

## Overview
Target: Production-ready by end of January 2025

---

## Phase 0: Dataset Integration ✅ COMPLETE

### 0.1 Dataset File
- **File:** `backend/assets/datasets/HomeC.csv`
- **Size:** ~125 MB
- **Rows:** 503,911 data points
- **Columns:** 32 total

### 0.2 Dataset Columns
| Category | Columns |
|----------|---------|
| **Time** | `time` (Unix timestamp) |
| **Total Energy** | `use [kW]`, `gen [kW]`, `House overall [kW]` |
| **Devices (14)** | Dishwasher, Furnace 1&2, Home office, Fridge, Wine cellar, Garage door, Kitchen 12/14/38, Barn, Well, Microwave, Living room |
| **Solar** | `Solar [kW]` |
| **Weather (12)** | temperature, humidity, visibility, pressure, windSpeed, cloudCover, windBearing, precipIntensity, dewPoint, precipProbability, apparentTemperature, summary, icon |

### 0.3 Import Steps
```bash
# 1. Run database migrations (creates home_readings table)
docker-compose exec backend alembic upgrade head

# 2. Import the dataset (may take 5-10 minutes)
docker-compose exec backend python -m app.scripts.import_dataset

# 3. Import with limit for testing
docker-compose exec backend python -m app.scripts.import_dataset --limit 10000

# 4. Check import stats
docker-compose exec backend python -m app.scripts.import_dataset --stats-only
```

### 0.4 New API Endpoints
- `GET /api/v1/readings/stats` - Overall statistics
- `GET /api/v1/readings/hourly-pattern` - Usage by hour of day
- `GET /api/v1/readings/daily-usage` - Daily totals
- `GET /api/v1/readings/device-breakdown` - Power by device
- `GET /api/v1/readings/weather-correlation` - Weather vs usage
- `GET /api/v1/readings/solar-performance` - Solar panel analytics

---

## Phase 1: Fix Authentication (Week 1) ✅ PRIORITY

### 1.1 Firebase Service Account Setup
**Why:** The backend needs a service account to properly verify Firebase tokens.

**Steps:**
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project: `aiot-smarthome`
3. Go to Project Settings → Service Accounts
4. Click "Generate new private key"
5. Save the JSON file as `firebase-service-account.json`
6. Place it in `backend/` folder (add to .gitignore!)
7. Update `docker-compose.yml` to mount the file

**Code Change Required:**
```python
# backend/app/core/firebase.py
cred = credentials.Certificate("/app/firebase-service-account.json")
firebase_admin.initialize_app(cred)
```

### 1.2 Environment Variables
Create proper `.env` files for both frontend and backend:

**Backend `.env`:**
```env
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/smarthome
REDIS_URL=redis://redis:6379
SECRET_KEY=<generate-secure-key>
GOOGLE_APPLICATION_CREDENTIALS=/app/firebase-service-account.json
```

**Frontend `.env.local`:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_FIREBASE_API_KEY=AIzaSyA1cxbVCzhwafERQhJc4CbYFZ2-Ad-lqJs
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=aiot-smarthome.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=aiot-smarthome
```

---

## Phase 2: Real Device Integration (Week 2-3)

### 2.1 IoT Device Protocol
Your backend already supports MQTT. Devices will send data like:

**Topic:** `home/{home_id}/device/{device_id}/telemetry`
**Payload:**
```json
{
  "power_watts": 150.5,
  "voltage": 220.0,
  "current_amps": 0.68,
  "is_on": true,
  "timestamp": "2025-01-15T10:30:00Z"
}
```

### 2.2 Supported Device Types
- Smart Plugs (with energy monitoring)
- Smart Switches
- Smart Thermostats
- Smart Lights
- Energy Meters (whole-house monitoring)

### 2.3 Device Registration API
Devices are registered via:
```
POST /api/v1/devices
{
  "name": "Living Room AC",
  "device_type": "smart_plug",
  "room_id": "uuid",
  "mqtt_topic": "home/xxx/device/yyy/telemetry"
}
```

---

## Phase 3: Real-Time Data Pipeline (Week 2-3)

### 3.1 Current Architecture
```
IoT Devices → MQTT Broker → Backend Consumer → PostgreSQL/TimescaleDB
                                    ↓
                              WebSocket → Frontend (Real-time updates)
```

### 3.2 Implementation Tasks
1. **MQTT Consumer Service** - Already in `backend/app/services/mqtt_service.py`
2. **Energy Log Storage** - Store readings in `energy_logs` table
3. **WebSocket Endpoint** - Push real-time updates to frontend
4. **Frontend WebSocket Hook** - Listen for live updates

### 3.3 WebSocket Integration
```typescript
// Frontend: useRealtimeEnergy hook
const socket = new WebSocket('ws://localhost:8000/ws/energy');
socket.onmessage = (event) => {
  const data = JSON.parse(event.data);
  updateEnergyDisplay(data);
};
```

---

## Phase 4: Database & Data (Week 1-2)

### 4.1 Seed Initial Data
```bash
# Run database migrations
docker-compose exec backend alembic upgrade head

# Seed demo devices (create a seed script)
docker-compose exec backend python -m app.scripts.seed_data
```

### 4.2 Create Seed Script
```python
# backend/app/scripts/seed_data.py
- Create sample home
- Create rooms (Living Room, Kitchen, Bedroom, etc.)
- Create sample devices
- Generate historical energy data
```

---

## Phase 5: Production Deployment (Week 4)

### 5.1 Deployment Options
| Option | Cost | Complexity | Recommended For |
|--------|------|------------|-----------------|
| Railway | $5-20/mo | Low | MVP/Demo |
| AWS ECS | $20-50/mo | Medium | Production |
| DigitalOcean | $15-40/mo | Low | Small Production |
| Self-hosted | Varies | High | Full Control |

### 5.2 Deployment Checklist
- [ ] Set up domain name
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up production database (RDS/managed PostgreSQL)
- [ ] Set up production Redis (ElastiCache)
- [ ] Configure CORS for production domain
- [ ] Set up monitoring (Sentry, DataDog, etc.)
- [ ] Configure logging aggregation
- [ ] Set up CI/CD pipeline
- [ ] Load testing

### 5.3 Docker Production Build
```dockerfile
# Use production settings
ENV NODE_ENV=production
ENV NEXT_PUBLIC_API_URL=https://api.yoursmarthome.com
```

---

## Phase 6: Additional Features (Ongoing)

### 6.1 AI Insights Engine
- Analyze energy patterns
- Predict usage
- Detect anomalies
- Suggest optimizations

### 6.2 Automation Rules
- Time-based schedules
- Trigger-based actions
- Scene management

### 6.3 Mobile App (Optional)
- React Native version
- Push notifications
- Home/Away detection

---

## Immediate Next Steps

1. **Today:** Download Firebase service account key
2. **This Week:** Set up proper authentication
3. **Next Week:** Create device seed script & test with sample data
4. **Week 3:** Implement WebSocket for real-time updates
5. **Week 4:** Deploy to staging environment

---

## Commands Reference

```bash
# Start all services
docker-compose up -d

# View backend logs
docker-compose logs -f backend

# Run database migrations
docker-compose exec backend alembic upgrade head

# Restart backend after code changes
docker-compose restart backend

# Rebuild backend (after requirements.txt changes)
docker-compose up -d --build backend
```
