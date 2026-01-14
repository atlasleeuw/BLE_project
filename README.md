# ESP32 BLE Scanner - Campus Project

Dit project is een complete IoT-oplossing voor het scannen en visualiseren van Bluetooth Low Energy (BLE) apparaten met een ESP32 en een Flask-dashboard.

## How to run (kort)

- Start met Docker (aanbevolen):
	- Open een terminal in de hoofdmap en voer uit: `docker-compose up --build`.
	- Surf naar: http://localhost:5000.
- Of start lokaal zonder Docker:
	- Ga naar de map `backend`, maak een virtualenv, installeer `requirements.txt` en start `python app.py`.
- Configureer daarna de ESP32 in `ESP32_BLE_Scanner/ESP32_BLE_Scanner.ino` met jouw wifi-gegevens en het IP-adres van de server.

## Overzicht

Het systeem bestaat uit:
- Een ESP32 die BLE-apparaten scant en resultaten via HTTP naar de backend stuurt.
- Een Python/Flask-backend met SQLite-database om alle scans op te slaan en te ontsluiten.
- Een webdashboard (HTML/JS/CSS) om statistieken en devices in real-time te bekijken.

## Vereisten

Om dit project te gebruiken heb je nodig:
- Docker Desktop (aanbevolen) of Python 3.10+ op je machine
- ESP32 (bijvoorbeeld ESP32-C3)
- Arduino IDE of VS Code met PlatformIO (om de ESP32 te flashen)
- Werkende wifi (2.4 GHz netwerk)

> Let op: de gebruikte ESP32-C3 in dit project ondersteunt geen 5 GHz wifi-netwerken.

## Snel starten met Docker

1. Zorg dat Docker Desktop draait.
2. Voer in de hoofdmap het volgende commando uit:

```powershell
docker-compose up --build
```

3. Open het dashboard in je browser:

- URL: http://localhost:5000

## Handmatige installatie (zonder Docker)

1. Ga naar de backend-map:

```powershell
cd backend
```

2. Maak en activeer een virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

3. Installeer de Python-dependencies:

```powershell
pip install -r requirements.txt
```

4. Start de Flask-server:

```powershell
python app.py
```

5. Open vervolgens http://localhost:5000 in je browser.

## ESP32 configuratie

Open het bestand `ESP32_BLE_Scanner/ESP32_BLE_Scanner.ino` en pas volgende waarden aan:

```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_LOCAL_IP:5000/api/data";
const char* sensorId = "ingang_1";
```

- Vervang `YOUR_WIFI_SSID` en `YOUR_WIFI_PASSWORD` door de gegevens van je wifi-netwerk.
- Vervang `YOUR_LOCAL_IP` door het IP-adres van de machine waarop de Flask-server draait.
- Pas `sensorId` eventueel aan zodat je sensoren in het dashboard kan onderscheiden.

Installeer in de Arduino IDE de bibliotheek `ArduinoJson` (versie 6 of hoger) en upload de sketch naar de ESP32.

## Projectstructuur

```
├── ESP32_BLE_Scanner/
│   └── ESP32_BLE_Scanner.ino   # Arduino sketch voor de ESP32
├── backend/
│   ├── app.py                  # Flask API server
│   ├── requirements.txt        # Python dependencies
│   ├── static/
│   │   ├── script.js           # Frontend logica
│   │   └── style.css           # Styling van het dashboard
│   └── templates/
│       ├── index.html          # Dashboard
│       └── team.html           # Teampagina
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## API Endpoints

- `POST /api/data` – Ontvang BLE-scan data van de ESP32.
- `GET /api/devices` – Laatste 100 scans.
- `GET /api/devices/unique` – Unieke apparaten met laatste scan, met filters.
- `GET /api/stats` – Statistieken (totaal aantal scans, unieke devices, per sensor).
- `GET /health` – Eenvoudige health-check van de backend.

## Belangrijkste features

- Real-time monitoring van BLE-apparaten.
- Visualisatie van RSSI-signaalsterkte.
- Auto-refresh van data (via JavaScript).
- Opslag in SQLite-database.
- Webdashboard dat ook op kleinere schermen bruikbaar is.
- Ondersteuning voor deployment via Docker.

## Security en productie-aanbevelingen

Voor productie-omgevingen zijn extra maatregelen nodig:
- Gebruik HTTPS met geldige SSL-certificaten.
- Voorzie authenticatie (bijvoorbeeld API-sleutel of JWT).
- Overweeg encryptie of een externe database (bijv. PostgreSQL).
- Segmenteer het netwerk (bijvoorbeeld via VLANs).
- Overweeg hashing of anonimiseren van MAC-adressen (GDPR).

## Troubleshooting

**ESP32 kan niet verbinden met wifi**
- Controleer SSID en wachtwoord.
- Zorg dat je een 2.4 GHz netwerk gebruikt.
- Controleer of de ESP32 binnen bereik van de router is.

**Dashboard toont geen data**
- Controleer of de Flask-server draait op poort 5000.
- Controleer of de ESP32 het juiste IP-adres en endpoint gebruikt.
- Kijk in de browserconsole (F12) voor eventuele JavaScript-fouten.

**Docker-container start niet**
- Controleer of Docker Desktop actief is.
- Bekijk de container-logs via Docker Desktop of `docker-compose logs`.

## Toekomstige uitbreidingen (ideeën)

- HTTPS-terminatie voor de webserver.
- Overschakelen naar PostgreSQL of een andere centrale database.
- JWT- of andere token-gebaseerde authenticatie.
- WebSocket-ondersteuning voor echte push-updates.
- Integratie met monitoringtools zoals Grafana.

---

Campusproject – uitsluitend voor educatief gebruik.
