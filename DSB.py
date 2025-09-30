import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt
import json
import queue

# --- MQTT Setup ---
BROKER = "localhost"
PORT = 1883
TOPIC = "pc/stats"

# --- Globale Variablen ---
latest_data = {
    "cpu_usage": 0,
    "cpu_freq": 0,
    "ram_usage": 0,
    "gpu_usage": 0,
    "gpu_temp": 0
}

data_queue = queue.Queue()  # Thread-sichere Queue

# --- MQTT Callback Funktionen ---
def on_connect(client, userdata, flags, rc):
    print("Verbunden mit MQTT-Broker, Code:", rc)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8")
        data = json.loads(payload)
        data_queue.put(data)  # Thread-sicher
    except Exception as e:
        print("Fehler beim Verarbeiten:", e)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)
client.loop_start()

# --- GUI Setup ---
root = tk.Tk()
root.title("PC Dashboard")
root.geometry("800x480")
root.configure(bg="#1e1e2f")

# --- Metrics Setup ---
metrics = ["cpu_usage", "cpu_freq", "ram_usage", "gpu_usage", "gpu_temp"]
labels = {}
bars = {}

# --- Modern Colors & Fonts ---
FONT_LABEL = ("Helvetica", 16, "bold")
FONT_VALUE = ("Helvetica", 16)
BAR_HEIGHT = 25

def get_color(value):
    """Farben: grün <50%, gelb <80%, rot >=80%"""
    if value < 50:
        return "#4caf50"
    elif value < 80:
        return "#ffeb3b"
    else:
        return "#f44336"

# --- Style Setup ---
style = ttk.Style()
style.theme_use('clam')  # Modernere Theme
for metric in metrics:
    style.configure(
        f"{metric}.Horizontal.TProgressbar",
        troughcolor="#2e2e3f",
        background="#4caf50",
        thickness=BAR_HEIGHT
    )

# --- Widgets erstellen ---
for i, metric in enumerate(metrics):
    # Metric Name
    tk.Label(root, text=metric.replace("_", " ").upper(), font=FONT_LABEL, fg="white", bg="#1e1e2f").place(x=20, y=30 + i*70)
    
    # Metric Value
    labels[metric] = tk.Label(root, text="0", font=FONT_VALUE, fg="white", bg="#1e1e2f")
    labels[metric].place(x=250, y=30 + i*70)
    
    # Progressbar
    bar = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate",
                          maximum=100, style=f"{metric}.Horizontal.TProgressbar")
    bar.place(x=320, y=35 + i*70, height=BAR_HEIGHT)
    bars[metric] = bar

# --- Dashboard Update ---
def update_dashboard():
    # Neue Daten aus Queue holen
    while not data_queue.empty():
        data = data_queue.get()
        latest_data.update(data)

    # Werte aktualisieren
    for metric in metrics:
        value = latest_data.get(metric, 0)
        if metric in ["cpu_usage", "ram_usage", "gpu_usage"]:
            bars[metric]["value"] = value
            labels[metric]["text"] = f"{value:.0f}%"
            style.configure(f"{metric}.Horizontal.TProgressbar", background=get_color(value))
        elif metric == "cpu_freq":
            labels[metric]["text"] = f"{value:.0f} MHz" if value else "N/A"
        elif metric == "gpu_temp":
            labels[metric]["text"] = f"{value:.0f} °C" if value else "N/A"

    root.after(500, update_dashboard)  # 0,5 s Update

update_dashboard()

# --- Exit mit ESC ---
def exit_app(event):
    root.destroy()

root.bind("<Escape>", exit_app)
root.mainloop()