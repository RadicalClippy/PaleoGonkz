# Builds the PaleoGonkz fix datapack + client fix resource pack. Usage: python -I build_pack.py <profile_dir> <vanilla_jar>
import zipfile, json, glob, os, re, sys, shutil
prof, vanilla = sys.argv[1], sys.argv[2]
mods = os.path.join(prof, 'mods')
out = os.path.join(prof, 'moonlight-global-datapacks', 'paleogonkz_fixes')
rp = os.path.join(prof, 'resourcepacks', 'PaleoGonkz Fixes')
shutil.rmtree(out, ignore_errors=True); shutil.rmtree(rp, ignore_errors=True)
def write(rel, obj, base=out):
    p = os.path.join(base, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, indent=2)
def jar(name): return zipfile.ZipFile(glob.glob(os.path.join(mods, name))[0])
write('pack.mcmeta', {'pack': {'pack_format': 15, 'description': 'PaleoGonkz 6 fixes: cutting recipes, vanilla stews, Kronosaurus + Collector\'s Caravan duplicates'}})

# 1. Cutting recipes: add the tag fallback Farmer's Delight 1.3.4's own recipes use.
TAG = {'axe_dig': 'minecraft:axes', 'axe_strip': 'minecraft:axes', 'pickaxe_dig': 'minecraft:pickaxes',
       'shovel_dig': 'minecraft:shovels', 'hoe_dig': 'minecraft:hoes', 'shears_dig': 'forge:shears', 'knife_dig': 'forge:tools/knives'}
# Broken = a lone tool_action object (FD 1.3.4 rejects it). FD's own jar is left alone.
fixed = 0
for j in glob.glob(os.path.join(mods, '*.jar')):
    if os.path.basename(j).startswith('FarmersDelight'): continue
    z = zipfile.ZipFile(j)
    for n in z.namelist():
        if not re.match(r'data/[^/]+/recipes/.+\.json$', n): continue
        try: r = json.loads(z.read(n))
        except Exception: continue
        if not isinstance(r, dict) or r.get('type') != 'farmersdelight:cutting': continue
        t = r.get('tool')
        if not (isinstance(t, dict) and t.get('type') == 'farmersdelight:tool_action'): continue
        r['tool'] = [t, {'tag': TAG[t['action']]}]
        write(n, r); fixed += 1
assert fixed == 302, fixed

# 2. Restore the four vanilla stew recipes Cultural Delights blanks out.
vz = zipfile.ZipFile(vanilla)
for r in ['beetroot_soup', 'mushroom_stew', 'rabbit_stew_from_brown_mushroom', 'rabbit_stew_from_red_mushroom']:
    n = f'data/minecraft/recipes/{r}.json'; write(n, json.loads(vz.read(n)))

# 3. Kronosaurus (Fossils and Archeology Refreshed): no DNA, no egg -> cannot be revived.
tz = jar('tanystropheus.jar'); krono = 0
for n in tz.namelist():
    if re.match(r'data/fossil/recipes/(analyzer|culture_vat)/.*kronosaurus.*\.json$', n):
        r = json.loads(tz.read(n)); write(n, {'type': r['type'], 'conditions': [{'type': 'forge:false'}]}); krono += 1
assert krono == 7, krono

# 4. Collector's Caravan: stop spawns of creatures other mods already add, and its mammoth DNA source.
DUPES = ['lionfishliving', 'piranhafish', 'trout_fish', 'lobster', 'tuna_fish', 'hermit_crab_ent',  # Hybrid Aquatic
         'bass_fish',                                                                             # Naturalist
         'stag_beetle_ent', 'ladybug_ent']                                                        # Critters and Companions
cz = jar('CollectorsCaravan-*.jar')
for e in DUPES:
    n = f'data/collectors_caravan/forge/biome_modifier/{e}_biome_modifier.json'
    assert n in cz.namelist(), n
    write(n, {'type': 'forge:none'})
