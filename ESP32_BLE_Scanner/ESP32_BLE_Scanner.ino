#include <dummy.h>

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "WIFI_NAAM";
const char* password = "WACHTWOORD";

// Server endpoint
// SECURITY NOTE: Dit gebruikt HTTP (onveilig). Voor productie moet dit HTTPS zijn
// om Man-in-the-Middle attacks te voorkomen. Data wordt nu in plaintext verzonden.
const char* serverUrl = "http:IP_VAN_LAPTOP:5000/api/data";

// BLE scan parameters
const int scanTime = 5; // Scan tijd in seconden
BLEScan* pBLEScan;

// Sensor identificatie
const char* sensorId = "ingang_1";

// Callback class voor gevonden BLE devices
class MyAdvertisedDeviceCallbacks: public BLEAdvertisedDeviceCallbacks {
    void onResult(BLEAdvertisedDevice advertisedDevice) {
        Serial.printf("Gevonden apparaat: %s\n", advertisedDevice.toString().c_str());
    }
};

void setup() {
    Serial.begin(115200);
    Serial.println("ESP32 BLE Scanner gestart...");
    
    // WiFi connectie opzetten
    connectToWiFi();
    
    // BLE initialiseren
    Serial.println("Initialiseren van BLE...");
    BLEDevice::init("");
    pBLEScan = BLEDevice::getScan();
    pBLEScan->setAdvertisedDeviceCallbacks(new MyAdvertisedDeviceCallbacks());
    pBLEScan->setActiveScan(true); // Actieve scan voor meer info
    pBLEScan->setInterval(100);
    pBLEScan->setWindow(99);
    
    Serial.println("BLE Scanner klaar!");
}

void loop() {
    Serial.println("\n--- Nieuwe scan gestart ---");
    
    // Start BLE scan
    BLEScanResults foundDevices = pBLEScan->start(scanTime, false);
    int deviceCount = foundDevices.getCount();

    Serial.printf("Aantal gevonden apparaten: %d\n", deviceCount);

    // Verwerk elk gevonden apparaat
    for (int i = 0; i < deviceCount; i++) {
        BLEAdvertisedDevice device = foundDevices.getDevice(i);
        
        // Haal data op
        String macAddress = device.getAddress().toString().c_str();
        String deviceName = device.haveName() ? device.getName().c_str() : "Unknown";
        int rssi = device.getRSSI();
        
        Serial.printf("\nApparaat %d:\n", i + 1);
        Serial.printf("  MAC: %s\n", macAddress.c_str());
        Serial.printf("  Naam: %s\n", deviceName.c_str());
        Serial.printf("  RSSI: %d dBm\n", rssi);
        
        // Verstuur data naar server
        sendDataToServer(macAddress, deviceName, rssi);
        
        delay(100); // Korte pauze tussen requests
    }
    // BELANGRIJK: Clear results om geheugenproblemen te voorkomen
    pBLEScan->clearResults();
    
    delay(2000); // Wacht 2 seconden voor volgende scan
}

void connectToWiFi() {
    Serial.println("\nVerbinden met WiFi...");
    WiFi.begin(ssid, password);
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(500);
        Serial.print(".");
        attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\nWiFi verbonden!");
        Serial.print("IP adres: ");
        Serial.println(WiFi.localIP());
    } else {
        Serial.println("\nWiFi verbinding mislukt!");
    }
}

void sendDataToServer(String mac, String name, int rssi) {
    // Controleer WiFi verbinding
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Geen WiFi verbinding, data niet verzonden");
        return;
    }
    
    HTTPClient http;
    
    // SECURITY WARNING: HTTP is onveilig!
    // Voor productie omgeving:
    // 1. Gebruik HTTPS met certificaat validatie
    // 2. Implementeer API key authenticatie in de header
    // 3. Gebruik TLS 1.2 of hoger
    // Voorbeeld: http.begin(serverUrl, root_ca); voor HTTPS
    http.begin(serverUrl);
    
    // Set headers
    http.addHeader("Content-Type", "application/json");
    // SECURITY: Voeg hier een API key toe voor authenticatie
    // http.addHeader("X-API-Key", "your_secure_api_key");
    
    // Maak JSON object
    StaticJsonDocument<256> doc;
    doc["sensor_id"] = sensorId;
    doc["mac"] = mac;
    doc["name"] = name;
    doc["rssi"] = rssi;
    doc["timestamp"] = millis(); // Timestamp toevoegen
    
    // Serialize JSON
    String jsonString;
    serializeJson(doc, jsonString);
    
    Serial.println("Verzenden naar server:");
    Serial.println(jsonString);
    
    // Verstuur POST request
    int httpResponseCode = http.POST(jsonString);
    
    if (httpResponseCode > 0) {
        Serial.printf("HTTP Response code: %d\n", httpResponseCode);
        String response = http.getString();
        Serial.println("Response: " + response);
    } else {
        Serial.printf("Error code: %d\n", httpResponseCode);
        Serial.println("Error: " + http.errorToString(httpResponseCode));
    }
    
    http.end();
}

// CYBERSECURITY OPMERKINGEN:
// ===========================
// 1. HTTPS/TLS Encryptie: De huidige implementatie gebruikt HTTP wat onveilig is.
//    Data wordt in plaintext verzonden en kan onderschept worden.
//    Implementeer WiFiClientSecure voor HTTPS verbindingen.
//
// 2. Certificaat Validatie: Bij gebruik van HTTPS moet het server certificaat
//    gevalideerd worden om MITM attacks te voorkomen.
//
// 3. API Authenticatie: Voeg API keys of tokens toe in HTTP headers om
//    ongeautoriseerde toegang tot de API te voorkomen.
//
// 4. Data Encryptie: Overweeg end-to-end encryptie voor gevoelige MAC adressen
//    die personen kunnen identificeren (GDPR compliance).
//
// 5. Firmware Updates: Implementeer OTA (Over-The-Air) updates met digitale
//    signatures om gecompromitteerde firmware te voorkomen.
//
// 6. Netwerk Segmentatie: Plaats IoT apparaten in een apart VLAN gescheiden
//    van kritieke systemen.
