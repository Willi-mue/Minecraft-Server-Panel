# TODO – Dashboard (Panel)

Code-Aufgaben für das Panel. Entscheidungen/Infos vom Entwickler: [DEV_TODO_DASHBOARD.md](DEV_TODO_DASHBOARD.md).
Die Live-Map hat eigene Listen: [TODO_LIVEMAP.md](TODO_LIVEMAP.md), [DEV_TODO_LIVEMAP.md](DEV_TODO_LIVEMAP.md).

**Zuständigkeit** (damit zwei Claudes parallel arbeiten können): `panel/` außer `panel/src/livemap.rs`,
`mapserver.rs`, `leaderboard.rs`, `waypoints.rs`; `app/static/` außer `app/static/map/`; außerdem
`docker/` und `datapacks/`. `mapgen/` nicht anfassen. Gemeinsam genutzte Dateien (`panel/src/main.rs`, `api.rs`,
`server.rs`, `config.rs`, `tasks.rs`, `Dockerfile`, `docker-compose*.yml`, `README.md`, `CLAUDE.md`) nur
gezielt und klein ändern und direkt vorher neu lesen – dort arbeitet evtl. gleichzeitig die Live-Map-Seite.

## Offen

- [ ] Feuerwerk bei Advancements
  - Bei jedem Advancement ein Feuerwerk über dem Spieler, bei Challenges ein großes (mehrere Raketen, Farben).
  - Datapacks haben keinen Trigger „irgendein Advancement“ (nur pro Advancement über `rewards.function`, dafür
    müsste man alle Vanilla-Advancements überschreiben → bricht bei Updates). Vorschlag: im Panel —
    `server.rs` erkennt schon Konsolenzeilen; neue Regex für „has made the advancement“ / „has reached the goal“ /
    „has completed the challenge“, dann `execute at <name> run summon firework_rocket …` (Name validiert,
    Befehl serverseitig gebaut). Braucht die Spielregel `announceAdvancements` (Default an); Schalter in den
    Panel-Einstellungen pro Server.
  - Eigene Server-Advancements können es zusätzlich direkt per `rewards.function` auslösen.
- [ ] Mods-/Plugins-Seite: Ladeanzeige während einer Aktion wie bei den Datapacks (`packBusy` in app.js) —
  bisher passiert bis zur Antwort sichtbar nichts.

## Optimierungen (Code-Audit 2026-12-22)

Nach Nutzen sortiert, am Code geprüft. Auswirkungen sind geschätzt, nichts davon ist gemessen.

- [ ] **Einstellungen gehen bei gleichzeitigen Änderungen verloren** (`api::update_settings`)
  - Lädt die Settings, macht beim Wechsel des Servertyps evtl. ein minutenlanges Backup und speichert danach den
    alten Stand: eine RAM-/Karten-Änderung dazwischen ist weg. Gleiches Muster in `remember_world_version`.
  - Lösung: Helfer in `config.rs`, der unter `SETTINGS_LOCK` lädt, eine Closure anwendet und speichert; erst nach
    dem Backup und nur mit den geänderten Feldern aufrufen.
- [ ] **Panic in einer Aktion sperrt den Server bis zum Panel-Neustart** (`server.rs`, `exclusive()`)
  - `action`/`task` werden nur nach normalem Ende zurückgesetzt, danach liefert alles 409. Kein konkreter Auslöser
    bekannt, reine Absicherung. Lösung: `catch_unwind(AssertUnwindSafe(..))` um `f(&me)` + kleiner Test.
- [ ] **Konsole: Zeilen gebündelt einfügen** (`app.js`, `connect()` / `appendLog`)
  - Jede Logzeile = eigenes DOM-Update, neue Zähler und erzwungenes Layout (`scrollHeight`); spürbar beim Start und
    bei gesprächigen Mods. Lösung: Zeilen sammeln und per `setTimeout` (~50 ms, kein `requestAnimationFrame`: steht
    im Hintergrund-Tab) auf einmal anhängen; Puffer in `resetLog()` leeren. Regex-Prüfungen bleiben pro Zeile.
- [ ] **Datapack-Liste liest und hasht jedes Paket zweimal** (`datapacks.rs`, `digest`)
  - Bei jedem `GET /datapacks` (auch bei jedem `loadState`) werden Bibliotheks- und Weltkopie komplett in den RAM gelesen.
  - Lösung: zuerst `size()` vergleichen, nur bei gleicher Größe hashen; Dateien dabei streamen.
