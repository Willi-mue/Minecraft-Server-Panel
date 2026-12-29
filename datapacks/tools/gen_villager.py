"""Writes data/ of the villager data pack (one more offer per trade level).

Run from the repo root: python -I datapacks/tools/gen_villager.py datapacks/villager data/jars/vanilla-26.3.jar
Every villager gets one random line of its profession and level from POOL:
  sell <count> <item> <price> [enchantment=level ... | potion=id | rocket=flight]  [| name of the item]
  buy  <count> <item> <emeralds the villager pays>
A price is a number of emeralds or up to two parts: 24+2xdiamond, 5xemerald_block+3 (only the first part gets discounts).
The jar is only read to check the offers: items and enchantments exist, vanilla villagers do not trade the same, and
nothing sold can be sold back (also crafted into something else) for as much as it costs.
"""
import io
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

POOL = {
    "farmer": [
        """
        sell 8 beetroot_seeds 1
        sell 6 sugar_cane 1
        sell 8 bone_meal 1
        sell 4 oak_sapling 1
        buy  32 wheat_seeds 1""",
        """
        sell 4 pumpkin_seeds 1
        sell 4 melon_seeds 1
        sell 8 cocoa_beans 2
        sell 2 composter 1
        sell 1 beetroot_soup 1
        buy  16 egg 1""",
        """
        sell 16 bamboo 1
        sell 8 cactus 1
        sell 8 glow_berries 2
        sell 3 honey_bottle 2
        buy  20 brown_mushroom 1
        buy  20 red_mushroom 1""",
        """
        sell 2 cherry_sapling 3
        sell 2 mangrove_propagule 3
        sell 2 pale_oak_sapling 4
        sell 2 flowering_azalea 2
        buy  10 honeycomb 1""",
        """
        sell 2 torchflower_seeds 6
        sell 2 pitcher_pod 6
        sell 1 golden_apple 10
        sell 6 nether_wart 3
        buy  16 chorus_fruit 1""",
    ],
    "fisherman": [
        """
        sell 16 seagrass 1
        sell 16 kelp 1
        sell 1 salmon_bucket 3
        buy  8 lily_pad 1""",
        """
        sell 8 sea_pickle 3
        sell 1 pufferfish_bucket 4
        sell 1 tropical_fish_bucket 4
        buy  5 glow_ink_sac 1""",
        """
        sell 16 prismarine 3
        sell 4 tube_coral_fan 3
        sell 1 axolotl_bucket 6
        buy  1 nautilus_shell 3""",
        """
        sell 16 prismarine_bricks 5
        sell 16 dark_prismarine 6
        sell 4 brain_coral_block 4
        sell 1 fishing_rod 10 lure=2 luck_of_the_sea=2 | Gute Angel""",
        """
        sell 1 fishing_rod 24+1xdiamond lure=3 luck_of_the_sea=3 unbreaking=3 | Meisterangel
        sell 1 fishing_rod 3xemerald_block+2xdiamond luck_of_the_sea=3 mending=1 | Ewige Angel
        sell 8 sea_lantern 8
        sell 2 sponge 8
        buy  12 prismarine_shard 1""",
    ],
    "shepherd": [
        """
        sell 16 white_concrete_powder 1
        sell 16 light_gray_concrete_powder 1
        sell 16 gray_concrete_powder 1
        sell 1 loom 2
        buy  24 poppy 1""",
        """
        sell 16 white_concrete 2
        sell 16 black_concrete 2
        sell 16 red_concrete 2
        sell 16 blue_concrete 2
        sell 16 green_concrete 2
        buy  16 cornflower 1""",
        """
        sell 16 white_stained_glass 3
        sell 16 light_blue_stained_glass 3
        sell 16 yellow_stained_glass 3
        sell 16 lime_stained_glass 3
        sell 16 pink_stained_glass 3
        buy  3 cobweb 1""",
        """
        sell 1 flower_banner_pattern 5
        sell 1 creeper_banner_pattern 10
        sell 1 name_tag 10
        buy  10 lily_of_the_valley 1""",
        """
        sell 1 skull_banner_pattern 14
        sell 1 cyan_harness 12
        sell 1 white_harness 12
        buy  1 wither_rose 4""",
    ],
    "fletcher": [
        """
        sell 2 target 2
        sell 16 ladder 1
        sell 16 oak_fence 2
        buy  10 gunpowder 1""",
        """
        sell 16 scaffolding 2
        sell 8 spectral_arrow 3
        sell 8 tipped_arrow 4 potion=slowness""",
        """
        sell 16 bamboo_mosaic 2
        sell 16 firework_rocket 4 rocket=2
        sell 8 tipped_arrow 5 potion=poison
        buy  1 phantom_membrane 2""",
        """
        sell 3 stripped_birch_log 1
        sell 3 stripped_cherry_log 2
        sell 1 bow 16 power=3 unbreaking=2 | Jagdbogen
        sell 8 tipped_arrow 5 potion=weakness""",
        """
        sell 3 stripped_mangrove_log 2
        sell 3 stripped_pale_oak_log 3
        sell 1 bow 3xemerald_block+2xdiamond power=4 infinity=1 unbreaking=3 | Meisterbogen
        sell 1 crossbow 28+1xdiamond quick_charge=3 piercing=3 unbreaking=3 | Meisterarmbrust
        buy  1 breeze_rod 2""",
    ],
    "librarian": [
        """
        sell 4 oak_shelf 2
        sell 4 white_candle 2
        sell 4 blue_candle 2
        buy  12 amethyst_shard 1""",
        """
        sell 2 chiseled_bookshelf 4
        sell 4 soul_lantern 3
        sell 4 dark_oak_shelf 2
        buy  16 glow_lichen 1""",
        """
        sell 1 lectern 5
        sell 2 redstone_lamp 4
        sell 4 cherry_shelf 3
        buy  16 lapis_lazuli 1""",
        """
        sell 8 tinted_glass 6
        sell 8 end_rod 8
        sell 4 pale_oak_shelf 4""",
        """
        sell 8 amethyst_block 8
        sell 4 copper_lantern 4
        sell 1 enchanting_table 12+2xdiamond
        buy  1 echo_shard 6""",
    ],
    "cartographer": [
        """
        sell 4 oak_sign 1
        sell 4 oak_hanging_sign 2
        sell 1 spyglass 4
        buy  8 dead_bush 1""",
        """
        sell 2 glow_item_frame 5
        sell 16 light_blue_stained_glass_pane 2
        sell 4 cherry_hanging_sign 2
        buy  24 vine 1""",
        """
        sell 16 white_stained_glass_pane 2
        sell 16 black_stained_glass_pane 2
        sell 1 cartography_table 2
        buy  1 goat_horn 4""",
        """
        sell 1 field_masoned_banner_pattern 8
        sell 1 bordure_indented_banner_pattern 8
        sell 1 lodestone 12""",
        """
        sell 1 flow_banner_pattern 20
        sell 1 guster_banner_pattern 20
        sell 1 recovery_compass 5xemerald_block+3xdiamond
        buy  1 disc_fragment_5 6""",
    ],
    "cleric": [
        """
        sell 8 soul_sand 2
        sell 16 soul_torch 1
        buy  10 spider_eye 1""",
        """
        sell 16 nether_bricks 2
        sell 8 soul_soil 2
        sell 1 potion 3 potion=night_vision
        buy  12 slime_ball 1""",
        """
        sell 16 red_nether_bricks 3
        sell 16 purple_stained_glass 3
        sell 1 potion 4 potion=swiftness
        buy  2 blaze_rod 1""",
        """
        sell 16 end_stone_bricks 5
        sell 16 purpur_block 5
        sell 1 potion 6 potion=regeneration
        buy  5 magma_cream 1""",
        """
        sell 1 brewing_stand 5
        sell 4 purple_candle 2
        sell 1 splash_potion 5 potion=strong_healing
        sell 2 dragon_breath 8
        buy  1 ghast_tear 4""",
    ],
    "butcher": [
        """
        sell 1 bone_block 1
        sell 1 smoker 3
        sell 4 cooked_rabbit 1
        buy  16 bone 1""",
        """
        sell 5 cooked_beef 1
        sell 6 cooked_mutton 1
        sell 16 dried_kelp 1""",
        """
        sell 4 barrel 3
        sell 1 soul_campfire 2
        sell 1 mushroom_stew 1""",
        """
        sell 1 iron_sword 14 looting=2 | Schlachtermesser
        sell 1 iron_axe 12 sharpness=3 | Hackbeil
        sell 1 skeleton_skull 10""",
        """
        sell 1 diamond_sword 4xemerald_block+2xdiamond looting=3 sharpness=3 | Meistermesser
        sell 1 zombie_head 10
        sell 1 creeper_head 12""",
    ],
    "leatherworker": [
        """
        sell 2 lead 2
        sell 1 bundle 2
        sell 1 cauldron 4""",
        """
        sell 1 armor_stand 2
        sell 2 decorated_pot 3
        sell 1 red_bundle 3
        buy  4 armadillo_scute 1""",
        """
        sell 1 copper_horse_armor 5
        sell 1 iron_horse_armor 7
        sell 16 resin_clump 4""",
        """
        sell 1 golden_horse_armor 9
        sell 16 resin_bricks 5
        sell 1 leather_boots 14 feather_falling=4 | Leisetreter""",
        """
        sell 1 diamond_horse_armor 14+3xdiamond
        sell 1 wolf_armor 8
        sell 8 chiseled_resin_bricks 5""",
    ],
    "mason": [
        """
        sell 16 stone_bricks 1
        sell 16 cracked_stone_bricks 1
        sell 16 mossy_cobblestone 2
        sell 16 mossy_stone_bricks 2
        sell 16 mud_bricks 1
        sell 16 smooth_stone 1
        buy  64 cobblestone 1""",
        """
        sell 16 calcite 2
        sell 16 tuff_bricks 2
        sell 16 polished_tuff 2
        sell 16 deepslate_bricks 2
        sell 16 smooth_sandstone 2
        sell 16 smooth_red_sandstone 2
        buy  32 gravel 1""",
        """
        sell 16 polished_blackstone_bricks 3
        sell 16 smooth_basalt 2
        sell 16 polished_sulfur 3
        sell 16 polished_deepslate 2
        sell 16 chiseled_tuff 3
        sell 16 deepslate_tiles 3""",
        """
        sell 16 cinnabar_bricks 4
        sell 16 polished_cinnabar 4
        sell 16 sulfur_bricks 4
        sell 8 quartz_bricks 5
        sell 16 chiseled_nether_bricks 3
        sell 16 chiseled_red_sandstone 3""",
        """
        sell 8 smooth_quartz 5
        sell 8 chiseled_quartz_block 5
        sell 16 chiseled_cinnabar 4
        sell 16 chiseled_sulfur 4
        sell 8 gilded_blackstone 6
        sell 8 crying_obsidian 8""",
    ],
    "armorer": [
        """
        sell 16 iron_bars 3
        sell 1 blast_furnace 5
        sell 1 copper_chestplate 3
        buy  16 copper_ingot 1""",
        """
        sell 16 copper_bars 3
        sell 8 iron_chain 4
        sell 1 iron_helmet 10 respiration=2 aqua_affinity=1 | Taucherhelm""",
        """
        sell 16 cut_copper 5
        sell 8 copper_chain 3
        sell 1 shield 12 unbreaking=3 | Fester Schild""",
        """
        sell 16 exposed_cut_copper 6
        sell 16 weathered_cut_copper 7
        sell 1 diamond_boots 24+2xdiamond feather_falling=4 protection=2 | Federstiefel""",
        """
        sell 16 oxidized_cut_copper 8
        sell 4 copper_bulb 6
        sell 1 diamond_chestplate 5xemerald_block+4xdiamond protection=4 unbreaking=3 | Meisterharnisch
        buy  1 netherite_scrap 16""",
    ],
    "toolsmith": [
        """
        sell 1 stonecutter 3
        sell 16 torch 1
        sell 1 bucket 3
        sell 1 copper_pickaxe 2""",
        """
        sell 16 rail 3
        sell 1 grindstone 3
        sell 1 hopper 5
        buy  32 redstone 1""",
        """
        sell 8 copper_grate 4
        sell 2 copper_door 3
        sell 8 powered_rail 6
        sell 1 iron_shovel 8 efficiency=3 | Flinke Schaufel""",
        """
        sell 4 copper_trapdoor 4
        sell 8 chiseled_copper 4
        sell 1 iron_pickaxe 16 silk_touch=1 efficiency=2 | Behutsame Spitzhacke""",
        """
        sell 8 oxidized_copper_grate 6
        sell 2 lightning_rod 4
        sell 1 diamond_pickaxe 5xemerald_block+1xnetherite_scrap efficiency=4 fortune=3 unbreaking=3 | Glücksspitzhacke
        sell 1 diamond_shovel 30+1xdiamond efficiency=4 silk_touch=1 unbreaking=3 | Meisterschaufel""",
    ],
    "weaponsmith": [
        """
        sell 16 cobbled_deepslate 1
        sell 16 blackstone 2
        sell 1 copper_sword 2
        sell 1 copper_spear 2""",
        """
        sell 16 basalt 2
        sell 1 iron_spear 4
        sell 1 iron_sword 8 knockback=2 | Stoßschwert""",
        """
        sell 16 polished_basalt 2
        sell 8 magma_block 3
        sell 1 iron_sword 14 fire_aspect=1 sharpness=2 | Flammenschwert""",
        """
        sell 16 chiseled_deepslate 3
        sell 8 obsidian 6
        sell 1 diamond_sword 20+2xdiamond sharpness=3 | Scharfes Schwert
        sell 1 diamond_spear 22+2xdiamond lunge=2 sharpness=2 | Sturmspeer""",
        """
        sell 16 chiseled_polished_blackstone 4
        sell 1 diamond_sword 5xemerald_block+1xnetherite_scrap sharpness=4 sweeping_edge=3 unbreaking=3 | Meisterschwert
        sell 1 diamond_axe 3xemerald_block+3xdiamond smite=5 unbreaking=3 | Untotenaxt
        buy  1 wither_skeleton_skull 32""",
    ],
}

