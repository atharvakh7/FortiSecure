# 🛡️ FortiSecure
**Real-time DDoS Detection & Mitigation System**

FortiSecure is a machine-learning-powered network security simulation that detects and mitigates DDoS attacks in real-time. It features a Python Flask backend, Scikit-learn ML engine, and a live Javascript dashboard.

## 🚀 Features
- **Real-time Traffic Ingestion**: REST API to accept traffic logs.
- **ML Detection Engine**: Uses `RandomForest` and `IsolationForest` to identify DDoS patterns and Anomalies.
- **Bot Detection**: Heuristic analysis of User-Agents and behavior.
- **Live Dashboard**: Visualizes traffic volume, detected attacks, and blocked IPs.
- **Traffic Replay**: Tool to simulate Normal vs. DDoS traffic flows.
- **Auto-Mitigation**: Automatically blocks IPs with high attack probability.

## 🛠️ Tech Stack
- **Backend**: Python, Flask, SQLAlchemy, Pandas, Numpy, Scikit-learn
- **Frontend**: HTML5, Vanilla JS, Chart.js
- **Database**: SQLite (Development) / PostgreSQL (Production ready)

## 📦 Installation

1. **Clone the repository** (if applicable) or navigate to project folder.
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize Database**:
   ```bash
   python init_db.py
   ```

## ▶️ Running the System

1. **Start the Backend Server**:
   ```bash
   python run.py
   ```
   The dashboard will be available at `http://localhost:5000`.

2. **Simulate Traffic** (Open a new terminal):
   
   To simulate **Normal Traffic**:
   ```bash
   python replay_traffic.py 1
   ```

   To simulate a **DDoS Attack**:
   ```bash
   python replay_traffic.py 2
   ```

   To simulate **Bot Traffic**:
   ```bash
   python replay_traffic.py 3
   ```

## 🧠 ML Engine Logic
- Changes in request rate (requests/min)
- Payload size variance
- Unique endpoint diversity
- Models are auto-trained on first run if not found in `app/ml_engine/saved_models`.

## 📸 Dashboard
Open `http://localhost:5000` to see live attacks popping up in the alerts feed and the traffic chart updating in real-time.
