# backend.py — Reçoit MQTT, stocke dans InfluxDB, déclenche alertes
import paho.mqtt.client as mqtt
import json, time
from collections import deque
import numpy as np
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from config import *

# ─── Connexion InfluxDB ───
influx    = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = influx.write_api(write_options=SYNCHRONOUS)

# ─── Client MQTT pour les alertes ───
alert_client = mqtt.Client(client_id="backend-alert-am")
alert_client.connect(MQTT_BROKER, MQTT_PORT)
alert_client.loop_start()

# ─── Détection anomalie Z-Score par machine ───
windows = {m: deque(maxlen=20) for m in MACHINES}

def detect_anomaly(machine_id, temperature):
    w = windows[machine_id]
    w.append(temperature)
    if len(w) < 5:
        return None, None, False
    arr  = np.array(w)
    mean = round(float(np.mean(arr)), 2)
    std  = float(np.std(arr))
    if std == 0:
        return mean, 0.0, False
    z = round(abs((temperature - mean) / std), 2)
    return mean, z, z > 2.5

# ─── Stockage InfluxDB ───
def store(data, mean, z_score, is_anomaly):
    point = (
        Point("machine_metrics")
        .tag("machine_id", data["machine_id"])
        .field("temperature", float(data["temperature"]))
        .field("presence",    int(data["presence"]))
        .field("machine_on",  int(data["machine_on"]))
        .field("status",      data.get("status", "normal"))
    )
    if mean is not None:
        point = point.field("rolling_mean", mean)
        point = point.field("z_score",      z_score or 0.0)
        point = point.field("is_anomaly",   int(is_anomaly))
    point = point.time(int(data["timestamp"]) * 1_000_000_000)
    write_api.write(bucket=INFLUX_BUCKET, record=point)
    print(f"  💾 Stocké dans InfluxDB")

# ─── Alertes ───
def send_alert(machine_id, message):
    print(f"  🚨 ALERTE : {message}")
    alert_client.publish("factory/alerts", json.dumps({
        "machine_id": machine_id,
        "message":    message,
        "timestamp":  time.time()
    }), qos=1)

# ─── Traitement des messages MQTT ───
def on_connect(client, userdata, flags, rc):
    print(f"✅ Backend connecté au broker MQTT")
    client.subscribe("factory/+/temperature", qos=1)
    client.subscribe("factory/+/presence",    qos=1)
    client.subscribe("factory/+/status",      qos=1)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        mid  = data.get("machine_id", "unknown")
        temp = data.get("temperature", 0)

        # Validation
        if not (-50 <= temp <= 150):
            print(f"  ⚠️ Température invalide : {temp}")
            return

        # Data Science
        mean, z, anomaly = detect_anomaly(mid, temp)

        # Stockage
        store(data, mean, z, anomaly)

        # Alertes IoT
        if temp > TEMP_CRITICAL:
            send_alert(mid, f"CRITIQUE : {temp}°C sur {mid}")
        elif temp > TEMP_WARNING:
            send_alert(mid, f"WARNING : {temp}°C sur {mid}")

        if not data.get("presence") and data.get("machine_on"):
            send_alert(mid, f"ABSENCE opérateur — arrêt {mid}")

        # Alerte Data Science
        if anomaly:
            send_alert(mid, f"ANOMALIE DS détectée (Z={z}) sur {mid}")

    except Exception as e:
        print(f"❌ Erreur : {e}")

# ─── Lancement ───
backend = mqtt.Client(client_id="backend-main-am")
backend.on_connect = on_connect
backend.on_message = on_message
backend.connect(MQTT_BROKER, MQTT_PORT)

print("🧠 Backend Smart Factory AM démarré...")
backend.loop_forever()