XP = {"sell": [1, 5, 10, 15, 30], "buy": [2, 10, 20, 30, 30]}  # as vanilla, per level
PRICES = 2  # raise it after changing a "buy" line or a price of two parts: villagers with the offer get the new price
MARK = 0.0501  # price multiplier of our offers (vanilla: 0.05 / 0.2): tells them apart, see check.mcfunction


def price(text):
    """[{id, count}, ...] of a price."""
    parts = [part.split("x", 1) if "x" in part else (part, "emerald") for part in text.split("+")]
    assert 1 <= len(parts) <= 2 and all(1 <= int(n) <= 64 for n, _ in parts), text
    return [{"id": f"minecraft:{item}", "count": int(n)} for n, item in parts]


def offers():
    """(profession, level, kind, count, item, price, extras, name) of every line."""
    for prof, levels in POOL.items():
        assert len(levels) == 5, prof
        for level, text in enumerate(levels, 1):
            for line in text.strip().splitlines():
                line, _, name = line.partition("|")
                kind, count, item, emeralds, *extra = line.split()
                yield prof, level, kind, int(count), item, price(emeralds), dict(e.split("=") for e in extra), name.strip()


def recipe(level, kind, count, item, money, extra, name):
    goods = {"id": f"minecraft:{item}", "count": count}
    parts = {}
    if "potion" in extra:
        parts["minecraft:potion_contents"] = {"potion": "minecraft:" + extra["potion"]}
    elif "rocket" in extra:
        parts["minecraft:fireworks"] = {"flight_duration": int(extra["rocket"])}
    elif extra:
        parts["minecraft:enchantments"] = {"minecraft:" + k: int(v) for k, v in extra.items()}
    if name:
        parts["minecraft:custom_name"] = {"text": name, "italic": False}
    if parts:
        goods["components"] = parts
    want, sell = (money, goods) if kind == "sell" else ([goods], money[0])
    uses = 3 if name or len(want) == 2 or (kind == "buy" and sell["count"] >= 16) else 16 if kind == "buy" else 12
    return {**dict(zip(("buy", "buyB"), want)), "sell": sell, "maxUses": uses, "xp": XP[kind][level - 1], "rewardExp": True, "priceMultiplier": MARK}


