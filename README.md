# 🩺 Environment Doctor (`env-doctor`)

Ein universelles Diagnose-Werkzeug für Entwicklungsumgebungen. `env-doctor` liest eine einfache Konfigurationsdatei in Ihrem Projekt und prüft, ob alle Anforderungen (Python-Version, System-Tools, Abhängigkeiten, Netzwerkverbindungen) erfüllt sind, um das "Bei mir geht's aber nicht"-Problem zu lösen.

## ✨ Features

*   **Umfassende Prüfungen:** Validiert die Python-Version, externe System-Tools, Projekt-Abhängigkeiten und Netzwerkverbindungen.
*   **Einfache Konfiguration:** Definieren Sie alle Umgebungsanforderungen in einer einzigen, klaren `.env-doctor.yml`-Datei.
*   **Klare Ausgabe:** Gibt einen übersichtlichen Bericht im Terminal aus, der sofort zeigt, wo Probleme liegen.
*   **Installierbares CLI-Tool:** Dank `pyproject.toml` kann das Tool einfach mit `pip` installiert und von überall aus aufgerufen werden.

## 🚀 Installation und Nutzung

### 1. Installation

Sie können den `env-doctor` direkt von seinem zukünftigen GitHub-Repository installieren oder lokal für die Entwicklung einrichten.

**Option A: Installation via `pip` (von GitHub, sobald hochgeladen)**
```bash
pip install git+https://github.com/IHR-BENUTZERNAME/env-doctor.git
```

**Option B: Lokale Entwicklungsumgebung**
Klonen Sie das Repository, navigieren Sie in den `env-doctor`-Ordner und installieren Sie es im "editierbaren" Modus. Dies ist ideal für die Entwicklung.
```bash
cd pfad/zum/env-doctor
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
pip install -e .
```
Durch `pip install -e .` wird der `env-doctor`-Befehl in Ihrem Terminal verfügbar, verweist aber direkt auf Ihren lokalen Quellcode.

### 2. Konfiguration

1.  Kopieren Sie die Beispieldatei `.env-doctor.example.yml` in das Stammverzeichnis **Ihres Projekts** (nicht des `env-doctor`-Projekts selbst).
2.  Benennen Sie die Datei in `.env-doctor.yml` um.
3.  Passen Sie die Datei an die Anforderungen Ihres Projekts an.

**`.env-doctor.yml` Beispiel:**
```yaml
# 1. Erforderliche Python-Version
python_version: '>=3.8, <4.0'

# 2. Notwendige System-Tools
system_tools:
  - name: git
    required: true
  - name: docker
    required: false  # Optionaler Check

# 3. Projekt-Abhängigkeiten
dependencies:
  file: 'requirements.txt'

# 4. Notwendige Netzwerkverbindungen
connections:
  - type: 'socket'
    label: 'Postgres Database'
    host: 'localhost'
    port: 5432
  - type: 'ping'
    label: 'Google.com'
    host: 'google.com'
```

### 3. Ausführung

Navigieren Sie in das Stammverzeichnis Ihres Projekts (wo sich die `.env-doctor.yml` befindet) und führen Sie einfach den Befehl aus:

```bash
env-doctor check
```

Oder, falls Ihre Konfigurationsdatei einen anderen Namen hat oder woanders liegt:
```bash
env-doctor check --config /pfad/zu/ihrer/config.yml
```

## 🛠️ Wie die Prüfungen funktionieren

*   **`python_version`:** Vergleicht die Version des aktiven Python-Interpreters mit dem [PEP 440](https://peps.python.org/pep-0440/)-Spezifizierer.
*   **`system_tools`:** Nutzt `shutil.which()`, um zu prüfen, ob ein Befehl im System-`PATH` gefunden werden kann.
*   **`dependencies`:** Liest die angegebene Datei (`requirements.txt` oder `pyproject.toml`), holt die aktuell installierten Pakete via `pip freeze` und vergleicht, ob alle Anforderungen erfüllt sind.
*   **`connections`:**
    *   `type: socket`: Versucht, eine TCP-Verbindung zum angegebenen Host und Port aufzubauen.
    *   `type: http`: Prüft ebenfalls eine TCP-Verbindung zu Port 80 oder 443 des Hosts.
    *   `type: ping`: Führt den systemeigenen `ping`-Befehl aus, um die Erreichbarkeit eines Hosts zu prüfen.
