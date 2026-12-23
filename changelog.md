# Changelog

## 2.2.1
- Veralteten Import von `TrackerEntity` ersetzt (entfällt in Home Assistant 2027.6)
- `via_device` durch `via_device_id` ersetzt (entfällt in Home Assistant 2027.8)
- Benötigt mindestens Home Assistant 2026.8
- Dokumentationslink und Codeowner im Manifest korrigiert

## 2.2.0
- Hub-Gerät mit Sensoren für Verbindung und Fehler
- Eigenes Gerät pro Schiff mit Sensoren für Geschwindigkeit, Kurs, Heading, Navigationsstatus und AIS-Zeitstempel
- Schiffsnamen werden in der Konfiguration angegeben statt im Code
- **Nicht kompatibel mit der Konfiguration von 1.x:** Schiffe jetzt als `MMSI=Name;MMSI=Name`, Bounding Box als `min_lon,min_lat,max_lon,max_lat`. Die Integration muss nach dem Umstieg neu eingerichtet werden.
- Dienst `export_heatmap` entfernt

## 1.0.0
- Erste stabile Version
