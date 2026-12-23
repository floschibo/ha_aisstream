# Changelog

## 2.4.0
- Letzte bekannte Position und Schiffswerte bleiben nach einem Neustart von Home Assistant erhalten
- "Last AIS Timestamp" ist jetzt ein Zeitsensor, die Oberfläche zeigt das Alter der letzten Meldung an (z. B. "vor 3 Minuten")
- **Neue Entitäts-IDs:** Schiffswerte heißen `sensor.<schiff>_speed_over_ground` usw. statt `device_tracker.<schiff>_<schiff>_speed_over_ground`. Die alten Entitäten werden beim Update entfernt.
- Geschwindigkeit und Kurs sind unbekannt statt 102,3 kn bzw. 360°, wenn das Schiff keine Werte sendet

## 2.3.0
- Datenquelle wählbar: Open Waters oder aisstream.io. aisstream.io stellt den Dienst am 31.12.2026 ein.
- Bestehende Einrichtungen bleiben bei aisstream.io, bis in den Optionen Quelle und API-Key geändert werden
- Wartezeit zwischen Verbindungsversuchen steigt jetzt bis auf 5 Minuten

## 2.2.1
- Veralteten Import von `TrackerEntity` ersetzt (entfällt in Home Assistant 2027.6)
- `via_device` durch `via_device_id` ersetzt (entfällt in Home Assistant 2027.8)
- Änderungen im Optionen-Dialog (API-Key, Bounding Box, MMSI-Liste) werden jetzt übernommen, die Integration lädt danach neu
- Verbindung läuft im Event Loop statt in einem eigenen Thread: Meldungen kommen ohne Verzögerung an, beim Entladen bleibt keine alte Verbindung offen
- Vom Server beendete Verbindungen werden als Fehler gezählt und mit wachsender Wartezeit neu aufgebaut
- Fehlermeldungen des Servers (z. B. ungültiger API-Key) erscheinen im Protokoll
- Heading ist unbekannt statt 511°, wenn das Schiff keines sendet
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
