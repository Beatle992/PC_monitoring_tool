import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt
import json
import queue

BROKER = "localhost"
PORT = 1883
TOPIC = "pc/stats"

latest_data = {
    "cpu_usage": 0,
    "ram_usage": 0,
    "ram_total": 0,
    "ram_used": 0,
    "cpu_cores": 0,
    "gpu_usage": 0,
    "gpu_temp": 0,
    "gpu_mem_usage": 0,
    "gpu_mem_used": 0,
    "gpu_power": 0
}

data_queue = queue.Queue()

def on_connect(client, userdata, flags, rc):
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8")
        data = json.loads(payload)
        data_queue.put(data)
    except:
        pass

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)
client.loop_start()

root = tk.Tk()
root.title("PC Dashboard")
root.configure(bg="#1e1e1e")

# --- Vollbild ---
root.attributes("-fullscreen", True)

percent_metrics = ["cpu_usage", "ram_usage", "gpu_usage", "gpu_mem_usage"]
text_metrics = ["ram_total", "ram_used", "cpu_cores", "gpu_temp", "gpu_mem_used", "gpu_power"]

labels = {}
bars = {}

FONT_LABEL = ("Helvetica", 20, "bold")
FONT_VALUE = ("Helvetica", 20)
BAR_HEIGHT = 30

style = ttk.Style()
style.theme_use('clam')
for metric in percent_metrics:
    style.configure(
        f"{metric}.Horizontal.TProgressbar",
        troughcolor="#2e2e2e",
        background="#ff9800",
        thickness=BAR_HEIGHT
    )

all_metrics = percent_metrics + text_metrics

for i, metric in enumerate(all_metrics):
    tk.Label(root, text=metric.replace("_", " ").upper(), font=FONT_LABEL, fg="#ff9800", bg="#1e1e1e").place(x=50, y=50 + i*60)
    labels[metric] = tk.Label(root, text="0", font=FONT_VALUE, fg="white", bg="#1e1e1e")
    labels[metric].place(x=300, y=50 + i*60)

    if metric in percent_metrics:
        bar = ttk.Progressbar(root, orient="horizontal", length=700, mode="determinate",
                              maximum=100, style=f"{metric}.Horizontal.TProgressbar")
        bar.place(x=450, y=55 + i*60, height=BAR_HEIGHT)
        bars[metric] = bar

def update_dashboard():
    while not data_queue.empty():
        data = data_queue.get()
        latest_data.update(data)

    for metric in percent_metrics:
        value = latest_data.get(metric, 0)
        bars[metric]["value"] = value
        labels[metric]["text"] = f"{value:.0f}%"

    labels["gpu_temp"]["text"] = f"{latest_data['gpu_temp']:.0f} °C" if latest_data["gpu_temp"] else "N/A"
    labels["ram_total"]["text"] = f"{latest_data['ram_total']:.1f} GB"
    labels["ram_used"]["text"] = f"{latest_data['ram_used']:.1f} GB"
    labels["gpu_mem_used"]["text"] = f"{latest_data['gpu_mem_used']:.0f} MB"
    labels["cpu_cores"]["text"] = f"{latest_data['cpu_cores']}"
    labels["gpu_power"]["text"] = f"{latest_data['gpu_power']:.1f} W" if latest_data["gpu_power"] else "N/A"

    root.after(500, update_dashboard)

update_dashboard()

def exit_app(event):
    root.destroy()

root.bind("<Escape>", exit_app)
root.mainloop()
