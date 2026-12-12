# Wortuhr Integration für Home Assistant

![image](https://raw.githubusercontent.com/paddyfeh1976/Wortuhr_HA/main/images/banner_klein.png)

**Dieses Projekt befindet sich noch in der Entwicklung. Verwendung erfolgt auf eigenes Risiko.**

Eine vollständige Home Assistant Integration zur Steuerung der [Wortuhr](https://www.wortuhr.daniel-stingl.de/) über die HTTP-API.

**Benötigt:** Home Assistant 2024.6.0+

## Features

- 🎯 **Texte & Events anzeigen**: Beliebige Texte mit Farben und Animationen auf der Wortuhr anzeigen
- 🎵 **Audio abspielen**: Sounddateien von der SD-Karte abspielen (mit Audiomodul)
- 🎭 **Modi wechseln**: Zwischen 21 verschiedenen Display-Modi umschalten (Zeit, Wetter, Datum, etc.)
- 🎨 **Umfangreiche Anpassungen**: Farben, LED-Effekte, Animationen, Hintergrundoptionen
- ⚙️ **Automatische Helligkeit**: Adaptive Helligkeitsanpassung basierend auf Lichtsensor
- 📊 **Sensor-Daten**: WLAN-Signalstärke, BSSID, Temperatur, Luftfeuchte, Luftdruck und weitere Daten
- 💡 **Light-Entity**: Native Home Assistant Light-Integration für die Wortuhr-Beleuchtung
- 🔧 **Geräteverwaltung**: Reboot, WiFi-Reset, MP3-Reset
- 🔔 **Benachrichtigungen**: Notify-Service für einfache Text-Ausgabe

## Installation

### Über HACS (empfohlen)

1. Öffne Home Assistant → HACS
2. Klicke auf **"Custom repositories"** (drei Punkte)
3. Füge folgende URL ein: `https://github.com/paddyfeh1976/Wortuhr_HA`
4. Kategorie: **Integration**
5. Suche nach **Wortuhr** und installiere die Integration
6. Starte Home Assistant neu

### Manuell

1. Klone das Repository oder lade es herunter
2. Kopiere `custom_components/wortuhr` nach `config/custom_components/wortuhr`
3. Starte Home Assistant neu

## Integration entfernen

1. Öffne **Einstellungen → Geräte & Dienste → Integrationen**.
2. Wähle **Wortuhr** und entferne den Eintrag. Dadurch werden die Integration und
   ihre Entitäten aus Home Assistant entfernt.
3. Bei einer HACS-Installation kannst du die Integration anschließend in HACS
   deinstallieren. Bei einer manuellen Installation lösche
   `custom_components/wortuhr` aus deinem Home-Assistant-Konfigurationsverzeichnis.
4. Starte Home Assistant neu, wenn du die Dateien manuell gelöscht hast.

Die Wortuhr selbst wird dadurch nicht zurückgesetzt. Ihre Firmware-Einstellungen
und sonstigen Gerätekonfigurationen bleiben unverändert.

## Konfiguration

1. Gehe zu **Einstellungen → Geräte & Services → Integrationen**
2. Klicke auf **"Integration hinzufügen"** und suche **"Wortuhr"**
3. Gib die **IP-Adresse oder den Hostnamen** deiner Wortuhr ein (optional mit Port)
4. Speichere die Integration

> Die Wortuhr muss von Home Assistant aus erreichbar sein. Das Abfrageintervall kann
> zwischen 5 und 3600 Sekunden eingestellt werden (Standard: 60 Sekunden).

## Unterstützte Services

Die Integration registriert folgende Services für erweiterte Funktionalität:

### `wortuhr.show_text`
Zeigt Text mit optionaler Farbe und Buzzer an.

```yaml
service: wortuhr.show_text
data:
  text: "Hallo Welt"
  color: 1           # 0-24 (Farbnummern)
  buzzer: 2          # 0=aus, 1=kurz, 2=lang (optional)
```

### `wortuhr.show_event`
Zeigt ein Event mit optionalen Animationen und Audio an. Ideal für Benachrichtigungen mit Effekten.

```yaml
service: wortuhr.show_event
data:
  text: "Morgen wird Gelbe Tonne geleert"
  color: 5
  audio: 750                    # Audio-Datei-Nummer (optional)
  preani: "MUELL_GELB"         # Animation vor dem Text
  postani: "MUELL_GELB"        # Animation nach dem Text
```

### `wortuhr.play_audio`
Spielt eine Sounddatei von der SD-Karte ab.

```yaml
service: wortuhr.play_audio
data:
  soundfile: 819
  volume: 100        # 0-100 (optional)
```

### `wortuhr.set_mode`
Schaltet den Display-Modus um. Mit `sound: true` wird ein Ton abgespielt.

```yaml
service: wortuhr.set_mode
data:
  mode: 2            # 0-20 (siehe Modusliste)
  sound: true        # true/false (optional)
```

### `notify.wortuhr`
Einfacher Notify-Service zum Anzeigen von Nachrichten.

```yaml
service: notify.wortuhr
data:
  message: "Hallo Welt"
```

## Verfügbare Display-Modi

| Modus-ID | Beschreibung |
|----------|-------------|
| 0 | Zeit (Uhr) |
| 1 | Ansage / Text |
| 2 | Wochentag |
| 3 | Datum |
| 4 | Mondphase |
| 5 | Temperatur |
| 6 | Luftfeuchte |
| 7 | Luftdruck |
| 8 | Wetter |
| 12 | IP-Adresse |
| 13 | Testmodus |
| 18 | Timer |
| 20 | Aus |

*Hinweis: Die verfügbaren Modi können je nach Wortuhr-Firmware unterschiedlich sein.*

## Verfügbare Entitäten

Nach der Einrichtung stehen folgende Entitäten im Home Assistant zur Verfügung:

### 🔘 Button-Entitäten
- `Wortuhr reboot` - Startet die Wortuhr neu
- `Wortuhr WiFi Reset` - Setzt die WiFi-Konfiguration zurück
- `Wortuhr MP3 Reset` - Setzt den MP3-Player zurück
- `Wortuhr Nachricht anzeigen` - Zeigt die konfigurierte Nachricht an
- `Wortuhr Event anzeigen` - Zeigt die konfigurierte Nachricht mit Animationen an
- `Wortuhr Nachricht oder Event senden` - Sendet Text oder, bei gewählter Vor- oder Nachanimation, ein Event

### Lovelace-Karte zum Senden einer Nachricht oder eines Events

Die kombinierte Karte öffnet beim Antippen einen Dialog für Text, Farbe und
Animationen. Wenn mindestens eine Animation ausgewählt ist, wird ein Event
gesendet; ohne Animation wird nur der Text angezeigt. Die Eingaben werden auch
in den bestehenden Text- und Select-Entitäten gespeichert. Die bisherigen
Buttons bleiben verfügbar.

Füge in einem Dashboard eine manuelle Karte hinzu und ersetze `button.example`
durch die Entity-ID von **Wortuhr Nachricht oder Event senden**:

```yaml
type: custom:wortuhr-message-card
entity: button.example
```

### 📋 Select-Entitäten
- `Wortuhr LED Farbwechsel` - Effekt für LED-Farbwechsel
- `Wortuhr Minuten LED Farbwechsel` - Effekt für Minuten-LED
- `Wortuhr Minuten LED Farbe` - Farbe der Minuten-LED
- `Wortuhr Nachricht Textfarbe` - Textfarbe für Nachrichten
- `Wortuhr Event Pre-Animation` - Animation vor Event-Anzeige
- `Wortuhr Event Post-Animation` - Animation nach Event-Anzeige
- `Wortuhr Hintergrund Option` - Hintergrundeffekt-Einstellung

### 📝 Text-Entitäten
- `Wortuhr Nachricht` - Nachrichtentext zum Anzeigen

### 🔗 Zusammenhang zwischen Select- und Light-Entitäten
Die Light-Entitäten sind eng mit den Select-Entitäten verknüpft:
- `wortuhr_minutes` wird über die Select-Entität `wortuhr_minute_led_change_select` gesteuert. Der Select entscheidet, ob die Minuten-LEDs wie Hauptfarbe, aus oder anders behandelt werden.
- `wortuhr_background_light` ist mit `wortuhr_background_option` gekoppelt. Wenn die Hintergrund-Light eingeschaltet oder farblich angepasst wird, wird der zugehörige Hintergrund-Select passend synchronisiert.
- Beim Einschalten oder Wechseln der Hintergrundfarbe wird `bgce=2` ("Immer") gesetzt.
- Beim Ausschalten des Hintergrund-Lichts wird `bgce=0` ("Aus") gesetzt.
- Die Hintergrundfarbe wird über `/BackgroundColor?bgcolor=RRGGBB` gesetzt, ohne `#`.

Diese Verknüpfung ist wichtig, weil die Wortuhr-API die Beleuchtung über verschiedene Settings-Parameter steuert und die Selects dabei die zugehörigen Modi und Zustände festlegen.

### 💡 Light-Entitäten
- `Wortuhr` - Haupt-Beleuchtung der Wortuhr mit Helligkeitssteuerung und Farbwahl
- `Wortuhr Minuten` - Minuten-LED-Beleuchtung als reine Farb-Light-Entity
- `Hintergrund Farbe` - Hintergrundbeleuchtung als reine Farb-Light-Entity

> Hinweis zu den Farb-Lights: Die Entitäten `Wortuhr Minuten` und `Hintergrund` unterstützen keine Helligkeitssteuerung, weil die Wortuhr-API dafür keine Funktion bereitstellt. In Home Assistant lässt sich die Helligkeitssteuerung nicht deaktivieren, sie ist also ohne Funktion.

### 🔌 Switch-Entitäten
- `Wortuhr Es ist` - "Es ist" Text anzeigen/verbergen
- `Wortuhr Automatische Helligkeit` - Adaptive Helligkeit aktivieren/deaktivieren

### 📊 Sensor-Entitäten (Diagnostik)
- WLAN-Signalstärke (RSSI)
- WLAN BSSID
- WLAN SSID
- IP-Adresse
- Temperatur
- Luftfeuchte
- Luftdruck
- Windgeschwindigkeit
- UV-Index
- Weitere Wetterdaten und Systeminformationen

### 🔔 Notify-Service
- `notify.wortuhr` - Serviceaufruf zum Anzeigen von Text-Benachrichtigungen

## Beispiele

### Automation: Erinnerung an die Gelbe Tonne

```yaml
automation:
  - alias: "Gelbe Tonne Erinnerung"
    trigger:
      platform: time
      at: "18:00:00"
    condition:
      - condition: time
        weekday:
          - wed
    action:
      - service: wortuhr.show_event
        data:
          text: "Morgen wird gelbe Tonne geleert"
          color: 5
          audio: 750
          preani: "MUELL_GELB"
          postani: "MUELL_GELB"
```

### Script: Guten Morgen

```yaml
script:
  good_morning:
    sequence:
      - service: wortuhr.show_text
        data:
          text: "Guten Morgen"
          color: 10
          buzzer: 1
      - delay:
          seconds: 3
      - service: wortuhr.set_mode
        data:
          mode: 0
          sound: false
```

### Benachrichtigung über Notify-Service

```yaml
automation:
  - alias: "Benachrichtigung auf Wortuhr"
    trigger:
      platform: state
      entity_id: binary_sensor.backdoor
      to: "on"
    action:
      - service: notify.wortuhr
        data:
          message: "Hintertür geöffnet"
```

### Helligkeit steuern

```yaml
script:
  dim_wortuhr:
    sequence:
      - service: light.turn_on
        target:
          entity_id: light.wortuhr
        data:
          brightness: 100  # 0-255
```

### Hintergrundfarbe und Hintergrundmodus

```yaml
action:
  - service: light.turn_on
    target:
      entity_id: light.wortuhr_background
    data:
      rgb_color: [26, 0, 188]
```

Der Hintergrundmodus kann unabhängig über den Select gesetzt werden:

```yaml
action:
  - service: select.select_option
    target:
      entity_id: select.wortuhr_background
    data:
      option: "Immer"
```

### Automatische Tagesgrüße

```yaml
automation:
  - alias: "Wortuhr Tagesgrüße"
    trigger:
      platform: time
      at:
        - "07:00:00"   # Morgens
        - "12:00:00"   # Mittags
        - "19:00:00"   # Abends
    action:
      - service: wortuhr.show_text
        data:
          text: "Guten Tag!"
          color: "{{ range(0, 25) | random }}"  # Zufällige Farbe
          buzzer: 1
      - delay:
          seconds: 5
      - service: wortuhr.set_mode
        data:
          mode: 0  # Zurück zur Uhr

## Tipps & erweiterte Konfiguration

### Farben-IDs (0-24)
Die verfügbaren Farbnummern entsprechen den vordefinierten Farben der Wortuhr. Die genaue Farbzuordnung kann je nach Firmware unterschiedlich sein. Experimentieren Sie, um die Farben zu finden, die Ihnen gefallen!

### Texte mit Sonderzeichen
Die Integration unterstützt umlaute und Sonderzeichen. Beachten Sie jedoch:
- Maximale Textlänge: ca. 28 Zeichen (abhängig vom Display)
- Sehr lange Texte werden automatisch gekürzt
- Manche Sonderzeichen werden vom Display möglicherweise nicht unterstützt

### Performance-Tipps
1. **Zu viele Automationen**: Begrenzen Sie die Häufigkeit der Text-Ausgaben
2. **Lange Verzögerungen vermeiden**: Mehrere schnelle Requests können die Wortuhr überlasten
3. **Zeitbasierte Automationen**: Nutzen Sie `delay` oder `wait_for_trigger` um Requests zu verteilen

### Mehrere Wortuhren
Wenn Sie mehrere Wortuhren haben, können Sie diese über separate Home Assistant Integrationen hinzufügen. Jede Integration erstellt ihre eigenen Entitäten mit eindeutigem Präfix.

### Debug-Modus
Um HTTP-Requests zu debuggen, können Sie folgende Automation nutzen:

```yaml
automation:
  - alias: "Wortuhr Debug"
    trigger:
      platform: homeassistant
      event: start
    action:
      - service: logger.set_level
        data:
          wortuhr: DEBUG
```

## Fehlerbehebung

### Problem: Integration lässt sich nicht hinzufügen
- **Prüfpunkte:**
  - IP-Adresse der Wortuhr ist korrekt
  - Wortuhr ist im Netzwerk erreichbar und angeschaltet
  - Firewall blockiert keine Zugriffe auf Port 80 (HTTP)
  - Wortuhr und Home Assistant sind im gleichen Netzwerk
- **Lösungsvorschläge:**
  - Home Assistant neu starten
  - Wortuhr neu starten (Power-Reset)
  - IP-Adresse in der Netzwerk-Einstellung überprüfen

### Problem: Serviceaufrufe funktionieren nicht / HTTP-Fehler
- **Prüfpunkte:**
  - In Home Assistant Logs nach Fehlern suchen (Settings → System → Logs)
  - Wortuhr noch angeschaltet?
  - Netzwerkverbindung noch stabil?
- **Lösungsvorschläge:**
  - Serviceparameter überprüfen (siehe Beispiele oben)
  - Wortuhr ist ggf. überlastet → kurz warten
  - HTTP-Request direkt testen: `http://192.168.X.X/showText?text=Test&color=1`

### Problem: Entitäten werden nicht angezeigt
- **Lösungsvorschläge:**
  - Integration erfolgreich konfiguriert? (Geräte & Services > Integrationen)
  - Entitäten sind teilweise deaktiviert (standardmäßig deaktivierte Sensoren aktivieren)
  - Home Assistant neu starten

### Problem: Licht-Entität funktioniert nicht
- Wortuhr-Firmware muss Unterstützung für Helligkeitsregelung haben
- LED-Modul muss installiert sein
- Bei `Wortuhr Minuten` und `Hintergrund Farbe` ist die Bedienung bewusst auf Farbwahl beschränkt, weil die API keine Brightness-Unterstützung bietet

## Bekannte Einschränkungen

- Wortuhr und Home Assistant müssen sich im gleichen Netzwerk befinden
- HTTP-API unterstützt aktuell keine Authentifizierung (lokal sicher, aber nicht remote)
- Die verfügbaren Animation, Modi und Farben können je nach Wortuhr-Firmware unterschiedlich sein
- Maximale Textlänge beträgt in der Regel 28 Zeichen (abhängig von Displaygröße)

## Zusätzliche Ressourcen

### Offizielle Wortuhr Website
- [Wortuhr von Daniel Stingl](https://www.wortuhr.daniel-stingl.de/) - Offizielle Seite mit Hardware-Informationen
- [Wortuhr API Dokumentation](https://www.wortuhr.daniel-stingl.de/) - HTTP-API Dokumentation
- [Community Forum](https://www.wortuhr.daniel-stingl.de/) - Austausch mit anderen Benutzern

### Home Assistant Dokumentation
- [Home Assistant Integration Development](https://developers.home-assistant.io/docs/creating_integration_manifest/)
- [Home Assistant Services](https://www.home-assistant.io/docs/scripts/service-calls/)
- [Home Assistant Automations](https://www.home-assistant.io/docs/automation/)

## Tests und Entwicklung

Die Python-Tests liegen im Verzeichnis `tests/` und können lokal ausgeführt werden:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Mit Coverage-Messung und Mindestschwelle von 70 %:

```powershell
python -m pip install coverage
python -m coverage erase
python -m coverage run -m unittest discover -s tests -p "test_*.py" -v
python -m coverage report
```

Die Konfiguration in `.coveragerc` misst Statements und Branches für `custom_components/wortuhr`. Aktuell liegt die Branch-/Statement-Coverage bei 98 %. Die CI-Schwelle beträgt 95 %. Die verbleibenden Zweige liegen vor allem in seltenen Restore-, Entitäts-Sync- und Fehlerpfaden.

Für die empfohlenen Prüfungen werden zusätzlich [Ruff](https://docs.astral.sh/ruff/) und Python-Compile-All verwendet:

```powershell
python -m pip install ruff
ruff check custom_components/wortuhr/light_background.py custom_components/wortuhr/select_background_option.py custom_components/wortuhr/text_background_color_picker.py tests/test_light_background.py tests/test_services.py
ruff format --check custom_components/wortuhr/light_background.py custom_components/wortuhr/select_background_option.py custom_components/wortuhr/text_background_color_picker.py tests/test_light_background.py tests/test_services.py
python -m compileall -q custom_components tests
```

GitHub Actions prüft bei Pushes und Pull Requests:

- Unit-Tests mit Python 3.12 und 3.13
- Python-Syntax und gezieltes Ruff-Linting
- Formatierung der geänderten Python-Dateien
- Home Assistant Hassfest
- HACS-Integrationsvalidierung

## Versionierung und Releases

Jeder Push auf `main` erstellt automatisch ein GitHub-Release. Die Versionsnummer folgt
SemVer: `feat:` erhöht die Minor-Version, `BREAKING CHANGE:` oder ein Commit-Typ mit `!`
erhöht die Major-Version, alle anderen Änderungen erhöhen die Patch-Version. Der Workflow
aktualisiert die Version in `manifest.json` und erstellt dazu passend ein `vMAJOR.MINOR.PATCH`-Tag.

## Lokalisierung

Die Integration verwendet Home-Assistant-Entity-Übersetzungen. Englisch ist die Quellsprache in `strings.json`; deutsche Übersetzungen stehen in `translations/de.json`.

## Support & Community

- 🐛 **Bug-Reports**: [GitHub Issues](https://github.com/paddyfeh1976/Wortuhr_HA/issues)
- 💡 **Feature-Requests**: [GitHub Issues](https://github.com/paddyfeh1976/Wortuhr_HA/issues)
- 💬 **Diskussionen**: [GitHub Discussions](https://github.com/paddyfeh1976/Wortuhr_HA/discussions)
- ⭐ **Gefällt dir die Integration?** Gib dem Repo einen Star auf GitHub!

## Lizenz

MIT License


### Firmware-Hinweise: Helligkeit und Hintergrundfarbe

Bei der getesteten Firmware speichert alleiniges `br` über `/commitSettings` den Wert, aktualisiert aber nicht sofort die LED-Helligkeit. Eine manuelle Helligkeitsänderung muss `ab=0` zusammen mit `br` senden, zum Beispiel `/commitSettings?ab=0&br=30`. Dadurch wird die automatische Helligkeit deaktiviert.

Für sofortige Hintergrundfarbänderungen verwendet die Integration `/BackgroundColor?bgcolor=008000` mit einem sechsstelligen RGB-Hex-Wert ohne `#`. Der frühere Parameter `Bgc` funktioniert nicht. Die Alternative `/commitSettings?bgce=2&bgc=%23008000` setzt die Farbe ebenfalls, aktiviert dabei aber zugleich den Modus **Immer**. Deshalb verwendet die Integration den dedizierten Hintergrund-Endpunkt.
