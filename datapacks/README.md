# Custom data packs

Sources of the server's own data packs (written for Minecraft 26.3, `min_format`/`max_format` 121).
The panel's library is `DATA_DIR/datapacks/` (`./data/datapacks/`, not versioned), so copy a pack
there after changing it; the panel then shows it as "update" in worlds that have an older copy.

```powershell
Copy-Item -Recurse -Force datapacks\harvest data\datapacks\   # PowerShell
```
```bash
rm -rf data/datapacks/harvest && cp -r datapacks/harvest data/datapacks/   # bash
```

The folder name is the pack's id in the world (`file/<folder>`): renaming it makes Minecraft treat it
as a new pack, so the display name lives in `pack.mcmeta` instead. Besides the usual `pack` section,
each `pack.mcmeta` has a `panel` section (`title`, `category`) that only the panel reads; it shows the
packs grouped by category with their `pack.png`.

| Folder | Name | Category | What it does |
|---|---|---|---|
| `harvest` | Erntehelfer | Komfort | Right-click a ripe crop (wheat, carrots, potatoes, beetroots, nether wart) with a hoe, within block reach: drops what breaking it with that hoe would (Fortune counts) and replants it with a seed from the inventory (off hand, then hotbar left to right, then inventory top left to bottom right; nothing taken in creative). Without a seed it is only harvested. Hold the button and sweep over the field; unripe crops do not block the view. Not in adventure mode. Before switching it off: `/function harvest:uninstall`. |
| `sit` | Sitzplätze | Bauen & Deko | Right-click a stair (bottom half) or bottom slab with an empty hand: sit down, facing away from the stair's backrest. Sneak to stand up. Needs room above. Hitting the seat with a fist steps aside for 2 s so stairs can still be broken by hand. Before switching it off: `/function sit:uninstall`. |
| `frames` | Unsichtbare Rahmen | Bauen & Deko | Sneak + right-click an item frame (or glow item frame) with a glass pane: it turns invisible (uses up one pane, not in creative; the frame keeps it: shown again → back to the player, emptied or broken → it drops); again → visible. The click's own rotation of the item is undone. An empty frame cannot be hidden (the pane comes back), and empty invisible frames become visible by themselves. The item sits 1/16 deeper in an invisible frame: that is how the Minecraft client draws it. `/function frames:uninstall` makes the loaded frames visible. |
| `deaths` | Todesbote | Spaß | On death, everybody gets a random funny line matching the cause (last damage within 10 s: fall, fire, lava, drowning, explosion, projectile, freezing, void, starving, cactus, zombies, players, warden, suffocation, elytra, magic, else a general one); the player who died gets the place (click = copy coordinates, `[TP]` = teleport command for operators). The vanilla death message stays. |
| `nightly` | Nachtbilanz | Spaß | At dawn (overworld clock leaves 13000–23000, also when the night is slept away) the chat shows who killed the most mobs, died most often and walked the farthest during the night (ties: all names; no message when nothing happened). Counters reset at dusk. `/trigger nachtbilanz` (or `/trigger lastnight`) shows the last report again plus the player's own values; the names are stored as text (`set_name` item modifier resolves the selector), so it works when those players are offline. Night is a `time_check` predicate on the 26.x `minecraft:overworld` clock. |
| `graves` | Grabsteine | Komfort | On death, the items that just dropped (age ≤ 3 ticks, within 8 blocks) go into a grave at the death point: a `marker` holding owner UUID + items, a stone (`block_display`), the player's head with skin (`fill_player_head`), a name sign (`text_display`) and an `interaction` entity. Right-click by the owner hands all items back (dropped at their feet, picked up at once; free armor slots get the matching piece again via `#minecraft:*_armor` tags, elytra if no chestplate — the drops do not remember their slots); others get "not your grave". Graves do not despawn. No items (keepInventory, lava, void) = no grave. Before switching it off: `/function graves:uninstall` (loaded graves drop their items). |
| `run` | Drachen-Run | Challenge | Timer for a run to the ender dragon, in the action bar. `/trigger run` opens a menu for every player: start, pause, continue, reset (only while paused or over). Announces split times (Nether, blaze rod, stronghold, End) and stops when the dragon dies. Option "first death ends the run". Counts game ticks (stops while nobody is online; a lagging server slows it). Before switching it off: `/function run:uninstall`, else the other challenge packs keep waiting for its timer. |
| `handicap` | Handicap | Challenge | Every 10 minutes each player gets one of 30 random handicaps (cannot jump, half as tall, water hurts, items swap places, …), at most 3 at once (the oldest goes); they survive death. `/trigger handicap` lists your own. Operators: `/function handicap:menu` (interval, maximum, same for everybody, roll now, remove all). Idea from the mod "Handicap" by FERSPI, own names and code. Before switching it off, with everybody online: `/function handicap:uninstall`. |
| `shared` | Geteiltes Leid | Challenge | When a player loses health, everybody else loses the same (past armor, not in creative); a deadly hit counts with its full damage. Healing is not shared. Before switching it off: `/function shared:uninstall`. |
| `restless` | Rastlos | Challenge | Standing on one block for 10 s hurts half a heart per second until you move on; ticking sound and flames from 7 s. Before switching it off: `/function restless:uninstall`. |
| `surprise` | Überraschungspaket | Challenge | Every 60 s each player gets a random survival item (no spawn eggs or operator items). Interval: `/scoreboard players set #seconds surprise.tmp 30`. Before switching it off: `/function surprise:uninstall`. |
| `onebag` | Ein Inventar für alle | Challenge | All survival players share one inventory (hotbar, armor and off hand included): what one picks up, uses or throws away counts for everybody; cursor and crafting grid stay private. At the start everything is merged, and what finds its slot taken drops at its owner's feet (never despawns). A death drops the items once and empties the bag for all. Stays shared while a run is paused; at the end one player keeps the items (named in the chat). Creative / spectator players are left out. Two players using the very same last item within one tick can still duplicate it (chest, placed block). Do not combine with `relay`. Before switching it off, with everybody online: `/function onebag:uninstall`. |
| `relay` | Staffellauf | Challenge | One player plays, the others watch as spectators; every 5 minutes the next one takes over with position, items, health, hunger, levels, effects, mount and respawn point. Starts with the timer of `run`, or without that pack with `/function relay:begin` (switching the pack on changes nothing yet). Own items and levels are put away at the start and come back at the end; the last runner also keeps the relay's. A runner who leaves has 15 s to return, then the next one goes on with a copy and the old one comes back as a watcher without items. Death does not end a turn. Ender chests stay personal. Operators: `/function relay:menu` (minutes per turn, next now, stop). Do not combine with `onebag`. Before switching it off: `/function relay:uninstall`; it asks you to wait while offline players still have to get something back. |
| `wheel` | Glücksrad | Challenge | Every 5 minutes a wheel spins for everybody and one of 23 events happens, never the same twice in a row: diamonds, golden feast, low gravity, creeper rain, anvils from above, everybody swaps places (also between dimensions), … Timed events last at most 60 s; their mobs vanish afterwards. No event damages blocks or takes items. Operators: `/function wheel:menu` (interval, spin now, every event as a button) or `/function wheel:event/<id>`. Before switching it off, with everybody online: `/function wheel:uninstall`. |
| `lives` | Zehn Leben | Challenge | The team shares 10 lives, shown in a bossbar; every death costs one. Ten hard tasks earn 1 or 2 new ones, each once per run for the whole team (conquer a bastion, win a raid, kill the wither, open an ominous vault, …). At zero the run is lost; without `run` operators can start again. Deaths and tasks count only while the timer of `run` is running. `/trigger lives` (or `/trigger leben`) lists lives and tasks. Operators: `/function lives:menu` (lives at the start, maximum, what tasks earn, reset). With `shared` one hit can cost several lives. Before switching it off: `/function lives:uninstall`. |

