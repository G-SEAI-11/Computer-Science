# Personal Website

Flask-Website aus den LMS-Aufgaben **Personal Website I und II**: Die Startseite
zeigt ein Profil und Projekte aus PostgreSQL. Nach der Anmeldung können das
Profil sowie Projekte im Adminbereich bearbeitet werden.

Der Python-Code und die Templates sind bereits vorhanden. Für den ersten Start
brauchst du eine eigene virtuelle Python-Umgebung, eine PostgreSQL-Datenbank mit
Tabellen und Beispieldaten sowie zwei Umgebungsvariablen. Führe die folgenden
Schritte in dieser Reihenfolge aus.

## 1. Den richtigen Projektordner öffnen

Voraussetzungen: Python ab 3.10, eine laufende PostgreSQL-Instanz und ein
SQL-Editor wie pgAdmin. Für externe Bilder und die eingebundenen CSS-Bibliotheken
wird eine Internetverbindung benötigt.

Wenn du das gesamte Repository `Computer-Science` geöffnet hast, wechsle im
VS-Code-Terminal vom Repository-Hauptordner in das Projekt:

```sh
cd 05_sql_and_flask/02_web_development_with_flask/personal_website
```

Wenn du nur den Projektordner erhalten hast, öffne diesen Ordner direkt in
VS Code und starte dort ein neues Terminal. Der richtige Arbeitsordner enthält
**diese `README.md` und den inneren Ordner `personal_website` nebeneinander**:

```text
personal_website/              ← Hier laufen die Terminalbefehle.
├── README.md
├── .venv/                     ← Wird im nächsten Schritt lokal erstellt.
└── personal_website/          ← Python-Paket; nicht hier hineinwechseln.
    ├── __init__.py
    ├── config.py
    ├── db.py
    ├── routes/
    └── templates/
```

Mit `pwd` und `ls` (macOS/Linux) bzw. `Get-Location` und `Get-ChildItem`
(PowerShell) kannst du den Ordner prüfen. Alle folgenden **Terminalbefehle**
werden im äußeren Projektordner ausgeführt, nicht im Repository-Hauptordner
und nicht im inneren Python-Paket.

## 2. Virtuelle Umgebung erstellen und Pakete installieren

Die Umgebung einmal pro Rechner erstellen. Eine mitgelieferte `.venv` nicht
übernehmen: Virtuelle Umgebungen enthalten rechnerabhängige Pfade.

macOS/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Flask psycopg2-binary
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Flask psycopg2-binary
```

Falls PowerShell die Aktivierung blockiert, kannst du ohne Aktivierung mit dem
Python-Interpreter der Umgebung arbeiten:

```powershell
.\.venv\Scripts\python.exe -m pip install Flask psycopg2-binary
```

Verwende dann auch beim späteren Serverstart `.\.venv\Scripts\python.exe`
anstelle von `python`.

Bei aktivierter Umgebung prüfen:

```sh
python -c "import sys; print(sys.executable)"
```

Der ausgegebene Pfad muss auf die `.venv` **dieses Projekts** zeigen. In VS Code
unter **Python: Select Interpreter** ebenfalls diesen Interpreter auswählen.
Die Auswahl im Editor ersetzt nicht die Aktivierung im Terminal.

## 3. Eine leere Übungsdatenbank anlegen

Lege beispielsweise in pgAdmin eine neue Datenbank namens `personal_website`
an. Alternativ im SQL-Editor einer vorhandenen Verwaltungsdatenbank, etwa
`postgres`, diesen einzelnen Befehl außerhalb einer Transaktion ausführen:

```sql
CREATE DATABASE personal_website;
```

Öffne danach den SQL-Editor **für die neue Datenbank `personal_website`**.
`CREATE DATABASE` wechselt nicht automatisch die aktive Datenbank.
Bei einer bereitgestellten Cloud-Datenbank kannst du deren leere Übungsdatenbank
verwenden; ihr Name muss später in `PG_URI` stehen.

Die folgenden SQL-Blöcke im SQL-Editor ausführen, nicht im Python- oder
VS-Code-Terminal. Nur das Speichern von SQL-Text in einer Datei führt ihn nicht aus.

### Tabellen aus dem LMS

Einmal in der leeren Datenbank ausführen:

```sql
CREATE TABLE personal_info (
    info_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100),
    bio TEXT,
    location VARCHAR(100),
    email VARCHAR(100),
    picture TEXT
);

