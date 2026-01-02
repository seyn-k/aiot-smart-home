# AIoT Smart Home Backend

A production-ready backend for an AI-powered IoT Smart Home system that manages home devices, monitors energy usage, and provides AI-driven automation and insights.

## 🌟 Features

- 🔐 **Authentication**: JWT-based auth with access/refresh tokens, RBAC
- 🏠 **Home Management**: Multi-home support with member invitations
- 🚪 **Room Management**: Organize devices by rooms
- 📱 **Device Management**: Register, control, and monitor IoT devices
- 🎬 **Scenes**: Create and activate device scenes (Morning, Night, Away)
- ⚙️ **Automations**: Time-based and sensor-triggered automations
- ⚡ **Energy Monitoring**: Real-time and historical energy data
- 🤖 **AI Insights**: Anomaly detection and smart recommendations
- 📋 **Activity Logs**: Track all system events
- 🌤️ **Weather Integration**: OpenWeatherMap API integration
- 🔌 **Real-time**: WebSocket for frontend, MQTT for IoT devices
- 📊 **Dashboard API**: Comprehensive dashboard data matching frontend

## 🛠️ Tech Stack

- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15 + TimescaleDB
- **Cache**: Redis
- **Message Broker**: MQTT (Mosquitto) + Kafka (Redpanda)
- **AI/ML**: TensorFlow / scikit-learn
- **WebSocket**: Real-time frontend updates
- **Authentication**: JWT with bcrypt password hashing

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- (Optional) PostgreSQL, Redis if running locally

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### Local Development

```bash
# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: .\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Seed the database with demo data
python -m app.scripts.seed_data

# Start development server
uvicorn app.main:app --reload --port 8000
```

### Run IoT Device Simulator

```bash
# Start the device simulator (requires MQTT broker running)
python -m app.scripts.device_simulator
```

## 📖 API Documentation

Once running, access the API documentation at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── app/
│   ├── api/v1/endpoints/       # API route handlers
│   │   ├── auth.py             # Authentication
│   │   ├── users.py            # User management
│   │   ├── homes.py            # Home management
│   │   ├── rooms.py            # Room management
│   │   ├── devices.py          # Device management
│   │   ├── scenes.py           # Scene management
│   │   ├── automation.py       # Automation rules
│   │   ├── energy.py           # Energy monitoring
│   │   ├── ai.py               # AI/ML endpoints
│   │   ├── logs.py             # Activity logs
│   │   ├── dashboard.py        # Dashboard summary
│   │   └── websocket.py        # WebSocket handlers
│   ├── core/                   # Core utilities
│   │   ├── database.py         # Database connection
│   │   ├── redis.py            # Redis cache
│   │   ├── security.py         # Auth utilities
│   │   └── dependencies.py     # FastAPI dependencies
│   ├── models/                 # SQLAlchemy ORM models
│   ├── repositories/           # Data access layer
│   ├── schemas/                # Pydantic schemas
│   ├── services/               # Business logic services
│   ├── scripts/                # Utility scripts
│   │   ├── seed_data.py        # Database seeding
│   │   └── device_simulator.py # IoT device simulator
│   ├── config.py               # Configuration management
│   └── main.py                 # Application entry point
├── alembic/                    # Database migrations
├── tests/                      # Test files
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker configuration
└── .env.example                # Environment variables template
```

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get tokens |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/logout` | Logout |
| GET | `/api/v1/auth/me` | Get current user |
| POST | `/api/v1/auth/change-password` | Change password |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/dashboard/summary` | Dashboard summary |
| GET | `/api/v1/dashboard/weather` | Weather data |
| GET | `/api/v1/dashboard/quick-stats` | Quick statistics |
| PUT | `/api/v1/dashboard/settings` | Update home settings |
| POST | `/api/v1/dashboard/arm-security` | Toggle security |

### Rooms
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/rooms?home_id=` | List rooms |
| POST | `/api/v1/rooms` | Create room |
| GET | `/api/v1/rooms/{id}` | Get room with devices |
| PATCH | `/api/v1/rooms/{id}` | Update room |
| DELETE | `/api/v1/rooms/{id}` | Delete room |

