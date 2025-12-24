# AIoT Smart Home Backend

A production-ready backend for an AI-powered IoT Smart Home system that manages home electricity usage through continuous learning of user patterns and automatic appliance control.

## Features

- 🔐 **Authentication**: JWT-based authentication with refresh tokens
- 📱 **Device Management**: Register, control, and monitor IoT devices
- ⚡ **Energy Monitoring**: Real-time and historical energy usage data
- 🤖 **AI Automation**: Pattern learning and predictive device control
- 🔌 **Real-time**: WebSocket for frontend, MQTT for IoT devices
- 📊 **Time-series**: Optimized for high-volume IoT data with TimescaleDB

## Tech Stack

- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15 + TimescaleDB
- **Cache**: Redis
- **Message Broker**: MQTT (Mosquitto) + Kafka (Redpanda)
- **AI/ML**: TensorFlow / scikit-learn

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- (Optional) PostgreSQL, Redis if running locally

### Using Docker Compose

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

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000
```

## API Documentation

Once running, access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/v1/endpoints/    # API route handlers
│   ├── core/                # Core utilities (db, security, deps)
│   ├── models/              # SQLAlchemy ORM models
│   ├── repositories/        # Data access layer
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic services
│   ├── config.py            # Configuration management
│   └── main.py              # Application entry point
├── alembic/                 # Database migrations
├── tests/                   # Test files
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
└── .env.example            # Environment variables template
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user profile

### Devices
- `GET /api/v1/devices` - List all devices
- `POST /api/v1/devices` - Register new device
- `GET /api/v1/devices/{id}` - Get device details
- `POST /api/v1/devices/{id}/control` - Control device (ON/OFF)
- `GET /api/v1/devices/{id}/status` - Get real-time status

### Energy
- `GET /api/v1/energy/realtime` - Real-time power usage
- `GET /api/v1/energy/history` - Historical energy data
- `GET /api/v1/energy/summary` - Usage summary (today/week/month)

### Automation
- `GET /api/v1/automation/rules` - List automation rules
- `POST /api/v1/automation/rules` - Create automation rule
- `GET /api/v1/automation/logs` - Execution history

### AI/ML
- `GET /api/v1/ai/predictions` - Get AI predictions
- `POST /api/v1/ai/predictions/{id}/feedback` - Submit feedback
- `GET /api/v1/ai/patterns` - Get usage patterns
- `GET /api/v1/ai/insights` - Get AI insights

## MQTT Topics

```
home/{home_id}/devices/{device_id}/
├── telemetry   # Device publishes power readings
├── status      # Device publishes online/offline
├── command     # Backend sends ON/OFF commands
└── response    # Device acknowledges commands
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection URL | Required |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `MQTT_BROKER_HOST` | MQTT broker hostname | `localhost` |
| `MQTT_BROKER_PORT` | MQTT broker port | `1883` |
| `SECRET_KEY` | Application secret key | Required |
| `JWT_SECRET_KEY` | JWT signing key | Required |
| `DEBUG` | Enable debug mode | `false` |

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

## License

MIT License
