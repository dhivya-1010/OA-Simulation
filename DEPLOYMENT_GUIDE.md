# OsteoSense — Public Web Deployment Guide

This guide walks you through deploying **OsteoSense: Multi-Sensor OA Screening Simulation** as a publicly accessible, free-to-host web application.

---

## 🏛️ Architecture & Suitability Review

- **Main Simulation File**: [`app.py`](file:///c:/Users/kanak/Downloads/OA_SIM/app.py)
- **UI & Hosting Framework**: **Streamlit** + Embedded client-side **Three.js WebGL & Canvas** component.
- **Dependencies**: Listed in [`requirements.txt`](file:///c:/Users/kanak/Downloads/OA_SIM/requirements.txt):
  - `streamlit>=1.37.0`
  - `plotly>=5.18.0`
  - `numpy>=1.26.0`
- **Suitability Verdict**: **Streamlit is 100% suitable and already fully optimized.**
  - Because `app.py` embeds the 3D scene, kinematics loop, and gait state machine into a client-side WebGL component (`components.html`), all 3D rendering and gait animations run directly in the user's browser at a smooth **60 FPS** with **zero server roundtrip latency**.
  - No framework conversion or redesign is needed. All 3D anatomical meshes, 5 plantar FSR sensor pads, retention straps, IMUs, acoustic sensors, and gait modes are completely preserved.

---

## 🚀 Option 1: Streamlit Community Cloud (Recommended — Easiest & Free)

Streamlit Community Cloud is the fastest, simplest, and most seamless deployment method. It provides free public hosting, automatic HTTPS, and auto-deploys every time you push changes to GitHub.

### Step-by-step:

1. **Commit and push your files to GitHub**:
   Make sure your changes and new deployment files are committed to your GitHub repository:
   ```bash
   git add .
   git commit -m "Add cloud deployment configuration files"
   git push origin main
   ```

2. **Sign in to Streamlit Community Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io).
   - Log in with your GitHub account.

3. **Deploy the App**:
   - Click **"New app"** (or **"Create app"**).
   - Select your repository: `dhivya-1010/OA-Simulation` (or your fork).
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - Click **"Deploy!"**.

4. **App Live**:
   - Streamlit will install the dependencies from `requirements.txt` and launch your app.
   - Within 1–2 minutes, you will receive a public URL (e.g., `https://osteosense.streamlit.app`) that you can share with judges, evaluators, and users worldwide.

---

## ☁️ Option 2: Render.com (Free Web Service)

Render allows you to host the application on a containerized cloud environment with automatic HTTPS and custom domain support.

### Method A: 1-Click Blueprint (Using [`render.yaml`](file:///c:/Users/kanak/Downloads/OA_SIM/render.yaml))
1. Sign in to [render.com](https://render.com).
2. Click **"New +"** -> **"Blueprint"**.
3. Connect your GitHub repository.
4. Render will automatically read `render.yaml` and configure the Python build and start commands.
5. Click **"Apply"**.

### Method B: Manual Web Service Setup
1. Sign in to [render.com](https://render.com) and select **"New +"** -> **"Web Service"**.
2. Connect your GitHub repository.
3. Configure the settings:
   - **Name**: `osteosense-simulation`
   - **Environment / Runtime**: `Python 3`
   - **Branch**: `main`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**:
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0
     ```
   - **Instance Type**: `Free`
4. Click **"Create Web Service"**.
5. Once built, your app will be live at `https://<service-name>.onrender.com`.

---

## 🤗 Option 3: Hugging Face Spaces (Free Alternative)

Hugging Face Spaces natively supports Streamlit apps:

1. Create a free account at [huggingface.co](https://huggingface.co).
2. Click on your profile icon and select **"New Space"**.
3. Choose:
   - **Space name**: `osteosense-simulation`
   - **License**: MIT
   - **Space SDK**: **Streamlit**
   - **Space hardware**: Free (CPU basic)
4. Push your repository code to the Hugging Face Git remote, or connect your GitHub repository directly.
5. Your Space will build and provide a public URL and embeddable iframe.

---

## 🐳 Option 4: Containerized Deployment (Docker / Self-Hosted)

If deploying to a custom VPS (DigitalOcean, AWS EC2, GCP Compute Engine) or Google Cloud Run:

1. **Build Docker image**:
   ```bash
   docker build -t osteosense .
   ```

2. **Run container**:
   ```bash
   docker run -d -p 8501:8501 --name osteosense-app osteosense
   ```

3. Open `http://<your-server-ip>:8501`.

---

## 🔍 Post-Deployment Verification Checklist

Once your app is deployed, verify that the following components function properly:

- [ ] **3D Leg & Wearable Hardware**: Thigh, knee sleeve, shin, AS5600 goniometer, piezo sensors, and athletic shoe render cleanly in the 3D viewport.
- [ ] **Orbit Controls**: Left-click drag rotates the 3D model, right-click drag pans, and scroll wheel zooms.
- [ ] **Gait Modes**:
  - **Manual Mode**: Knee angle slider updates the joint angle dynamically between 0° and 120°.
  - **Walking Mode**: Clicking **Start** initiates the continuous 60 FPS gait cycle (0° extension to 38° flexion).
  - **Sit-to-Stand Mode**: Clicking **Start** executes the sit-to-stand motion between 85° and 1.5°.
- [ ] **Telemetry Panels**: All values (AS5600, Thigh IMU, Shin IMU, 5 FSR pads, Acoustic Piezos, MLX90614 Thermal) update continuously in sync with joint kinematics.
- [ ] **Risk Assessment Engine**: Score (0–100) and Level (`LOW`, `MODERATE`, `HIGH`) update dynamically.
