#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>


// DISCLAIMER, onze gebruikt ESP32-C3 heeft geen 5GHz antenne dus kan mogelijks niet werken op normale Wifi Netwerken maar dit zou wel moeten gaan met een hotspot waarbij je "maximaliseer compatibiliteit" aanzet
// ================= CONFIGURATIE =================
// Vul hier je gegevens in
const char* ssid = "NETWERK_NAAM";
const char* password = "WACHTWOORD"; 

// Server instellingen
const char* serverUrl = "http://IP_SERVER:5000/api/data";
const char* sensorId = "ingang_1";// vul hier naam van de sensor in voor duidelijker overzicht


// Scan instellingen
const int scanTime = 5; // Scan duur in seconden
BLEScan* pBLEScan;

// Functie definities (zodat de volgorde niet uitmaakt)
void connectToWiFi();
void sendDataToServer(String mac, String name, int rssi);

void setup() {
    Serial.begin(115200);
    
    // BELANGRIJK VOOR ESP32-C3: 
    // Wacht even zodat de USB verbinding actief is voordat we printen
    delay(2000); 
    
    Serial.println("\n--- ESP32-C3 BLE Scanner Start ---");
    
    // 1. Verbind met WiFi
    connectToWiFi();
    
    // 2. Initialiseer BLE
    Serial.println("BLE Configureren...");
    BLEDevice::init("");
    pBLEScan = BLEDevice::getScan();
    pBLEScan->setActiveScan(true); // Active scan haalt meer data op (zoals namen)
    pBLEScan->setInterval(100);
    pBLEScan->setWindow(99);
    
    Serial.println("Setup voltooid. Start scannen...");
}

void loop() {
    // Check altijd of WiFi nog werkt, anders herverbinden
    if (WiFi.status() != WL_CONNECTED) {
        connectToWiFi();
    }

    Serial.println("\n--- Start Scan ---");
    
    // Start de scan (dit blokkeert de code voor 'scanTime' seconden)
    BLEScanResults* foundDevices = pBLEScan->start(scanTime, false);
    int deviceCount = foundDevices->getCount();
    
    Serial.printf("Apparaten gevonden: %d\n", deviceCount);

    // Loop door alle gevonden apparaten
    for (int i = 0; i < deviceCount; i++) {
        BLEAdvertisedDevice device = foundDevices->getDevice(i);
        
        // Data ophalen
        String macAddress = device.getAddress().toString().c_str();
        int rssi = device.getRSSI();
        
        // VEILIGE MANIER OM NAAM OP TE HALEN
        // We forceren een kopie naar een String object om crashes te voorkomen
        String deviceName = "Unknown";
        if (device.haveName()) {
            deviceName = String(device.getName().c_str());
        }
        
        Serial.printf("[%d] MAC: %s | RSSI: %d | Naam: %s\n", i+1, macAddress.c_str(), rssi, deviceName.c_str());
        
        // Verstuur direct naar de server
        sendDataToServer(macAddress, deviceName, rssi);
        
        // Kleine pauze om de WiFi stack niet te overbelasten
        delay(50); 
    }
    
    // CRUCIAAL: Geheugen opschonen voor de volgende ronde!
    pBLEScan->clearResults();
    
    Serial.println("Scan ronde klaar. Wachten...");
    delay(2000);
}

void connectToWiFi() {
    // Check of we al verbonden zijn. Zo ja: doe niks.
    if (WiFi.status() == WL_CONNECTED) {
        return;
    }

    Serial.println("\nWiFi verbinding herstellen...");
    
    // TRUC: Zet WiFi even helemaal UIT en weer AAN om de "sta is connecting" error te resetten
    WiFi.disconnect(true);  // Verbreek oude pogingen
    delay(100);
    WiFi.mode(WIFI_STA);    // Forceer Station modus
    delay(100);

    Serial.print("Verbinden met: ");
    Serial.println(ssid);
    
    WiFi.begin(ssid, password);
    
    // We geven hem nu iets meer tijd (10 seconden)
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(500);
        Serial.print(".");
        attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\nWiFi verbonden.");
        Serial.print("IP: ");
        Serial.println(WiFi.localIP());
    } else {
        Serial.println("\nWiFi verbinden is nog niet gelukt. We proberen het na de volgende scan opnieuw.");
    }
}

void sendDataToServer(String mac, String name, int rssi) {
    if (WiFi.status() != WL_CONNECTED) return;
    
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");
    
    // GEBRUIK JsonDocument (Werkt met ArduinoJson v6 én v7)
    // Geen vaste grootte meer nodig in v7
    JsonDocument doc;
    
    doc["sensor_id"] = sensorId;
    doc["mac"] = mac;
    doc["name"] = name;
    doc["rssi"] = rssi;
    // timestamp doen we niet via millis() want dat is tijd sinds start, 
    // beter om timestamp op de server toe te voegen bij ontvangst.
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    // POST Request
    int httpResponseCode = http.POST(jsonString);
    
    if (httpResponseCode > 0) {
        // Succes (200 of 201)
        // Serial.printf("Verzonden! Code: %d\n", httpResponseCode);
    } else {
        Serial.printf("HTTP Fout bij %s: %s\n", mac.c_str(), http.errorToString(httpResponseCode).c_str());
    }
    
    // Sluit verbinding
    http.end();
}