- [ ] **SHA-512 der Mods zwischenspeichern** (`addons.rs`, `sha512`)
  - Jede Installation und jede Update-Prüfung hasht alle Jars neu (100 Mods ≈ 500 MB lesen).
    Lösung: Cache nach Pfad + mtime + Größe, wie `META_CACHE`.
- [ ] **Docker: Frontend-Änderung baut das Panel neu** (`Dockerfile`, Stufe `panel`)
  - `COPY app/static` steht vor dem Release-Build, gebraucht wird es nur für den Logo-Test. Lösung: erst
    `cargo build`, dann `COPY app/static`, dann `cargo test` als eigenes `RUN`.
- [ ] **Docker: `chown -R` evtl. bei jedem Start** (`docker-entrypoint.sh`)
  - Kann der Mount kein `chown` (laut Kommentar Docker Desktop/Windows), läuft es jedes Mal über alle Welten und Backups.
  - Zuerst prüfen: `docker compose exec <dienst> stat -c %u /data` — bei 1000 ist nichts zu tun. Sonst mit einer
    Testdatei prüfen, ob `chown` wirkt, und nur dann rekursiv ausführen (nicht mit dem Ordner selbst testen:
    bricht das `-R` danach ab, gilt er sonst als fertig).
- [ ] **Server löschen: Reste vermeiden** (`instances.rs`, `api::delete_server`)
  - `instances::remove` ignoriert Fehler von `remove_dir_all` (Windows-Sperre); ein neuer Server mit gleichem Namen
    übernimmt dann die alte Welt. Lösung: Fehler melden und in `create()` ids mit vorhandenem Ordner überspringen.
  - Eine Anfrage zwischen `server::remove` und dem Registry-Eintrag legt den Manager wieder an. Lösung: nach
    `instances::remove` noch einmal `server::remove`.
- [ ] **`restore()` meldet Fehler beim Löschen der alten Welt nicht** (`backup.rs`): `let _ = remove_path(&dst)` →
  `remove_path(&dst)?`. Das Sicherheits-Backup existiert, es fehlt nur die klare Fehlermeldung.
- [ ] **Kleine Frontend-Races** (`app.js`)
  - `route()`: nach `await switchServer(sid)` abbrechen, wenn `ui.sid` inzwischen anders ist (sonst falsche URL).
  - `scheduleReconnect()`: vor `connect()` prüfen, ob schon ein Socket offen ist (Ab-/Anmelden während der
    Wartezeit ergibt sonst zwei Sockets und doppelte Zeilen).
  - `headUrl()`: ein Fehlschlag gilt bis zum Neuladen. Nach einigen Minuten neu versuchen, nicht sofort:
    `status` kommt auch bei jeder Chatzeile.
- [ ] **Aufräumen**: `known` in `tasks::stats_loop`, `ui.ptab` und die ids `s-players-max` / `map-option` sind ungenutzt
  (`s-players-max` ist ein leeres `<span>`, bei `map-option` nur die id entfernen); `access::dashed` ist eine Kopie
  von `players::dashed`; `error::is_in_use` meldet unter Linux fehlende Schreibrechte als „Datei in Benutzung“
  (`PermissionDenied` nur mit `cfg!(windows)`).

Geprüft und verworfen: `spawn_blocking` für jede kleine Datei und in `require_auth` (Mikro- bis Millisekunden),
tokio-Features kürzen, Welt-Uploads ohne Neukomprimierung kopieren (die Prüfung von Format und CRC ginge verloren),
Skin-Logik von `players.rs` und `skins.rs` zusammenlegen (eine lädt sofort, die andere im Hintergrund).

## Eigene Datapacks

Quellen in `datapacks/` (Aufbau, Konventionen, Tests: [datapacks/README.md](datapacks/README.md)); Ideen und
Entscheidungen: [DEV_TODO_DASHBOARD.md](DEV_TODO_DASHBOARD.md) → „Datapack-Ideen“. Als Nächstes: das Event-Pack.

- [ ] Optional: Grab-Wegpunkt auf der Live-Map („Grab von <Name>“). Datapacks können keine Dateien schreiben →
  das Panel müsste eine Chat-/Log-Zeile erkennen (ähnlich `LOGIN_RE`) und `waypoints.rs` nutzen (Live-Map-Seite).
- [ ] Optional: zweite Bibliotheksquelle im Panel (`DATAPACK_SRC`, read-only gemountet), falls das Kopieren von
  `datapacks/` nach `data/datapacks/` nervt.