CREATE TABLE projects (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    demo_url TEXT,
    image TEXT,
    description TEXT
);

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100)
);
```

Die Spaltenreihenfolge ist wichtig: Der LMS-Code verwendet `SELECT *` und liest
die Ergebnisse über Positionen, beispielsweise `user[2]` für den Passwort-Hash.
Eine ältere README dieses Projekts zeigte stattdessen `email` und
`password_hash` in `users`. Diese Anleitung verwendet das LMS-Schema. Falls du
bereits ein anderes Schema hast, verwende für diesen Ablauf eine neue leere
Übungsdatenbank und passe `PG_URI` entsprechend an.

### Paddington, zwei Projekte und den Admin einfügen

Diesen Block **einmal** nach dem Anlegen der Tabellen ausführen. In der frisch
angelegten Tabelle erhält das erste Profil automatisch `info_id = 1`.
Der LMS-Adminbereich bearbeitet genau diese Zeile.

```sql
-- LMS-Beispielprofil. Die Bild-URL ist ein SQL-String in einfachen Anführungszeichen.
INSERT INTO personal_info (full_name, bio, location, email, picture)
VALUES (
    'Paddington Bear',
    'A well-mannered bear from Darkest Peru, fond of marmalade sandwiches and adventures.',
    'Darkest Peru',
    'paddington@bearmail.com',
    'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR8YXdveMvNNCsr0p4hh2eOLG1rtEYu6rdq5GY6yPQxirDDM_gxUHzQ8sUbZa9Ek3w3Jwg&usqp=CAU'
);

-- LMS-Beispielprojekte. Beim ersten Bild ist das im LMS fehlende Schlusszeichen ergänzt.
INSERT INTO projects (project_name, demo_url, image, description)
VALUES
    ('Project 1', 'https://demo.com', 'https://placehold.co/600x400', 'Some description'),
    ('Project 2', 'https://demo.com', 'https://placehold.co/600x400', 'Some description');