def check(jar):
    outer = zipfile.ZipFile(jar)
    inner = next(n for n in outer.namelist() if n.startswith("META-INF/versions/") and n.endswith(".jar"))
    z = zipfile.ZipFile(io.BytesIO(outer.read(inner)))
    short = lambda s: s.split(":")[-1]

    def files(folder):
        start = f"data/minecraft/{folder}/"
        return {n[len(start):-5]: json.loads(z.read(n)) for n in z.namelist() if n.startswith(start) and n.endswith(".json")}

    items = set(re.findall(r'"(?:item|block)\.minecraft\.(\w+)"', z.read("assets/minecraft/lang/en_us.json").decode()))
    tags = {kind: files(f"tags/{kind}") for kind in ("item", "enchantment")}

    def members(ref, kind="item"):
        if isinstance(ref, list):
            return set().union(*(members(r, kind) for r in ref))
        ref = ref if isinstance(ref, str) else ref.get("id") or ref.get("item") or "#" + ref["tag"]
        return members(tags[kind][short(ref)]["values"], kind) if ref.startswith("#") else {short(ref)}

    enchantments = files("enchantment")
    crafts = []  # result, count, ingredients (each a set of items)
    for j in files("recipe").values():
        result = j.get("result")
        if not result or (isinstance(result, dict) and "id" not in result):
            continue
        if "pattern" in j:
            slots = [members(j["key"][c]) for c in "".join(j["pattern"]) if c != " "]
        else:
            slots = [members(i) for i in j.get("ingredients", [j["ingredient"]] if "ingredient" in j else [])]
        if slots:
            count = result.get("count", 1) if isinstance(result, dict) else 1
            crafts.append((short(result if isinstance(result, str) else result["id"]), count, slots))

    vanilla_sells, bought = set(), {}  # bought: item -> fewest per emerald
    for path, j in files("villager_trade").items():
        gives, wants = short(j["gives"]["id"]), j["wants"]
        if gives == "emerald":
            if "components" not in wants:
                per = wants.get("count", 1) / j["gives"].get("count", 1)
                bought[short(wants["id"])] = min(per, bought.get(short(wants["id"]), 999))
        elif not path.startswith("wandering_trader"):
            vanilla_sells.add(gives)
    vanilla_buys = set(bought)

    seen = set()
    for prof, level, kind, count, item, money, extra, name in offers():
        where = f"{prof} {level}: {item}"
        assert item in items, f"{where} does not exist"
        key = (item, *extra.items())
        assert key not in seen, f"{where} is listed twice"
        seen.add(key)
        assert 1 <= count <= 64 and all(short(part["id"]) in items for part in money), where
        if kind == "buy":
            assert item not in vanilla_buys, f"{where} is bought by vanilla villagers"
            assert [part["id"] for part in money] == ["minecraft:emerald"], where
            bought[item] = min(count / money[0]["count"], bought.get(item, 999))
        else:
            assert extra or item not in vanilla_sells, f"{where} is sold by vanilla villagers"
        if extra and "potion" not in extra and "rocket" not in extra:
            for e, lv in extra.items():
                assert int(lv) <= enchantments[e]["max_level"], f"{where}: {e}"
                assert item in members(enchantments[e]["supported_items"]), f"{where}: {e}"
                rivals = members(enchantments[e].get("exclusive_set", []), "enchantment") - {e}
                assert not rivals & set(extra), f"{where}: {e} excludes {rivals & set(extra)}"

    # Even at the lowest price (1 emerald) nothing may bring back an emerald or more by crafting it alone
    for prof, level, kind, count, item, *_ in offers():
        if kind != "sell":
            continue
        have, todo = {item: count}, [item]
        while todo:
            x = todo.pop()
            for result, n, slots in crafts:
                made = have[x] / len(slots) * n
                if all(x in s for s in slots) and made > have.get(result, 0) and result != item:
                    have[result] = made
                    todo.append(result)
        for x, n in have.items():
            assert n < bought.get(x, 999), f"{prof} {level}: {count} {item} make {n} {x}, bought at {bought[x]}"