## Challenge packs

Each works alone and is then always on (`relay` needs its start command). Together with `run` they are only active while its timer runs:
`#phase` in the shared objective `run.state` (0 ready, 1 running, 2 paused, 3 over), read by each pack's
`active` function. `run` calls the function tags `#run:start` and `#run:stop`; a pack that must reset
something adds itself there (`data/run/tags/function/start.json`).

## Languages

Chat messages are English by default; each player can switch with `/trigger deutsch` and back with
`/trigger english`. The choice is the shared score `lang.de` (0 English, 1 German): every pack with
chat messages creates the same objectives and has the same small `lang` function, so it works with any
combination of packs switched on. Messages are sent twice, to `@a[scores={lang.de=0}]` and
`@a[scores={lang.de=1}]`. Use only characters the Minecraft font has (no emoji outside the basic
plane like 👣 or 🪦; ☠ ⚔ ☀ ☾ ⚰ ➜ are fine).

## Tools

- `tools/gen_deaths.py` writes `deaths/data/` (messages, damage-type tags, one hurt advancement per
  cause). Add or change lines in `CAUSES` / `OTHER` there, then run
  `python -I datapacks/tools/gen_deaths.py datapacks/deaths`.
- `tools/gen_handicap.py` writes the generated files of `handicap/` (first line says so). Add a handicap as
  a row in `HANDICAPS`, then run `python -I datapacks/tools/gen_handicap.py datapacks/handicap`.
