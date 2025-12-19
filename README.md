# ESP32 BLE Scanner - Campus Project

Complete IoT oplossing voor het scannen en visualiseren van Bluetooth Low Energy (BLE) apparaten.

## 🚀 Quick Start

### 1. Start het Dashboard (Docker)

```powershell
docker-compose up --build
```

Dashboard: **http://localhost:5000**

### 2. Configureer ESP32

Pas in `ESP32_BLE_Scanner.ino` aan:

```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_LOCAL_IP:5000/api/data";
```

Installeer `ArduinoJson` bibliotheek en upload naar ESP32.

## 📁 Projectstructuur

```
├── ESP32_BLE_Scanner.ino      # Arduino sketch
├── backend/
│   ├── app.py                 # Flask API server
│   ├── requirements.txt       # Dependencies
│   └── templates/
│       └── index.html         # Dashboard
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔌 API Endpoints

- `POST /api/data` - Ontvang BLE scan data
- `GET /api/devices` - Alle recente scans
- `GET /api/devices/unique` - Unieke apparaten
- `GET /api/stats` - Statistieken

## 🛠️ Handmatige Setup (zonder Docker)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## 📊 Features

✅ Real-time BLE monitoring
✅ RSSI signaalsterkte visualisatie
✅ Auto-refresh elke 5 seconden
✅ SQLite database
✅ Responsive dashboard
✅ Docker deployment

## 🔒 Security

⚠️ **Productie aanbevelingen:**
- Gebruik HTTPS met SSL certificaten
- API key authenticatie
- Database encryptie
- Netwerk segmentatie (VLAN)

## 🐛 Troubleshooting

**ESP32 verbindt niet:**
- Check WiFi credentials
- Controleer 2.4GHz netwerk (geen 5GHz)
- Verify server IP adres

**Dashboard toont geen data:**
- Controleer Flask server op poort 5000
- Check browser console (F12) voor errors
- Verify ESP32 serveert naar correct IP

## 📝 To-Do

- [ ] HTTPS implementatie
- [ ] PostgreSQL database
- [ ] JWT authenticatie
- [ ] WebSocket real-time updates
- [ ] Grafana integratie
- [ ] MAC address hashing (GDPR)

---

**Campus Project - Educational Use**
