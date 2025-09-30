import psutil
import time
import json
import paho.mqtt.client as mqtt
import wmi

BROKER = "10.0.0.16"
PORT = 1883
TOPIC = "pc/stats"

client = mqtt.Client()
client.connect(BROKER, PORT, 60)

c = wmi.WMI(namespace="root\\OpenHardwareMonitor")

def get_gpu_data():
    gpu_data = {}
    try:
        for sensor in c.Sensor():
            if sensor.SensorType == 'Load' and 'GPU' in sensor.Name:
                gpu_data['gpu_usage'] = sensor.Value
            if sensor.SensorType == 'Temperature' and 'GPU' in sensor.Name:
                gpu_data['gpu_temp'] = sensor.Value
            if sensor.SensorType == 'Load' and 'GPU Memory' in sensor.Name:
                gpu_data['gpu_mem_usage'] = sensor.Value
            if sensor.SensorType == 'Data' and 'GPU Memory Used' in sensor.Name:
                gpu_data['gpu_mem_used'] = sensor.Value
            if sensor.SensorType == 'Power' and 'GPU' in sensor.Name:
                gpu_data['gpu_power'] = sensor.Value
    except Exception as e:
        print("Fehler beim Auslesen der GPU:", e)
    return gpu_data

psutil.cpu_percent(interval=None)

while True:
    stats = {
        "cpu_usage": psutil.cpu_percent(interval=None),
        "ram_usage": psutil.virtual_memory().percent,
        "ram_total": round(psutil.virtual_memory().total / (1024**3), 1),
        "ram_used": round(psutil.virtual_memory().used / (1024**3), 1),
        "cpu_cores": psutil.cpu_count()
    }

    stats.update(get_gpu_data())

    client.publish(TOPIC, json.dumps(stats))
    print("Data sent:", stats)
  
