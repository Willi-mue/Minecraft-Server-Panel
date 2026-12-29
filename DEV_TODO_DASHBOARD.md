# DEV TODO – Dashboard (Panel)

Punkte zum Panel (und zum Projekt allgemein), die Input/Entscheidungen vom Entwickler brauchen.
Code-Aufgaben: [TODO_DASHBOARD.md](TODO_DASHBOARD.md). Live-Map-Themen: [DEV_TODO_LIVEMAP.md](DEV_TODO_LIVEMAP.md).

## Bitte testen

- [ ] Datapack „Todesbote“ (`deaths`): auf verschiedene Arten sterben (Fallen, Lava, Ertrinken, Zombie,
  Creeper, Pfeil …) → alle sehen einen Spruch passend zur Ursache, du zusätzlich deinen Todesort; Koordinaten
  anklicken = kopiert, `[TP]` = Teleport-Befehl in der Chatzeile. Eigene Sprüche: `datapacks/tools/gen_deaths.py`.
- [ ] Datapack „Nachtbilanz“ (`nightly`): eine Nacht spielen → Bilanz bei Sonnenaufgang; verschlafene Nacht →
  Bilanz trotzdem; ruhige Nacht → keine Meldung; `/trigger nachtbilanz` zeigt die letzte Bilanz + eigene Werte.
- [ ] Sprachen: Standard Deutsch, `/trigger english` / `/trigger deutsch` — bei Todesbote, Nachtbilanz und
  Grabsteinen beide prüfen. Beim Betreten kommt ein englischer Hinweis zum Umstellen (anklickbar), nach dem
  Wechsel auf Englisch nicht mehr.
- [ ] Datapack „Nachtereignisse“ (`events`; lädt und läuft auf einem Testserver ohne Spieler, 2026-12-28): im Spiel `/function events:force/blood_moon`, `fog`, `double_xp`,
  `golden_harvest` → Titel, Bossbar, Mobs, doppelte Beute; Bett überspringt schlechte Nächte nicht; danach
  `/function events:admin/stop` → alles wieder normal.
  Neu: Server nach dem Einschalten einmal neu starten, dann wird der Himmel beim Blutmond rot; dazu
  `events:force/fishing` (5 min bessere Beute, in offenem Wasser) und `force/shooting_stars` (Sterne sichtbar, Beute leuchtet).
- [ ] Datapack „Seltene Händlerware“ (`trader`): Server neu starten, einen neuen wandernden Händler anklicken → 2 seltene
  Blöcke + 1 Mob-Kopf zusätzlich, Kauf klappt.
- [ ] Datapack „Dorfbewohner-Handel“ (`villager`): Dorfbewohner mit Beruf anklicken, Fenster schließen, neu öffnen → drittes
  Angebot; bis Stufe 5 hochhandeln → pro Stufe eins mehr. Etwas kaufen und etwas verkaufen; passen die Preise, vor allem
  bei Meisterwaffen und Angeln? Ändern: Zeilen in `POOL` in `datapacks/tools/gen_villager.py`.
- [ ] Datapack „Mob-Jagd“ (`hunt`): Ziel-Mob töten → 1 Punkt in der Liste rechts, Elite-Mob 5; `/trigger jagd_aus` /
  `jagd_an`; am Rundenende Krone auf dem Kopf, die alte verschwindet beim Vorbesitzer; Rubrik in der Ruhmeshalle der Karte.
- [ ] Datapack „Elite-Mobs“ (`elite`): neben einem Monster `/function elite:force` → Name, Bossbar im Kampf, gute
  Beute, Siegmeldung im Chat; mit Zombie, Skelett, Creeper und Spinne prüfen, ob die Stärke passt.
- [ ] Datapack „Verfluchte Truhen“ (`cursed`): `/function cursed:admin/next`, dann eine ungeöffnete Struktur-Truhe im
  Überlebensmodus öffnen → Meldung, 1 s später 3–5 passende Mobs, 4 Bonus-Items in der Truhe; auch mit einer Lore
  in einer Mine. Dieselbe Truhe noch einmal öffnen → nichts.
- [ ] Datapack „Wachsende Grenze“ (`border`, braucht `run`): nur in einer neuen Welt, alle werden an eine Festung
  gebracht. Run starten → 16 Blöcke Breite, jedes Advancement +16; Portale am Rand, Zusammenspiel mit `relay`,
  `onebag` und `wheel`, Ende durch Drachensieg.
