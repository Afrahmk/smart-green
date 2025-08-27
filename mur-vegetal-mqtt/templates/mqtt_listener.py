import paho.mqtt.client as mqtt 
import base64
import json

BROKER = "192.168.5.121"
PORT = 1883
TOPIC = "application/e50a99b5-97f4-44f7-aa45-61efc6faebbf/device/2311111111111123/event/up"

def on_connect(client, userdata, flags, rc):
    print("✅ Connected with result code", rc)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        base64_data = payload.get("data", "")
        
        if not base64_data:
            print("❌ No 'data' field found in payload")
            return

        decoded_bytes = base64.b64decode(base64_data)
        decoded_string = decoded_bytes.decode("utf-8").strip()

        print(f"📦 Decoded payload: {decoded_string}")  # Ex: H_air:47|H_sol:68|L:558|A:Mau|T:25.9

        parts = decoded_string.split("|")
        parsed = {}

        for part in parts:
            if ":" not in part:
                continue  # skip invalid parts
            key, value = part.split(":", 1)

            if key == "H_air":
                parsed["humidity"] = value + " %"
            elif key == "H_sol":
                parsed["soilHumidity"] = value + " %"
            elif key == "L":
                parsed["light"] = value + " lux"
            elif key == "A":
                parsed["air"] = value
            elif key == "T":
                parsed["temperature"] = value + " °C"

        # Ajouter les champs manquants si absents
        complete_data = {
            "humidity": parsed.get("humidity", "N/A"),
            "soilHumidity": parsed.get("soilHumidity", "N/A"),
            "light": parsed.get("light", "N/A"),
            "air": parsed.get("air", "N/A"),
            "temperature": parsed.get("temperature", "N/A")
        }

        with open("data.json", "w") as f:
            json.dump(complete_data, f)

        print("✅ Data saved:", complete_data)

    except Exception as e:
        print("❌ Error processing message:", e)

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_forever()