### Devices
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/devices` | List all devices |
| POST | `/api/v1/devices` | Register device |
| GET | `/api/v1/devices/{id}` | Get device details |
| PATCH | `/api/v1/devices/{id}` | Update device |
| DELETE | `/api/v1/devices/{id}` | Delete device |
| POST | `/api/v1/devices/{id}/control` | Control device |
| GET | `/api/v1/devices/{id}/status` | Real-time status |

### Scenes
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/scenes?home_id=` | List scenes |
| POST | `/api/v1/scenes` | Create scene |
| GET | `/api/v1/scenes/{id}` | Get scene |
| PATCH | `/api/v1/scenes/{id}` | Update scene |
| DELETE | `/api/v1/scenes/{id}` | Delete scene |
| POST | `/api/v1/scenes/{id}/activate` | Activate scene |

### Automations
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/automations/rules` | List rules |
| POST | `/api/v1/automations/rules` | Create rule |
| PATCH | `/api/v1/automations/rules/{id}` | Update rule |
| DELETE | `/api/v1/automations/rules/{id}` | Delete rule |
| GET | `/api/v1/automations/logs` | Execution logs |

### Energy
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/energy/realtime` | Real-time usage |
| GET | `/api/v1/energy/history` | Historical data |
| GET | `/api/v1/energy/summary` | Usage summary |
| GET | `/api/v1/energy/device/{id}` | Device energy logs |

### Activity Logs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/logs?home_id=` | List logs |
| GET | `/api/v1/logs/unread` | Unread count |
| PUT | `/api/v1/logs/{id}/read` | Mark as read |
| PUT | `/api/v1/logs/read-all` | Mark all read |
| DELETE | `/api/v1/logs/{id}` | Delete log |

### AI/ML
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/ai/insights` | AI insights |
| GET | `/api/v1/ai/predictions` | Predictions |
| GET | `/api/v1/ai/patterns` | Usage patterns |
| POST | `/api/v1/ai/predictions/{id}/feedback` | Submit feedback |

## 📡 WebSocket Events

Connect to `/api/v1/ws` with a valid JWT token.

### Client → Server
```javascript
socket.emit('device:control', { deviceId, action: 'toggle' });
socket.emit('subscribe:device', { deviceId });
socket.emit('scene:activate', { sceneId });
```

### Server → Client
```javascript
socket.on('device:state-changed', { deviceId, state });
socket.on('log:new', { log });
socket.on('ai:insight', { insight });
socket.on('automation:triggered', { automationId, name });
```

## 📡 MQTT Topics

```
smarthome/{homeId}/devices/{deviceId}/
├── telemetry   # Device publishes readings
├── state       # Device state updates
├── command     # Backend sends commands
└── response    # Device acknowledgements

smarthome/{homeId}/alerts     # Security/system alerts
smarthome/{homeId}/sensors/{sensorId}/data  # Sensor readings
```

## 🔧 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | Required |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `MQTT_BROKER_HOST` | MQTT broker hostname | `localhost` |
| `MQTT_BROKER_PORT` | MQTT broker port | `1883` |
| `SECRET_KEY` | Application secret (32+ chars) | Required |
| `JWT_SECRET_KEY` | JWT signing key (32+ chars) | Required |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | Optional |
| `DEBUG` | Enable debug mode | `false` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |

## 📊 Demo Credentials

After running `seed_data.py`:

```
Email: john@smarthome.demo
Password: demo123456
```

This creates:
- 1 User (John Doe)
- 1 Home (My Smart Home)
- 4 Rooms (Living Room, Kitchen, Bedroom, Garage)
- 13 Devices (lights, AC, TV, etc.)
- 3 Scenes (Morning, Night, Away)
- 4 Automations (Energy Saver, Security Watch, etc.)
- Sample activity logs and energy data

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

## 🐳 Docker Services

The `docker-compose.yml` includes:

- **backend**: FastAPI application on port 8000
- **postgres**: TimescaleDB on port 5432
- **redis**: Redis on port 6379
- **mqtt**: Mosquitto on ports 1883, 9001
- **kafka**: Redpanda on port 9092

## 📈 AI/ML Features

1. **Energy Anomaly Detection**: Monitors usage patterns and alerts on unusual spikes
2. **Predictive Maintenance**: Tracks device health and predicts failures
3. **Smart Recommendations**: Suggests automations based on behavior
4. **Occupancy Prediction**: Learns when users are home
5. **Security Intelligence**: Detects unusual activity patterns

## 🔐 Security

- JWT-based authentication with refresh tokens
- Role-based access control (Owner, Admin, Member, Guest)
- Password hashing with bcrypt (12 rounds)
- Rate limiting (100 req/min per user)
- Device-level permissions
- HTTPS/TLS support

## 📝 License

MIT License

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request