- [ ] Datapack „Ruinen & Dungeons“ (`structures`): nur in neu erzeugten Chunks, Server nach dem Einschalten neu starten.
  `/locate structure structures:dungeon_easy` und `dungeon_hard` → Schwierigkeit, Spawner, Pfeil- und TNT-Falle, Wert der
  Beute; neue Dorfhäuser.
- [ ] Datapack „Baumfäller“ (`timber`; mit Bot auf Testserver geprüft, 2026-12-28): schleichen + Stamm mit der Axt
  abbauen → ganzer Baum fällt, Stämme liegen unten, Laub verschwindet; ohne Schleichen nur ein Block. Baum mit
  angebauten Brettern → bleibt stehen, Hinweis über der Hotbar. Im Spiel ansehen: Ton, Laubzerfall, Pappel, dichter Wald.
- [ ] Datapack „XP-Flaschen“ (`xpbottle`): mit Glasflasche schleichen + Rechtsklick auf einen Zaubertisch → alle XP in
  der Flasche, Menge steht in der Beschreibung; austrinken (auch ein anderer Spieler) → genau diese XP zurück, leere
  Flasche bleibt. Aussehen, Ton und Klickgefühl prüfen; ohne Schleichen öffnet sich der Zaubertisch normal, Wasser
  abfüllen geht weiter.
- [ ] Datapack „Doppeltüren“ (`doubledoor`): Doppeltür aus Holz und aus Kupfer anklicken → beide Flügel gehen auf und
  zu; mit leerer Hand schleichen + klicken → nur ein Flügel; Eisentüren und ein Flügel mit Redstone-Signal bleiben, wie sie sind.
- [ ] Datapack „Bauzauberstab“ (`wand`): aus Smaragd + 2 Stöcken (schräg) herstellen; oben auf eine Mauer klicken → eine
  Reihe höher, auf die Kante eines Bodens → eine Reihe länger, Blöcke gehen aus dem Inventar ab. Treppen, Stufen und
  Stämme behalten ihre Richtung; schnelles Klicken, Aussehen und Ton prüfen.
- [ ] Datapack „Abrisshammer“ (`hammer`; mit Bot auf Testserver geprüft, 2026-12-28): aus 5 Eisenbarren oder Diamanten +
  2 Stöcken herstellen; Stein abbauen → 3×3 in der getroffenen Ebene, beim Schleichen nur einer; Truhen und Öfen bleiben
  stehen. Ansehen: Aussehen in der Hand, Ton und Partikel bei 9 Blöcken; Netherit-Aufwertung, Zaubertisch und Amboss.
- [ ] Datapack „Futtertrog“ (`trough`; mit Bot auf Testserver geprüft, 2026-12-28): Fass im Amboss in „Futtertrog“ umbenennen,
  aufstellen → Hinweis über der Hotbar; Weizen hinein, zwei Kühe daneben → Herzen, 2 Weizen weg, Kalb. Ab 16 Kühen
  ist Schluss; Kuh mit Namensschild bekommt nichts. Trichter zum Nachfüllen, Ton und Aussehen prüfen.
- [ ] Datapack „Regentonne“ (`rainbarrel`; mit Bot auf Testserver geprüft, 2026-12-28): Kessel ins Freie neben ein Feld
  stellen, `/weather rain` → jede Minute eine Stufe mehr, mit Dach nicht; mit Wasser darin bleibt Ackerboden bis 4 Blöcke
  daneben feucht. Alten Kessel einmal mit Eimer benutzen → zählt auch. Ton und Spritzer ansehen.
- [ ] Datapack „Baumschule“ (`nursery`; mit Bot auf Testserver geprüft, 2026-12-28): aus 3 Setzlingen über Knochenmehl,
  Komposter, Knochenmehl herstellen und hinstellen → sieht aus wie ein Kübel mit Setzling. Setzlinge daneben werfen und
  weggehen → nach 5 s gepflanzt; Baum mit `timber` fällen → Setzlinge pflanzen sich nach. Abbauen → Baumschule zurück.
  Aussehen und Ton prüfen, dazu eine Wiese mit viel Gras: Wird dort genug gepflanzt?
