# 🌍 Global Deployment Guide

This guide will help you host your **AIoT Smart Home** application globally so it can be accessed from anywhere.

## 🏗️ Architecture Overview

To host this application globally, we need to deploy two main parts:
1.  **Frontend** (Next.js) -> Deployed to **Vercel** (Free & Fast).
2.  **Backend** (FastAPI + Services) -> Deployed to **Railway** or **Render** (Simplest for multi-container apps).

---

## 🚀 Part 1: Deploy Backend (Railway)

**Railway** is recommended because it handles PostgreSQL, Redis, and custom Docker containers (like MQTT/Kafka) very well.

### 1. Prepare for Deployment
1.  Make sure your project is pushed to **GitHub**.
2.  Sign up at [Railway.app](https://railway.app/).

### 2. Create Project
1.  Click **"New Project"** -> **"Deploy from GitHub repo"**.
2.  Select your repository.
3.  Choose the `backend` directory as the root if asked, otherwise Railway usually detects the `Dockerfile` in `/backend`.
    *   *Note*: If you are deploying the whole repo, you might need to configure the "Root Directory" in Railway settings to `/backend`.

### 3. Add Services
You need to add the database and message brokers. In your Railway project canvas:

1.  **PostgreSQL**: Click `New` -> `Database` -> `PostgreSQL`.
2.  **Redis**: Click `New` -> `Database` -> `Redis`.
3.  **MQTT (Mosquitto)**: 
    *   Click `New` -> `Docker Image`.
    *   Image name: `eclipse-mosquitto:2`
    *   Variables: Add a custom port trigger if needed, but Railway exposes internal ports securely.
4.  **Kafka (Redpanda)** (Optional if expensive): 
    *   Click `New` -> `Docker Image`.
    *   Image name: `redpandadata/redpanda:latest`
    *   Command: `redpanda start --smp 1 --memory 512M --overprovisioned --kafka-addr PLAINTEXT://0.0.0.0:9092`

### 4. Configure Environment Variables
Go to your **Backend Service** (the Python app) in Railway -> **Settings** -> **Variables**. Add these:

| Variable | Value (Example/Instruction) |
|----------|-----------------------------|
| `DATABASE_URL` | Use the Railway variable `${POSTGRES_URL}` |
| `REDIS_URL` | Use the Railway variable `${REDIS_URL}` |
| `MQTT_BROKER_HOST` | The private domain of your MQTT service (e.g., `mqtt.railway.internal`) |
| `SECRET_KEY` | Generate a random 32-char string |
| `JWT_SECRET_KEY` | Generate a random 32-char string |
| `CORS_ORIGINS` | `["https://your-frontend.vercel.app"]` (Update after deploying frontend) |

### 5. Run Migrations
Once deployed, go to the Backend Service -> **Shell (Terminal)** and run:
```bash
alembic upgrade head
python -m app.scripts.seed_data
```

---

## 🌐 Part 2: Deploy Frontend (Vercel)

### 1. Import Project
1.  Go to [Vercel.com](https://vercel.com) and click **"Add New..."** -> **"Project"**.
2.  Import your GitHub repository.

### 2. Configure Build
1.  **Framework Preset**: Next.js
2.  **Root Directory**: Click "Edit" and select `frontend`.
3.  **Environment Variables**:
    *   `NEXT_PUBLIC_API_URL`: The URL of your deployed Backend (from Part 1), e.g., `https://backend-production.up.railway.app`

### 3. Deploy
Click **Deploy**. Vercel will build your site and give you a global URL (e.g., `https://aiot-smart-home.vercel.app`).

---

## 🔄 Part 3: Connect Them

1.  **Update Backend CORS**:
    *   Go back to **Railway** -> Backend Service -> Variables.
    *   Update `CORS_ORIGINS` to include your new Vercel URL (e.g., `["https://aiot-smart-home.vercel.app"]`).
    *   Redeploy the backend.

2.  **Verify**:
    *   Open your Vercel URL.
    *   Try to login (default: `john@smarthome.demo` / `demo123456`).
    *   Check if data loads.

---

## 💡 Troubleshooting

-   **Database Error**: Ensure `DATABASE_URL` is correct format (begins with `postgresql+asyncpg://...`). If Railway gives `postgres://`, change it to `postgresql+asyncpg://`.
-   **CORS Error**: Check browser console. Ensure `CORS_ORIGINS` on backend matches your frontend URL exactly (no trailing slash).
-   **Mixed Content**: Ensure both Frontend and Backend are on HTTPS (Railway and Vercel do this automatically).
