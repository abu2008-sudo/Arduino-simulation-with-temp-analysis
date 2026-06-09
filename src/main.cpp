#include <DHT.h>
#include <ArduinoJson.h>

#define DHTPIN  2
#define DHTTYPE DHT22

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(115200);
  dht.begin();
  delay(2000);
}

void loop() {
  float temp     = dht.readTemperature();
  float humidity = dht.readHumidity();

  if (isnan(temp) || isnan(humidity)) {
    Serial.println("{\"error\": \"read failed\"}");
    delay(2000);
    return;
  }

  StaticJsonDocument<64> doc;
  doc["temp"]     = round(temp     * 100.0) / 100.0;
  doc["humidity"] = round(humidity * 100.0) / 100.0;

  serializeJson(doc, Serial);
  Serial.println();

  delay(2000);
}