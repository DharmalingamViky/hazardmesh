import csv
import json
import os
import time
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# Your Confluent Cloud Configuration
# ==========================================
conf = {
    'bootstrap.servers': os.environ['KAFKA_BOOTSTRAP_SERVERS'],
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.environ['KAFKA_API_KEY'],
    'sasl.password': os.environ['KAFKA_API_SECRET'],
    'client.id': 'pothole-sensor-producer'
}

topic_name = 'vehicle-sensor-data'
csv_file_path = 'trip1_sensors.csv'
vehicle_id = 'vehicle_trip_1'  # Used as the message key to keep the stream ordered

# ==========================================
# Delivery Callback
# ==========================================
def delivery_report(err, msg):
    """ Called once for each message to register delivery success or failure. """
    if err is not None:
        print(f"❌ Message delivery failed: {err}")
    else:
        print(f"✅ Sent: Key={msg.key().decode('utf-8')} Offset={msg.offset()} Partition={msg.partition()}")

# Initialize Kafka Producer
producer = Producer(conf)

print(f"Starting ingestion of {csv_file_path} to topic '{topic_name}'...")

# Read and stream the CSV data
with open(csv_file_path, mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file)
    
    previous_timestamp = None
    
    for row in reader:
        try:
            # Parse row data into correct data types
            current_timestamp = float(row['timestamp'])
            payload = {
                "timestamp": current_timestamp,
                "latitude": float(row['latitude']),
                "longitude": float(row['longitude']),
                "speed": float(row['speed']),
                "accelerometer": {
                    "x": float(row['accelerometerX']),
                    "y": float(row['accelerometerY']),
                    "z": float(row['accelerometerZ'])
                },
                "gyroscope": {
                    "x": float(row['gyroX']),
                    "y": float(row['gyroY']),
                    "z": float(row['gyroZ'])
                },
                "vehicle_id": vehicle_id
            }
            
            # Real-time replay simulation:
            # Sleep for the exact duration between sensor readings (e.g., 0.2s or 0.3s)
            if previous_timestamp is not None:
                delay = current_timestamp - previous_timestamp
                if delay > 0:
                    # Limit maximum sleep to prevent huge hangs if there's a gap in data
                    time.sleep(min(delay, 2.0)) 
            
            previous_timestamp = current_timestamp
            
            # Serialize payload to JSON string
            message_value = json.dumps(payload)
            
            # Produce message (Key is vehicle_id to ensure order within the partition)
            producer.produce(
                topic=topic_name,
                key=vehicle_id,
                value=message_value,
                callback=delivery_report
            )
            
            # Serve delivery callbacks from previous produce calls
            producer.poll(0)
            
        except ValueError as e:
            print(f"⚠️ Skipping invalid row due to parsing error: {e}")
            continue
        except KeyboardInterrupt:
            print("\n⏹️ Ingestion stopped by user.")
            break

# Block until all outstanding messages are sent
print("Flushing remaining messages...")
producer.flush()
print("🎉 Ingestion complete!")