n = 'data/collectors_caravan/loot_tables/blocks/bundleblock_permafrost.json'
lt = json.loads(cz.read(n)); before = len(lt['pools'])
lt['pools'] = [p for p in lt['pools'] if not any(e.get('name') == 'collectors_caravan:permafrosttissue' for e in p['entries'])]
assert len(lt["pools"]) == before - 1; perm_after = len(lt["pools"])
write(n, lt)
# 5. Collector's Caravan duplicate fish: out of its fishing loot, cooking recipes, catch tag and Fisherman advancement.
FISH = ['bass', 'lionfish', 'lobster', 'piranha', 'trout', 'tuna']
items = {f'collectors_caravan:{f}' for f in FISH}
n = 'data/collectors_caravan/loot_tables/gameplay/advanced_fishing.json'
lt = json.loads(cz.read(n)); e0 = lt['pools'][0]['entries']
lt['pools'][0]['entries'] = [e for e in e0 if e.get('name') not in items]
assert len(e0) - len(lt['pools'][0]['entries']) == 6
write(n, lt)
cooking = 0
for n in cz.namelist():
    if n.startswith('data/collectors_caravan/recipes/') and n.endswith('.json'):
        r = json.loads(cz.read(n))
        if r.get('type') in ('minecraft:smelting', 'minecraft:smoking', 'minecraft:campfire_cooking') and r['ingredient'].get('item') in items:
            write(n, {'type': r['type'], 'conditions': [{'type': 'forge:false'}]}); cooking += 1
assert cooking == 12, cooking
n = 'data/collectors_caravan/tags/items/fishing_catch.json'
tag = json.loads(cz.read(n)); tag['values'] = [v for v in tag['values'] if v not in items]; tag['replace'] = True
assert len(tag['values']) == 10
write(n, tag)
n = 'data/collectors_caravan/advancements/fisherman.json'
adv = json.loads(cz.read(n))
adv['criteria'] = {k: c for k, c in adv['criteria'].items() if not set(c['conditions']['items'][0]['items']) & items}
assert len(adv['criteria']) == 8, len(adv['criteria'])
write(n, adv)
# 6. Vanilla Refresh: your menu settings become the defaults for new worlds/servers.
# Its load function only fills settings a world doesn't have yet, so per-world changes still stick.
VR = {'mob_health': 0, 'death': 1, 'jukebox': 1, 'dragonelytra': 1, 'biome': 0,
      'healthsound': 0, 'firstjoin': 1, 'stoptime': 1, 'anim_water': 0}  # read from New World4, 2026-12-01
vz2 = jar('vanilla-refresh-*.jar'); n = 'data/vanilla_refresh/functions/other/default_settings.mcfunction'
fn = vz2.read(n).decode('utf-8'); done = set()
def sub(m):
    if m[1] not in VR: return m[0]
    done.add(m[1]); return m[0][:m.start(2) - m.start(0)] + str(VR[m[1]])
fn = re.sub(r'execute unless score (\S+) refresh_settings matches \S+ run scoreboard players set \1 refresh_settings (-?\d+)', sub, fn)
assert done == set(VR), set(VR) - done
p_ = os.path.join(out, n); os.makedirs(os.path.dirname(p_), exist_ok=True)
open(p_, 'wb').write(fn.encode('utf-8'))
print(f'vanilla_refresh_defaults_changed={len(done)}')
print(f'fish_cooking_disabled={cooking} fishing_entries_left={len(lt["pools"][0]["entries"])} fisherman_criteria={len(adv["criteria"])}')
print(f'cutting={fixed} stews=4 kronosaurus={krono} caravan_spawns={len(DUPES)} permafrost_pools={before}->{perm_after}')

# 7. Loot tables written for other Minecraft versions. 1.20.1 rejects the whole table, so it drops nothing.
def patch_text(jarname, n, old, new, count):
    s = jar(jarname).read(n).decode('utf-8'); assert s.count(old) == count, (n, s.count(old))
    write(n, json.loads(s.replace(old, new)))
patch_text('naturalist-*.jar', 'data/naturalist/loot_tables/entities/tortoise.json',
           '"minecraft:turtle_scute"', '"minecraft:scute"', 1)  # 1.20.5 name
