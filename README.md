# 🏭 Smart Factory AM — Industrial IoT Monitoring System

> **Real-time supervision platform for industrial machines using IoT, MQTT, Python and Grafana**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![MQTT](https://img.shields.io/badge/MQTT-Mosquitto_2.0-orange)
![InfluxDB](https://img.shields.io/badge/InfluxDB-2.7.10-purple)
![Grafana](https://img.shields.io/badge/Grafana-13.0-red)
![Status](https://img.shields.io/badge/Status-Operational-green)
![Module](https://img.shields.io/badge/Module-216_IoT-lightgrey)

---

## 📋 Overview

Smart Factory AM is a complete **Industrial IoT monitoring solution** built for Satom Smart Industry. It enables real-time supervision of 10 industrial machines by collecting sensor data, transmitting it via MQTT, processing it through a Python backend, storing it in a time-series database, and visualizing it through live Grafana dashboards.

The system also integrates a **Data Science anomaly detection layer** using Z-Score statistical analysis to detect abnormal machine behavior before critical failures occur.

**Built as part of Module 216 — Industrial IoT Hackathon | Geneva Institute of Technology | 2026**

---

## 🎯 Key Features

- ✅ **Real-time monitoring** of 10 machines simultaneously
- ✅ **Automatic alerts** triggered by temperature thresholds or operator absence
- ✅ **Anomaly detection** via Z-Score statistical analysis
- ✅ **3 Grafana dashboards** — live temperature, machine status, 24h history
- ✅ **Full IoT pipeline** — sensor → MQTT → backend → database → visualization
- ✅ **Scalable architecture** — easily extendable to more machines

---

## 🏗️ System Architecture

```
┌─────────────────┐     MQTT QoS1      ┌──────────────────┐
│  ESP32 / Python  │ ─────────────────► │  Mosquitto       │
│  Simulator (x10) │   factory/+/temp   │  Broker :1883    │
└─────────────────┘                     └────────┬─────────┘
                                                  │ Subscribe
                                                  ▼
                                        ┌──────────────────┐
                                        │  Backend Python  │
                                        │  • Validation    │
                                        │  • Z-Score DS    │
                                        │  • Auto Alerts   │
                                        └────────┬─────────┘
                                                  │ Write API
                                                  ▼
                                        ┌──────────────────┐
                                        │  InfluxDB 2.7    │
                                        │  bucket: factory │
                                        └────────┬─────────┘
                                                  │ Flux Query
                                                  ▼
                                        ┌──────────────────┐
                                        │  Grafana :3000   │
                                        │  3 Live Panels   │
                                        └──────────────────┘
```

---

## 🧰 Tech Stack

| Component | Technology | Version | Role |
|---|---|---|---|
| IoT Broker | Mosquitto | 2.0 | MQTT message routing |
| Backend | Python | 3.11 | Data processing & alerts |
| Time-series DB | InfluxDB | 2.7.10 | Historical data storage |
| Dashboard | Grafana | 13.0 | Real-time visualization |
| Anomaly Detection | NumPy Z-Score | - | Data Science layer |
| IoT Simulation | paho-mqtt | 2.1 | ESP32 simulation |

---

## 📁 Project Structure

```
smart-factory-am/
├── config.py        ← Central configuration (broker, tokens, thresholds)
├── simulator.py     ← Simulates 10 ESP32 machines with realistic data
├── backend.py       ← MQTT subscriber + InfluxDB writer + alert engine
└── README.md        ← This file
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- [Mosquitto MQTT Broker](https://mosquitto.org/download/)
- [InfluxDB 2.7](https://portal.influxdata.com/downloads/)
- [Grafana 13.0](https://grafana.com/grafana/download?platform=windows)

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/smart-factory-am.git
cd smart-factory-am
```

### 2. Set up Python environment
```bash
python -m venv venv
venv\Scripts\activate
pip install paho-mqtt influxdb-client numpy
```

### 3. Start Mosquitto
```bash
net start mosquitto
netstat -an | findstr 1883   # Verify: should show LISTENING
```

### 4. Start InfluxDB
```bash
cd C:\influxdb
.\influxd.exe
# Access UI: http://localhost:8086
# Create org: satom | bucket: factory
```

### 5. Configure your token
Edit `config.py` and replace the token:
```python
INFLUX_TOKEN = "your_influxdb_token_here"
```

### 6. Launch the system

**Terminal 1 — Backend:**
```bash
python backend.py
# ✅ Backend connecté au broker MQTT
# 🧠 Backend Smart Factory AM démarré...
```

**Terminal 2 — Simulator:**
```bash
python simulator.py
# 🚀 Simulateur Smart Factory AM démarré...
# [0001] machine1 | 🌡️ 22.3°C | 👤 True | 🟢 normal
```

### 7. Open Grafana
Navigate to **http://localhost:3000** and import the dashboard.

---

## 📊 MQTT Topic Structure

```
factory/{machine_id}/temperature   ← Temperature readings (°C)
factory/{machine_id}/presence      ← Operator presence (bool)
factory/{machine_id}/status        ← Machine state (normal/warning/critical)
factory/alerts                     ← System-generated alerts
factory/{machine_id}/command       ← Control commands (STOP)
```

**QoS Levels:**
- `QoS 0` → High-frequency sensor data (loss acceptable)
- `QoS 1` → Critical alerts (guaranteed delivery)

**Message format (JSON):**
```json
{
  "machine_id":  "machine1",
  "timestamp":   1714500000.0,
  "temperature": 31.4,
  "presence":    true,
  "machine_on":  true,
  "status":      "warning"
}
```

---

## 🗄️ InfluxDB Schema

```
Bucket     : factory
Measurement: machine_metrics

Tags:
  machine_id    → machine1 to machine10

Fields:
  temperature   (float)   ← °C reading
  presence      (int)     ← 0=absent / 1=present
  machine_on    (int)     ← 0=OFF / 1=ON
  status        (string)  ← normal / warning / critical
  rolling_mean  (float)   ← 20-point sliding average (DS)
  z_score       (float)   ← Anomaly score (DS)
  is_anomaly    (int)     ← 0=normal / 1=anomaly detected (DS)
```

---

## 🚨 Alert Rules

| Condition | Level | Action |
|---|---|---|
| Temperature > 35°C | 🔴 CRITICAL | Alert published + machine stop |
| Temperature > 28°C | 🟡 WARNING | Alert published |
| Operator absent + machine ON | ⚠️ ABSENCE | Alert + machine stop |
| Z-Score > 2.5 | 🤖 ANOMALY | Data Science alert |

---

## 🤖 Data Science — Anomaly Detection

The system uses **Z-Score statistical analysis** on a rolling window of 20 values:

```python
arr  = np.array(window)           # Last 20 temperature values
mean = np.mean(arr)
std  = np.std(arr)
z    = abs((temperature - mean) / std)

is_anomaly = z > 2.5              # 2.5 std deviations = anomaly
```

This detects:
- Sudden temperature spikes
- Gradual drift from normal range
- Sensor malfunctions

---

## 📊 Grafana Flux Queries

**Panel 1 — Real-time Temperature:**
```flux
from(bucket: "factory")
  |> range(start: -10m)
  |> filter(fn: (r) => r._measurement == "machine_metrics")
  |> filter(fn: (r) => r._field == "temperature")
```

**Panel 2 — Machine Status:**
```flux
from(bucket: "factory")
  |> range(start: -1m)
  |> filter(fn: (r) => r._field == "machine_on")
  |> last()
```

**Panel 3 — 24h History:**
```flux
from(bucket: "factory")
  |> range(start: -24h)
  |> filter(fn: (r) => r._field == "temperature")
  |> aggregateWindow(every: 5m, fn: mean)
```

---

## 🧪 Demo Scenario

| Time | Event | System Response |
|---|---|---|
| T+0s | Startup ~22°C | ✅ All green, normal operation |
| T+30s | Temperature rising | 📈 Grafana curve rises |
| T+60s | Temp > 28°C | 🟡 WARNING alert published |
| T+90s | Temp > 35°C | 🔴 CRITICAL + machine stop |
| T+120s | Operator absent | ⚠️ ABSENCE alert + stop |
| T+150s | Z-Score > 2.5 | 🤖 DS anomaly detected |
| T+180s | Return to normal | ✅ All green restored |

---

## 🏆 Evaluation Criteria

| Criteria | Points | Status |
|---|---|---|
| TP Reuse (MQTT + API + DB + Grafana) | /30 | ✅ Complete |
| Global Integration | /20 | ✅ Full stack operational |
| Functionality | /20 | ✅ 10 machines real-time |
| Dashboard | /15 | ✅ 3 Grafana panels |
| Automation | /15 | ✅ Alerts + DS anomaly |
| **Bonus** | +++ | ✅ 10 machines + Z-Score |

---

## 👤 Author

**AM** — Auguy Mabika  
Geneva Institute of Technology (GIT)  
Module 216 — Industrial IoT Hackathon  
April 2026

---

## 📄 License

This project was built for educational purposes as part of the GIT IoT curriculum.
