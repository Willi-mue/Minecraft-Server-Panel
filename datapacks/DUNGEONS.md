# Dungeons, Ruinen und Dörfer finden

Alle Befehle brauchen OP. In der Server-Konsole gehen sie ohne `/`, dort wird ab dem Welt-Spawn gesucht.

## Schnellstart

```
/gamemode spectator
/locate structure #structures:dungeon
```

Klick auf die grünen Koordinaten im Chat und drück Enter: Du wirst hinteleportiert. Als Zuschauer fliegst du
durch die Wände nach unten. Nachtsicht hilft: `/effect give @s minecraft:night_vision infinite 0 true`

## Dungeons nach Stufe suchen

| Stufe | Suchen | Rüstung |
|---|---|---|
| Irgendeine | `/locate structure #structures:dungeon` | |
| Einfach | `/locate structure #structures:dungeons_easy` | keine Pflicht, Leder und Steinschwert empfohlen |
| Normal | `/locate structure #structures:dungeons_normal` | **Pflicht:** Eisenrüstung |
| Schwer | `/locate structure #structures:dungeons_hard` | **Pflicht:** Diamantrüstung, am besten verzaubert |
| Hardcore | `/locate structure #structures:dungeons_hardcore` | **Pflicht:** Netheritrüstung, jedes Teil verzaubert |

Ein Teil darf fehlen, falls es im Kampf zerbricht. Bessere Rüstung gilt immer auch. Gold, Kupfer, Kettenrüstung, Schildkrötenpanzer und Elytren zählen nicht.

## Alle 14 Dungeons

| Dungeon | Suchen | Wo | Eingang |
|---|---|---|---|
| **Einfach** | | | |
| Kapelle | `/locate structure structures:dungeon_easy` | fast überall | Kapelle mit Friedhof |
| Alter Stollen | `/locate structure structures:dungeon_mine` | fast überall | Förderturm mit Gleisen |
| Räuberkeller | `/locate structure structures:dungeon_cellar` | fast überall | abgebranntes Haus mit Zelten |
| **Normal** | | | |
| Wüstengrab | `/locate structure structures:dungeon_tomb` | Wüste, Tafelberge | Stufenpyramide |
| Sumpftempel | `/locate structure structures:dungeon_bog` | Sumpf, Mangroven, Dschungel | Ruine mit Mangrovenbaum |
| Spinnennest | `/locate structure structures:dungeon_nest` | Wald, Taiga, Dschungel | riesiger hohler Baum |
| Sternwarte | `/locate structure structures:dungeon_copper` | fast überall | grüne Kupferkuppel mit Fernrohr |
| **Schwer** | | | |
| Schwarze Burg | `/locate structure structures:dungeon_hard` | fast überall | verbrannte schwarze Burg |
| Eisgruft | `/locate structure structures:dungeon_frost` | verschneite Gebiete | Schneekuppel mit Eiszacken |
| Blutkult | `/locate structure structures:dungeon_cult` | dunkler und blasser Wald, Taiga, Savanne | schwarze Steine um einen roten Altar |
| Vulkanschmiede | `/locate structure structures:dungeon_forge` | fast überall | kleiner Vulkan mit Lava |
| **Hardcore** (selten) | | | |
| Albtraum-Festung | `/locate structure structures:dungeon_nightmare` | fast überall | schwarze Fangzähne um ein Seelenfeuer |
| Leerenzitadelle | `/locate structure structures:dungeon_void` | fast überall | schwebender Ring und Endstein-Inseln |
| Abgrund | `/locate structure structures:dungeon_abyss` | fast überall | Riesenskelett auf Sculk |

## Sofort einen hinstellen (nur in einer Testwelt!)

Das baut den Dungeon genau dort, wo du stehst, und **überschreibt das Gelände**:

```
/place structure structures:dungeon_nightmare
/place structure structures:dungeon_nightmare_top
```

Der erste Befehl baut die Räume, der zweite das Gebäude mit dem Eingang. Beide an derselben Stelle ausführen, ohne dich zu bewegen.

Geht mit jedem Namen aus den Tabellen. Meldet der Befehl nicht geladene Chunks, stell die Sichtweite höher.

## So kommt man an den Schatz

1. Der Schatz liegt immer in einem Tresor. Jeder Spieler bekommt einmal Beute.
2. Den Schlüssel wirft der Prüfungs-Spawner in der Halle aus, sobald seine Welle besiegt ist. Jeder Mitkämpfer bekommt einen.
3. Hardcore hat drei Tresore im Thronsaal. Die Schlüssel gibt es im linken Flügel, im rechten Flügel und im Thronsaal selbst.

## Die Sets: eine Stufe rüstet für die nächste

Jeder Tresor (bei Hardcore der im Thronsaal) gibt zusätzlich sicher drei Teile: Helm oder Brustpanzer, Beinschutz oder
Stiefel, Klinge oder Bogen. Das gibt es in Vanilla nicht: mehr Haltbarkeit, Extra-Leben, hohe Verzauberungen und
eine schnellere Klinge. Alles hat Haltbarkeit III und Reparatur.

