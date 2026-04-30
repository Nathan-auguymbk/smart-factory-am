# simulator.py — Simulation réaliste avec historique riche
import paho.mqtt.client as mqtt
import json, time, random, math
from config import MQTT_BROKER, MQTT_PORT, MACHINES

client = mqtt.Client(client_id="simulator-am")
client.connect(MQTT_BROKER, MQTT_PORT)
client.loop_start()

print("🚀 Simulateur Smart Factory AM démarré...")

tick = 0
while True:
    tick += 1
    for machine_id in MACHINES:

        # ─── Simulation réaliste ───
        # Cycle sinusoïdal (montée/descente naturelle)
        cycle = math.sin(tick * 0.05) * 8

        # Tendance lente qui monte
        trend = tick * 0.03

        # Bruit aléatoire
        noise = random.uniform(-2, 2)

        # Température de base différente par machine
        base = 25 if machine_id == "machine1" else 23
        temperature = round(base + cycle + trend + noise, 2)

        # ─── Scénarios spéciaux ───

        # Surchauffe soudaine toutes les 150 ticks
        if tick % 150 == 0:
            temperature += random.uniform(15, 25)
            print(f"🔥 SURCHAUFFE simulée sur {machine_id} !")

        # Refroidissement (machine éteinte) toutes les 200 ticks
        if tick % 200 in range(10, 20):
            temperature = round(random.uniform(18, 22), 2)
            presence = False
            machine_on = False
        else:
            presence = random.random() > 0.05  # 5% chance absence
            machine_on = True

        # Panne aléatoire rare
        if random.random() < 0.02:
            presence = False
            print(f"⚠️  ABSENCE opérateur simulée sur {machine_id}")

        # Statut
        if temperature > 35:
            status = "critical"
        elif temperature > 28:
            status = "warning"
        else:
            status = "normal"

        payload = json.dumps({
            "machine_id":  machine_id,
            "timestamp":   time.time(),
            "temperature": temperature,
            "presence":    presence,
            "machine_on":  machine_on,
            "status":      status
        })

        client.publish(f"factory/{machine_id}/temperature", payload, qos=1)
        client.publish(f"factory/{machine_id}/presence",    payload, qos=1)
        client.publish(f"factory/{machine_id}/status",      payload, qos=1)

        icon = "🔴" if status == "critical" else "🟡" if status == "warning" else "🟢"
        print(f"[{tick:04d}] {machine_id} | 🌡️ {temperature}°C | 👤 {presence} | {icon} {status}")

    time.sleep(2)  # toutes les 2 secondes = plus de données