def main(pack, jar):
    check(jar)
    data = pack / "data"
    shutil.rmtree(data, ignore_errors=True)

    def write(path, content):
        path = data / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    pool = {}
    for prof, level, *offer in offers():
        pool.setdefault(prof, {}).setdefault(f"l{level}", []).append(recipe(level, *offer))
    lines = [f"data modify storage villager:pool {prof} set value {json.dumps(levels, ensure_ascii=False)}"
             for prof, levels in pool.items()]
    write("villager/function/load.mcfunction", "\n".join([
        "# Generated by tools/gen_villager.py: the offers per profession and level",
        "scoreboard objectives add villager.tmp dummy",
        "schedule function villager:near 20t replace", *lines]) + "\n")
    write("villager/function/near.mcfunction", """\
schedule function villager:near 20t replace
execute at @a as @e[type=minecraft:villager, distance=..10] run function villager:check
""")
    write("villager/function/check.mcfunction", f"""\
# As a villager: every level it has needs one offer of ours. They carry the price multiplier {MARK} (vanilla: 0.05 / 0.2)
# as a mark, so the count stays right after a zombie infection and cure, and starts again with a new profession.
# No offers yet: vanilla draws its own at the first click, and only if there are none.
execute unless data entity @s Offers.Recipes[0] run return 0
execute unless entity @s[tag=villager.prices{PRICES}] run function villager:reprice
execute store result score #level villager.tmp run data get entity @s VillagerData.level
execute store result score #have villager.tmp if data entity @s Offers.Recipes[{{priceMultiplier: {MARK}f}}]
execute if score #have villager.tmp >= #level villager.tmp run return 0
scoreboard players add #have villager.tmp 1
data modify storage villager:tmp id set string entity @s VillagerData.profession 10
execute store result storage villager:tmp level int 1 run scoreboard players get #have villager.tmp
data remove storage villager:tmp list
function villager:pool with storage villager:tmp
# A profession of another data pack
execute unless data storage villager:tmp list[0] run return 0
# Rounded down: one less than the number of offers
execute store result storage villager:tmp max int 0.99999 run data get storage villager:tmp list
function villager:roll with storage villager:tmp
function villager:add with storage villager:tmp
function villager:check
""")
    lines = ["# As a villager, once: current prices for what it buys and for its best goods (offers drawn before a change)",
             f"tag @s add villager.prices{PRICES}",
             f"execute unless data entity @s Offers.Recipes[{{priceMultiplier: {MARK}f}}] run return 0",
             "data modify storage villager:tmp list set from entity @s Offers.Recipes"]
    for _, level, *offer in offers():
        new = recipe(level, *offer)
        if offer[0] == "buy":
            old = f'buy: {{id: "{new["buy"]["id"]}"}}'
        elif "buyB" in new:
            old = "sell: " + json.dumps({k: v for k, v in new["sell"].items() if k != "count"}, ensure_ascii=False)
        else:
            continue
        path = f"storage villager:tmp list[{{priceMultiplier: {MARK}f, {old}}}]"
        price_now = {k: new[k] for k in ("buy", "buyB", "sell", "maxUses") if k in new}
        # "if data": without a match, the path would add a broken offer
        lines.append(f"execute if data {path} run data modify {path} merge value {json.dumps(price_now, ensure_ascii=False)}")
    lines.append("data modify entity @s Offers.Recipes set from storage villager:tmp list")
    write("villager/function/reprice.mcfunction", "\n".join(lines) + "\n")
    write("villager/function/pool.mcfunction",
          "$data modify storage villager:tmp list set from storage villager:pool $(id).l$(level)\n")
    write("villager/function/roll.mcfunction",
          "$execute store result storage villager:tmp i int 1 run random value 0..$(max)\n")
    write("villager/function/add.mcfunction",
          "$data modify entity @s Offers.Recipes append from storage villager:tmp list[$(i)]\n")
    clear = "\n".join(f"data remove storage villager:pool {prof}" for prof in pool)
    write("villager/function/uninstall.mcfunction", f"""\
# Villagers keep the offers they have (plain vanilla items); nothing new is added
schedule clear villager:near
scoreboard objectives remove villager.tmp
{clear}
data remove storage villager:tmp list
data remove storage villager:tmp id
data remove storage villager:tmp level
data remove storage villager:tmp max
data remove storage villager:tmp i
tellraw @s "Dorfbewohner-Handel: entfernt, vorhandene Angebote bleiben. Du kannst das Pack jetzt ausschalten."
""")
    write("minecraft/tags/function/load.json", json.dumps({"values": ["villager:load"]}, indent=2) + "\n")
    print(sum(1 for _ in offers()), "offers")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