- [ ] Datapack „Vogelscheuche“ (`scarecrow`; mit Bot auf Testserver geprüft, 2026-12-28): Rüstungsständer mit geschnitztem
  Kürbis ans Feld stellen → Partikel und Ton; auf dem Feld springen → Pflanzen und Ackerboden bleiben. Kürbis abnehmen →
  wieder zertrampelbar. Ansehen: Stört es, dass der Boden beim Springen kurz wie ein Trampelpfad aussieht? Auch zu Pferd testen.
- [ ] Datapack „Drehschlüssel“ (`wrench`): aus 2 Kupferbarren + 2 Stöcken herstellen; Treppe, Stufe, Stamm, Ofen, Trichter
  und Truhe mit Inhalt anklicken → dreht sich weiter, kein Fenster geht auf, Inhalt bleibt; schleichen + Treppe → steht auf
  dem Kopf. Treppe mit Fackel dran und Doppeltruhe → bleiben, Hinweis über der Hotbar. Aussehen, Ton und Klickgefühl prüfen.
- [ ] Datapack „Maßband“ (`tape`; mit Bot auf Testserver geprüft, 2026-12-28): aus Eisenbarren + Faden + gelbem Farbstoff
  herstellen; zwei Blöcke anklicken → Maße, Abstand und Blockzahl im Chat, gelber Rahmen für 10 s; Schleichen + Rechtsklick
  löscht. Truhe oder Tür anklicken → bleibt zu und zählt als Ecke. Rahmen, Ton und Klickgefühl ansehen.
- [ ] Datapack „Server-Aufträge“ (`orders`; mit Bots auf Testserver geprüft, 2026-12-28): Fass im Amboss in „Auftrag“ umbenennen,
  aufstellen, öffnen, passende Items hineinlegen → verschwinden, Stand über der Hotbar; `/trigger auftrag` → Ziel, Tage,
  Helfer. `/function orders:admin/finish` → Titel und Belohnung. Passen Mengen und Belohnung? Ändern: `load.mcfunction`
  (`each` = pro Spieler) und `reward.mcfunction`. Mit `run` zusammen prüfen: während des Runs keine Meldungen.
- [ ] Server-Advancements (84, Tab „Unser Server“; Pack `advancements` und in den anderen Packs): Tab ansehen (Anordnung,
  Icons, Texte). Automatisch nicht getestet, bitte einmal im Spiel: Mob-Kopf beim fahrenden Händler kaufen, mit einem
  Dorfbewohner handeln, in einem verlassenen Lager schlafen, Dörfer / Bauwerke / Ruinen besuchen, 100 Fische angeln.
- [ ] Feuerwerk: ein Advancement und eine Challenge holen → Rakete(n) über dir, kein Schaden, keine Fehler in der Konsole.
- [ ] Panel: Datapacks mit Bild, Namen und Kategorien — braucht den neu gebauten Container
  (`docker compose up -d --build`).

## Datapack-Ideen (besprechen)

Umgesetzt wird erst, was hier geklärt ist. Die Reihenfolge der Packs ist egal
(Entscheidung 2026-12-28).

- [ ] Weitere Challenge-Packs — nur Ideen, vorerst nicht auf der Bauliste (2026-12-28):
  - Block-Zufall: jeder Block droppt etwas anderes, pro Welt fest (≈ 1000 erzeugte Loot-Tables).
  - Jäger gegen Läufer: Jäger bekommen einen Kompass auf den Läufer, `run` stoppt die Zeit.
  - Item-Bingo: 9 Zufallsitems, wer zuerst eine Reihe hat, gewinnt.
  - Verkettet: Wer sich mehr als 20 Blöcke vom Team entfernt, verliert Leben.
  - Mob-Verstärkung: jede Stunde im Run werden Monster stärker und schneller.
- [ ] Server-Events: Event-Pack (`events`) erweitern — Entscheidungen 2026-11-13:
  - ~jede 5. Nacht ein Event (Zufall ~20 %), halb gut/halb schlecht, ab 1 Spieler online; bei schlechten
    Nacht-Events ist Schlafen gesperrt, positive darf man verschlafen. Nie zwei gleichzeitig; Ankündigung per
    Titel + Bossbar; Admin-Befehl zum Erzwingen/Abschalten.
  - Später: Hühner-Regen, Elite-Mob-Nacht, verfluchte Woche, Meteoriteneinschlag.
- [ ] Weitere Ideen sammeln.