for b in ['avocado_leaves', 'fruiting_avocado_leaves']:  # 1.19 condition name; the closing quote skips "alternatives"
    patch_text('culturaldelights-*.jar', f'data/culturaldelights/loot_tables/blocks/{b}.json',
               '"minecraft:alternative"', '"minecraft:any_of"', 3)
# Leftover tables for blocks this Cultural Delights version never registers (not in ModBlocks): empty them to stop the errors.
for b in ['avocado_bundle', 'avocado_leaf_carpet', 'exotic_roll_medley_block']:
    write(f'data/culturaldelights/loot_tables/blocks/{b}.json', {'type': 'minecraft:block', 'pools': []})
# Aether Villages Olympic Citadel supply chest: 1.20.5 set_components -> 1.20.1 set_nbt (Forge reads forge:id, vanilla the numeric Id).
EFFECT_ID = {'minecraft:jump_boost': 8, 'minecraft:nausea': 9, 'minecraft:regeneration': 10,
             'minecraft:resistance': 11, 'minecraft:absorption': 22, 'minecraft:luck': 26}
def components_to_nbt(c):
    pc = c['minecraft:potion_contents']
    effs = ','.join(f'{{Id:{EFFECT_ID[e["id"]]}b,"forge:id":"{e["id"]}",Amplifier:{e["amplifier"]}b,Duration:{e["duration"]}}}'
                    for e in pc['custom_effects'])
    name = {'text': c.get('minecraft:custom_name') or c['minecraft:item_name']}
    if 'minecraft:item_name' in c: name['italic'] = False  # item_name shows like a normal name, custom_name in italics
    tag = f'CustomPotionColor:{pc["custom_color"]},CustomPotionEffects:[{effs}],display:{{Name:\'{json.dumps(name)}\'}}'
    if 'potion' in pc: tag += f',Potion:"{pc["potion"]}"'
    return {'function': 'minecraft:set_nbt', 'tag': '{' + tag + '}'}
n = 'data/aether_villages/loot_tables/chests/olympic_citadel/olympic_citadel_supply.json'
lt = json.loads(jar('AetherVillages-*.jar').read(n)); potions = 0
for p in lt['pools']:
    for e in p['entries']:
        for i, f in enumerate(e.get('functions', [])):
            if f['function'] == 'minecraft:set_components': e['functions'][i] = components_to_nbt(f['components']); potions += 1
assert potions == 2 and 'components' not in json.dumps(lt), potions
write(n, lt)

# 8. Client asset fixes: a datapack can't carry assets, so these go in a resource pack (enabled in options.txt).
write('pack.mcmeta', {'pack': {'pack_format': 15, 'description': 'PaleoGonkz 6 client fixes: Postosuchus run animation, double Monster Cake'}}, rp)
n = 'assets/fossil/animations/entity/postosuchus.animation.json'
s = jar('fossil-forge-*.jar').read(n).decode('utf-8'); assert s.count('360/0.5+)') == 1
write(n, json.loads(s.replace('360/0.5+)', '360/0.5)')), rp)  # dangling "+" in upperBody run rotation
# Dungeons Delight ships the double monster cake blockstate but relies on Amendments generating its models,
# which fails (monster_cake's model uses one atlas texture). Same layout as Amendments' own vanilla_* models.
az = jar('amendments-*.jar'); D = 'dungeonsdelight:block/monster_cake'; A = 'amendments:block/dungeonsdelight/double_monster_cake'
for m in ['full'] + [f'slice{i}' for i in range(1, 7)]:
    assert f'assets/amendments/models/block/double_cake/{m}_template.json' in az.namelist(), m
    tex = {'side_up': f'{A}_side', 'top_up': f'{A}_top', 'bottom': f'{D}_bottom', 'top': f'{D}_top', 'particle': f'{D}_side', 'side': f'{D}_side'}
    if m != 'full': tex['inner'] = f'{A}_inner'
    write(f'assets/amendments/models/block/double_cake/dungeonsdelight/monster_{m}.json',
          {'parent': f'amendments:block/double_cake/{m}_template', 'textures': tex}, rp)
print(f'loot_fixed=tortoise,avocado_leaves x2,empty x3 citadel_potions={potions} rp=postosuchus,monster_cake x7')
