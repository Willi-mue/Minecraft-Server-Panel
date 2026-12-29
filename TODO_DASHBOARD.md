# TODO – Dashboard (Panel)

Code-Aufgaben für das Panel. Entscheidungen/Infos vom Entwickler: [DEV_TODO_DASHBOARD.md](DEV_TODO_DASHBOARD.md).
Die Live-Map hat eigene Listen: [TODO_LIVEMAP.md](TODO_LIVEMAP.md), [DEV_TODO_LIVEMAP.md](DEV_TODO_LIVEMAP.md).

**Zuständigkeit** (damit zwei Claudes parallel arbeiten können): `panel/` außer `panel/src/livemap.rs`,
`mapserver.rs`, `leaderboard.rs`, `waypoints.rs`; `app/static/` außer `app/static/map/`; außerdem
`docker/` und `datapacks/`. `mapgen/` nicht anfassen. Gemeinsam genutzte Dateien (`panel/src/main.rs`, `api.rs`,
`server.rs`, `config.rs`, `tasks.rs`, `Dockerfile`, `docker-compose*.yml`, `README.md`, `CLAUDE.md`) nur
gezielt und klein ändern und direkt vorher neu lesen – dort arbeitet evtl. gleichzeitig die Live-Map-Seite.

## Offen

Zurzeit nichts.

Geprüft und verworfen: `spawn_blocking` für jede kleine Datei und in `require_auth` (Mikro- bis Millisekunden),
tokio-Features kürzen, Welt-Uploads ohne Neukomprimierung kopieren (die Prüfung von Format und CRC ginge verloren),
Skin-Logik von `players.rs` und `skins.rs` zusammenlegen (eine lädt sofort, die andere im Hintergrund).

## Eigene Datapacks

Quellen in `datapacks/` (Aufbau, Konventionen, Tests: [datapacks/README.md](datapacks/README.md)); Ideen und
Entscheidungen: [DEV_TODO_DASHBOARD.md](DEV_TODO_DASHBOARD.md) → „Datapack-Ideen“.
