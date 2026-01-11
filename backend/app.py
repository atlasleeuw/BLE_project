from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import sqlite3
import json
import os
from mac_vendor_lookup import MacLookup

app = Flask(__name__)
CORS(app)  # Enable CORS voor frontend communicatie

# Database setup
DB_PATH = 'ble_data.db'

# Initialiseer MAC vendor lookup met lokale database + cache
mac_lookup = None
vendor_cache = {}  # In-memory cache

try:
    mac_lookup = MacLookup()
    # Download OUI database bij eerste keer opstarten
    try:
        mac_lookup.update_vendors()
        print("OUI vendor database geüpdatet")
    except:
        print("OUI database bestaat al of update gefaald (dit is ok)")
except Exception as e:
    print(f"Fout bij initialiseren MAC lookup: {e}")

def is_random_mac(mac_address):
    """Controleer of dit een random MAC adres is (privacy feature)"""
    try:
        # Normaliseer MAC adres formaat (verwijder dubbele punten, spaties, etc)
        mac_clean = mac_address.replace(':', '').replace('-', '').replace(' ', '').upper()
        
        # Haal het eerste byte (eerste 2 hex karakters)
        first_byte = int(mac_clean[0:2], 16)
        
        # Als bit 1 (locally administered) is gezet, is het random
        # Bit 1 van het eerste byte checken (0x02)
        is_random = (first_byte & 0x02) != 0
        
        if is_random:
            print(f"Random MAC gedetecteerd: {mac_address} (eerste byte: {hex(first_byte)})")
        
        return is_random
    except Exception as e:
        print(f"Error bij is_random_mac check voor {mac_address}: {e}")
        return False

def get_vendor(mac_address):
    """Haal vendor info op voor een MAC adres met caching"""
    try:
        # Check cache eerst
        if mac_address in vendor_cache:
            return vendor_cache[mac_address]
        
        # Check of het een random MAC is
        if is_random_mac(mac_address):
            vendor = "Random MAC (Privacy)"
            vendor_cache[mac_address] = vendor
            print(f"Vendor voor {mac_address}: {vendor}")
            return vendor
        
        # Lookup in lokale OUI database
        if mac_lookup:
            try:
                vendor = mac_lookup.lookup(mac_address)
                print(f"Vendor gevonden voor {mac_address}: {vendor}")
                vendor_cache[mac_address] = vendor
                return vendor
            except KeyError:
                # Niet gevonden in database
                vendor = "Unknown"
                vendor_cache[mac_address] = vendor
                print(f"Vendor voor {mac_address}: Unknown (niet in OUI database)")
                return vendor
            except Exception as e:
                print(f"Lookup error voor {mac_address}: {e}")
                return "Unknown"
        
        return "Unknown"
            
    except Exception as e:
        print(f"Error bij vendor lookup voor {mac_address}: {str(e)}")
        return "Unknown"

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
            vendor TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Maak indexen aan voor snellere queries
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_mac_address ON ble_scans(mac_address)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON ble_scans(timestamp)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sensor_id ON ble_scans(sensor_id)')
    
    conn.commit()
    conn.close()
    print("Database geïnitialiseerd met indexen")
    
def cleanup_old_data():
    """Verwijder data ouder dan 24 uur om database klein te houden"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM ble_scans 
            WHERE timestamp < datetime('now', '-24 hours')
        ''')
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        if deleted > 0:
            print(f"Cleanup: {deleted} oude records verwijderd")
    except Exception as e:
        print(f"Cleanup error: {e}")

@app.route('/')
def index():
    """Serve de frontend dashboard"""
    return render_template('index.html', active_page='dashboard')


@app.route('/team')
def team():
    """Eenvoudige team pagina"""
    members = [
        "Redouane Belhaj",
        "Moussa Moussaoui",
        "Mohamed El Amrati Bitit",
    ]
    return render_template('team.html', active_page='team', members=members)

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
        
        # Haal vendor info op
        vendor = get_vendor(mac)
        
        # Sla data op in database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO ble_scans (sensor_id, mac_address, device_name, rssi, vendor)
            VALUES (?, ?, ?, ?, ?)
        ''', (sensor_id, mac, name, rssi, vendor))
        conn.commit()
        conn.close()
        
        print(f"Data opgeslagen: {sensor_id} - {mac} - {vendor} - {rssi} dBm")
        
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
            SELECT sensor_id, mac_address, device_name, rssi, vendor, timestamp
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
                'vendor': row[4] if row[4] else 'Unknown',
                'timestamp': row[5]
            })
        
        return jsonify(devices), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/devices/unique', methods=['GET'])
def get_unique_devices():
    """
    Haal unieke devices op met hun laatste scan
    Parameters: limit (default 50), hours (default 2, kan decimaal zijn voor minuten)
    """
    try:
        # Cleanup oude data bij elke 10e request
        import random
        if random.randint(1, 10) == 1:
            cleanup_old_data()
        
        # Haal parameters op
        limit = request.args.get('limit', 50, type=int)
        hours = request.args.get('hours', 2, type=float)  # Float voor minuten support
        
        # Max 9999 devices (geen limiet als 9999 geselecteerd)
        if limit < 9999:
            limit = min(limit, 9999)
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Converteer uren naar minuten voor betere SQLite compatibiliteit
        minutes = int(hours * 60)
        
        cursor.execute('''
            SELECT mac_address, device_name, rssi, sensor_id, vendor, MAX(timestamp) as last_seen
            FROM ble_scans
            WHERE timestamp > datetime('now', '-' || ? || ' minutes')
            GROUP BY mac_address
            ORDER BY last_seen DESC
            LIMIT ?
        ''', (minutes, limit))
        rows = cursor.fetchall()
        conn.close()
        
        devices = []
        for row in rows:
            devices.append({
                'mac': row[0],
                'name': row[1],
                'rssi': row[2],
                'sensor_id': row[3],
                'vendor': row[4] if row[4] else 'Unknown',
                'last_seen': row[5]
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