- `tools/gen_surprise.py` writes the item list of `surprise/` from the server's registry report (see its
  docstring); run it again for a new Minecraft version.
- `tools/gen_onebag.py` writes the per-slot functions of `onebag/`:
  `python -I datapacks/tools/gen_onebag.py datapacks/onebag`.
- `tools/gen_wheel.py` writes the generated files of `wheel/` (events = rows in `EVENTS`):
  `python -I datapacks/tools/gen_wheel.py datapacks/wheel`.
- `tools/gen_lives.py` writes the tasks of `lives/` (rows in `TASKS`):
  `python -I datapacks/tools/gen_lives.py datapacks/lives`.
- `tools/gen_icons.py` draws every `pack.png` (16×16 pixel art, background colour = category). Run
  `python -I datapacks/tools/gen_icons.py` after changing a design.

## How the clicks are detected

`harvest`: vanilla fires no advancement trigger for a hoe on a crop (the interaction does nothing;
checked in the 26.3 bytecode: `item_used_on_block`, `default_block_use` and `any_block_use` all need a
consuming result). While a player looks at a crop with a hoe in the main hand, the hoe gets a
`consumable` component that never finishes (silent, no slowdown), so the right-click counts as using
the item (`using_item` trigger). Looking elsewhere removes it again, so shields, off-hand torches and
food keep working. Spawn protection is not checked.

`sit`: an empty hand on a stair fires no trigger either. While a player looks at a free seat with an
empty main hand, an invisible `interaction` entity covers its lower half; clicking it fires
`player_interacted_with_entity`. The seat is an `item_display` the player rides; it is removed when
nobody sits on it or the block is gone.

`frames`: the click rotates the item (or puts the pane into an empty frame) before the pack hears of
it, so the tick remembers the state of the frame a sneaking player with a pane aims at and the
`player_interacted_with_entity` reward restores it. A `marker` on the frame stands for the pane it holds.

## Testing

Test on a throwaway vanilla server, never on the live world: the panel image has Java 25, e.g.
`docker run --rm -i --network none -v <dir>:/srv -w /srv --entrypoint java minecraft-server-panel -jar server.jar nogui`
with `pause-when-empty-seconds=-1` and the commands piped in. A broken predicate or other registry file
stops the whole server from starting, so boot-test every change.
