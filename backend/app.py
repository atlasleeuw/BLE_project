from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import sqlite3
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS voor frontend communicatie

# Database setup
DB_PATH = 'ble_data.db'

def init_db():
    """Initialiseer de database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ble_scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id TEXT NOT NULL,
            mac_address TEXT NOT NULL,
            device_name TEXT,
            rssi INTEGER NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("Database geïnitialiseerd")

@app.route('/')
def index():
    """Serve de frontend dashboard"""
    return render_template('index.html')

@app.route('/api/data', methods=['POST'])
def receive_data():
    """
    Endpoint om BLE scan data te ontvangen van ESP32
    Verwacht JSON: {"sensor_id": "ingang_1", "mac": "XX:XX", "name": "Device", "rssi": -70}
    """
    try:
        data = request.get_json()
        
        # Valideer data
        if not data or 'sensor_id' not in data or 'mac' not in data or 'rssi' not in data:
            return jsonify({"error": "Ongeldige data formaat"}), 400
        
        sensor_id = data.get('sensor_id')
        mac = data.get('mac')
        name = data.get('name', 'Unknown')
        rssi = data.get('rssi')
        
        # Sla data op in database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO ble_scans (sensor_id, mac_address, device_name, rssi)
            VALUES (?, ?, ?, ?)
        ''', (sensor_id, mac, name, rssi))
        conn.commit()
        conn.close()
        
        print(f"Data opgeslagen: {sensor_id} - {mac} - {name} - {rssi} dBm")
        
        return jsonify({
            "status": "success",
            "message": "Data ontvangen en opgeslagen"
        }), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/devices', methods=['GET'])
def get_devices():
    """
    Haal alle recente devices op (laatste 100 scans)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT sensor_id, mac_address, device_name, rssi, timestamp
            FROM ble_scans
            ORDER BY timestamp DESC
            LIMIT 100
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        devices = []
        for row in rows:
            devices.append({
                'sensor_id': row[0],
                'mac': row[1],
                'name': row[2],
                'rssi': row[3],
                'timestamp': row[4]
            })
        
        return jsonify(devices), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/devices/unique', methods=['GET'])
def get_unique_devices():
    """
    Haal unieke devices op met hun laatste scan
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT mac_address, device_name, rssi, sensor_id, MAX(timestamp) as last_seen
            FROM ble_scans
            GROUP BY mac_address
            ORDER BY last_seen DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        devices = []
        for row in rows:
            devices.append({
                'mac': row[0],
                'name': row[1],
                'rssi': row[2],
                'sensor_id': row[3],
                'last_seen': row[4]
            })
        
        return jsonify(devices), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """
    Haal statistieken op over de scans
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Total scans
        cursor.execute('SELECT COUNT(*) FROM ble_scans')
        total_scans = cursor.fetchone()[0]
        
        # Unique devices
        cursor.execute('SELECT COUNT(DISTINCT mac_address) FROM ble_scans')
        unique_devices = cursor.fetchone()[0]
        
        # Scans per sensor
        cursor.execute('''
            SELECT sensor_id, COUNT(*) as count
            FROM ble_scans
            GROUP BY sensor_id
        ''')
        sensors = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'total_scans': total_scans,
            'unique_devices': unique_devices,
            'sensors': [{'sensor_id': s[0], 'count': s[1]} for s in sensors]
        }), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    # Initialiseer database bij opstarten
    init_db()
    
    # Start Flask server
    # 0.0.0.0 zorgt ervoor dat het beschikbaar is voor externe verbindingen (ESP32)
    app.run(host='0.0.0.0', port=5000, debug=True)