-- Öffentlicher LMS-Demo-Account; der gespeicherte scrypt-Hash gehört zu admin123.
INSERT INTO users (username, password, email)
VALUES (
    'admin',
    'scrypt:32768:8:1$eCkVMqBV8gmC94n5$b49c08f059f9eaf2031fd21bba69e84240ac01c0bf5c3b909f9d82da817773212c7cd97945bdecb81065b9dd0ad5b09c881373c0757ff278d8b1dd9322dfc85e',
    'admin@email.com'
);
```

Falls dein Datenbankclient nicht automatisch bestätigt, die Änderungen mit
**Commit** speichern. Danach prüfen:

```sql
SELECT info_id, full_name FROM personal_info;
SELECT project_id, project_name FROM projects;
SELECT user_id, username, email FROM users;
```

Erwartet werden ein Profil mit ID `1`, zwei Projekte und ein Admin. Den Seed
nicht erneut ausführen: Sonst entstehen doppelte Projekte bzw. Fehler wegen
bereits vorhandener IDs oder Benutzernamen. Für diese Website bleibt es bei
einer Profilzeile. Die Demo-URLs sind LMS-Platzhalter; die externen Bilder
können unabhängig von der Anwendung zeitweise nicht erreichbar sein.

## 4. Umgebungsvariablen im Server-Terminal setzen

Die Werte haben unterschiedliche Aufgaben:

| Wert | Verwendung |
| --- | --- |
| `PG_URI` | Verbindung zu deiner PostgreSQL-Datenbank; eigene Datenbank-Zugangsdaten einsetzen. |
| `SECRET_KEY=dev123` | Öffentlicher LMS-Demoschlüssel zum Signieren des Flask-Session-Cookies. |
| `admin@email.com` / `admin123` | Anmeldung im Browser; funktioniert nach dem Admin-INSERT aus Schritt 3. |

Der Website-Admin ist **kein PostgreSQL-Benutzer**. `admin123` deshalb nicht
automatisch als Datenbankpasswort in `PG_URI` verwenden.

macOS/Linux, lokale PostgreSQL-Datenbank:

```sh
export PG_URI='postgresql://BENUTZER:PASSWORT@localhost:5432/personal_website'
export SECRET_KEY=dev123
```

Windows PowerShell:

```powershell
$env:PG_URI = 'postgresql://BENUTZER:PASSWORT@localhost:5432/personal_website'
$env:SECRET_KEY = 'dev123'
```

`BENUTZER` und `PASSWORT` durch die Zugangsdaten deiner PostgreSQL-Instanz
ersetzen; gegebenenfalls auch Host, Port und Datenbankname anpassen.
Sonderzeichen in URI-Benutzername oder -Passwort müssen URL-kodiert sein,
beispielsweise `@` als `%40`.

Das allgemeine LMS-Muster für eine Verbindung mit vorgeschriebenem TLS lautet:

```sh
export PG_URI='postgresql://user:password@host:port/database?sslmode=require'
```

Für PowerShell denselben Connectionstring mit `$env:PG_URI = '…'` setzen.
Bei Cloud-Datenbanken den Connectionstring des Anbieters einschließlich seiner
TLS-Einstellungen verwenden. Eine lokale PostgreSQL-Installation unterstützt
nicht zwingend TLS; deshalb enthält das lokale Beispiel kein `sslmode=require`.
Die Anführungszeichen schützen unter anderem `?` vor einer Interpretation durch
die Shell, beispielsweise zsh.

Beide Variablen gelten für das jeweilige Terminal und die daraus gestarteten
Prozesse. Eine `.env` wird in diesem Projekt mit den oben installierten Paketen
nicht automatisch geladen. Für diese Anleitung daher die gezeigten
Terminalbefehle verwenden und echte Zugangsdaten nicht in Python-Dateien schreiben.

## 5. Server starten und die Website testen

Im selben Terminal, weiterhin im äußeren Projektordner und mit aktivierter
virtueller Umgebung:

```sh
python -m flask --app personal_website run --debug --port 8080
```

Das entspricht dem LMS-Aufruf `flask --app personal_website run --debug --port 8080`;
`python -m flask` verwendet ausdrücklich das Flask des gewählten Python-Interpreters.
Die zusätzliche LMS-Option `--host 0.0.0.0` entfällt hier: Der Debug-Server soll
für diese lokale Übung nur auf dem eigenen Rechner erreichbar sein.

1. **Startseite:** <http://127.0.0.1:8080/> – Paddington und beide Projekte werden angezeigt.
2. **Login:** <http://127.0.0.1:8080/auth/login> – E-Mail `admin@email.com`, Passwort `admin123`.
3. **Adminbereich:** <http://127.0.0.1:8080/admin/> – Profil oder Projekte bearbeiten.
4. Unter **Manage Projects → Create New Project** ein Projekt anlegen, anschließend
   bearbeiten und bei Bedarf löschen. PNG- und JPEG-Uploads sind bis 5.000.000 Bytes möglich.
5. **Logout:** <http://127.0.0.1:8080/auth/logout> – ein erneuter Admin-Aufruf führt zum Login.

Die Formulare werden im Browser ausgefüllt. Diese Anwendung hat keine
JSON-Registrierungsroute; der erste Benutzer entsteht durch den SQL-INSERT.
Der Server läuft, solange dieses Terminal läuft. Mit `Ctrl+C` stoppen.

## 6. Beim nächsten Start

Datenbank und Tabellen bleiben erhalten. `.venv`, Pakete und Beispieldaten
nicht jedes Mal neu anlegen. PostgreSQL muss laufen. Nach dem Wechsel in den
äußeren Projektordner in einem neuen Terminal:

macOS/Linux:

```sh
source .venv/bin/activate
export PG_URI='postgresql://BENUTZER:PASSWORT@localhost:5432/personal_website'
export SECRET_KEY=dev123
python -m flask --app personal_website run --debug --port 8080
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
$env:PG_URI = 'postgresql://BENUTZER:PASSWORT@localhost:5432/personal_website'
$env:SECRET_KEY = 'dev123'
python -m flask --app personal_website run --debug --port 8080
```

Erneut die eigenen Datenbankwerte einsetzen. Wenn du Umgebungsvariablen änderst,
Flask stoppen und aus diesem Terminal neu starten.

## Häufige Fehler

| Beobachtung | Prüfen |
| --- | --- |
| `Could not import 'personal_website'` | Liegt im aktuellen Ordner diese README neben dem inneren Python-Paket? |
| `No module named flask` / `psycopg2` | Ist die richtige `.venv` aktiviert und wurden die Pakete darin installiert? |
| `The SECRET_KEY environment variable must be set.` | `SECRET_KEY` im selben Terminal setzen, dann Flask starten. |
| Datenbankverbindung schlägt fehl | Läuft PostgreSQL? Stimmen `PG_URI`, Datenbankname und Datenbank-Zugangsdaten? |
| `relation ... does not exist` | Wurde das Schema in derselben Datenbank ausgeführt, auf die `PG_URI` zeigt? |
| Startseite zeigt 404 | Das Profil fehlt: Den Profil-INSERT in der richtigen Datenbank ausführen und bestätigen. |
| `Incorrect email.` / `Incorrect password.` | Admin-INSERT prüfen; Login mit E-Mail, Passwort `admin123`. In `users.password` muss der vollständige Hash stehen. |
| `duplicate key value violates unique constraint` beim Seed | Der betreffende Datensatz existiert bereits; INSERT nicht wiederholen. |
| Port 8080 ist belegt | Eigenen bisherigen Flask-Prozess mit `Ctrl+C` stoppen oder einen anderen Port wählen und die Browseradresse anpassen. |

## LMS-Bezug und Weitergabe

Grundlage sind [Personal Website I](https://learn.wbscodingschool.com/courses/software-engineering/lessons/web-development-with-flask/topic/%f0%9f%a7%a9-personal-website-i/)
und [Personal Website II](https://learn.wbscodingschool.com/courses/software-engineering/lessons/web-development-with-flask/topic/%f0%9f%a7%a9-personal-website-ii/).
Schema, Beispielinhalte, Admin-Hash und Demoschlüssel stammen aus diesen Aufgaben;
die oben genannten SQL-Anführungszeichen sind korrigiert.

Dieser vorhandene Unterrichtsstand enthält bereits eine Variante gegenüber dem
LMS: Beim Bearbeiten eines Projekts kann das bisherige Bild ohne erneuten Upload
erhalten bleiben. Außerdem liest die App-Factory `SECRET_KEY` direkt aus der
Umgebung und meldet einen fehlenden Wert ausdrücklich. Die Templates sind
stellenweise anders gestaltet. Diese funktionierenden Varianten bleiben erhalten.
Korrigiert sind die Bildpräfixe (`data:image/png;…` statt `data:image/image/png;…`),
der fehlende Link zum Anlegen eines Projekts und der frühe 404-Rückweg bei einem
fehlenden Profil, der die Datenbankverbindung ebenfalls schließen muss.

Zum Teilen **diese README und den inneren Ordner `personal_website`** weitergeben.
`.venv`, `__pycache__`, `.env` und echte Zugangsdaten gehören nicht dazu.
Die `.gitignore` im übergeordneten Repository schließt diese lokalen Dateien
für Git aus; beim manuellen Kopieren oder Erstellen eines ZIP-Archivs musst du
sie selbst weglassen.

`dev123` und `admin123` sind bewusst öffentliche Werte für die lokale LMS-Demo.
Der Entwicklungsserver und der vereinfachte Adminbereich (unter anderem ohne
CSRF-Schutz für Formulare) sind kein Stand für einen öffentlichen Produktivbetrieb.