| Stufe | Set | Reicht für | Schutz | Volles Set | Klinge / Bogen |
|---|---|---|---|---|---|
| Einfach | der Grubenwacht (Eisen) | Normal | III | +2 Herzen | Schärfe III / Stärke III |
| Normal | der Runenwacht (Diamant) | Schwer | IV | +4 Herzen | Schärfe V / Stärke V |
| Schwer | der Schattenwacht (Netherit) | Hardcore | V | +4 Herzen | Schärfe VI / Stärke VI |
| Hardcore | der Albtraumwacht (Netherit) | | VI | +6 Herzen | Schärfe VII / Stärke VII |

## So ist das gesichert

- **Rüstungs-Fluch:** Wer ohne die Pflichtrüstung drin ist, verliert jede Sekunde ein halbes Herz (auch durch Rüstung), ist
  langsam und schwach. Der Fluch endet beim Hinausgehen. Ein fehlendes Teil ist erlaubt, erst ab zwei greift er.
- **Panzer:** Alle Räume und Gänge haben außen Grundgestein (Bedrock), im Überlebensmodus unzerstörbar.
  In älteren Dungeons ist es noch verstärkter Tiefenschiefer. Er wird im Umkreis von 20 Blöcken ersetzt, sobald jemand drin ist.
- **Langsames Graben:** Drinnen gilt Abbaulähmung. Eile gleicht das Angriffstempo wieder aus.
- **Truhen außerhalb der Tresore** enthalten nur Vorräte: keine Diamanten, kein Netherit, keine Diamantrüstung.
- **Monster** lassen ihre Ausrüstung nicht fallen.

Im Kreativ- und Zuschauermodus gibt es weder Fluch noch Abbaulähmung.

## Beute testen

Schlüssel holen: `/loot give @s loot structures:spawners/dungeon_key_mine`

Nur die Beute ansehen: `/loot give @s loot structures:chests/dungeon_vault_mine`

Statt `mine` geht jeder Name aus der Tabelle. Bei Hardcore gehört der Raum dazu:

| Dungeon | Namen | Das Besondere im letzten Tresor (eins davon sicher) |
|---|---|---|
| Albtraum-Festung | `nightmare_bone`, `nightmare_ember`, `nightmare_throne` | Albtraumklinge, Tiefenfresser, Panzer des Schlaflosen, Der letzte Traum, Schwingen der Nacht |
| Leerenzitadelle | `void_star`, `void_shade`, `void_throne` | Schwingen der Leere, Weltenspalter, Beinschienen der Leere, Ende aller Dinge |
| Abgrund | `abyss_tide`, `abyss_echo`, `abyss_throne` | Zorn der Tiefe, Herz des Abgrunds, Strömungsläufer, Ankerschlag |

## Ruinen und Dörfer

| Was | Befehl |
|---|---|
| Irgendeine Ruine | `/locate structure #structures:ruins` |
| Wachturm, Hof, Brunnen | `/locate structure structures:watchtower_oak`, `farmhouse_oak`, `well_oak` (auch `_spruce`, `_acacia`, `_sand`, `_moss`) |
| Irgendein Dorf | `/locate structure #minecraft:village` |
| Bestimmtes Dorf | `/locate structure minecraft:village_plains` (auch `desert`, `savanna`, `snowy`, `taiga`) |
| Einzelnes Dorfgebäude (Testwelt) | `/place template structures:village/plains/tavern` (auch `townhouse`, `townhouse_2`, `cottage`, `cottage_2`, `tavern_2`, `bakery`, `stable`, `greenhouse`, `apiary`, `windmill`, `bell_tower`, `market_hall`, `stall`, `garden`, `chicken_yard`) |

## Schöne Orte

| Was | Befehl |
|---|---|
| Irgendeiner | `/locate structure #places:places` |
| Riesenstatue | `/locate structure places:statue` |
| Hexengarten | `/locate structure places:witch_garden` |
| Jagdhütte | `/locate structure places:hunting_lodge` |
| Pilzhaus | `/locate structure places:mushroom_house` |
| Steinkreis | `/locate structure places:stone_circle` |
| Wüstenoase | `/locate structure places:oasis` |
| Heiße Quelle | `/locate structure places:hot_spring` |

## Gut zu wissen

- Die Räume liegen etwa 60 Blöcke unter dem Eingang (Hardcore 72) und sind von Gestein umgeben.
- Alles entsteht nur in **neu erzeugten Chunks**. Schon besuchte Gegenden ändern sich nicht.
- Pakete im Panel: `Dungeons`, `Ruinen`, `Schöne Orte`, `Schönere Dörfer`. Nach dem Ein- oder Ausschalten den **Server neu starten**.
- „Could not find“ heißt: im Suchumkreis gibt es das passende Biom nicht. Weiter weg noch einmal versuchen.
