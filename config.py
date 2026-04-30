# config.py — Configuration centrale du projet Smart Factory AM

MQTT_BROKER   = "localhost"
MQTT_PORT     = 1883

INFLUX_URL    = "http://localhost:8086"
INFLUX_TOKEN  = "your_token_here"
INFLUX_ORG    = "satom"
INFLUX_BUCKET = "factory"

TEMP_WARNING  = 28.0
TEMP_CRITICAL = 35.0

MACHINES = [f"machine{i}" for i in range(1, 11)]