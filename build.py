from pathlib import Path
import argparse, json, zipfile, hashlib, os, re
from collections import Counter

VERSION='1.21.11'
GROUPS={
'adventure': '''adventuring_time arbalistic avoid_vibration blowback brush_armadillo bullseye craft_decorated_pot_using_only_sherds crafters_crafting_crafters fall_from_world_height heart_transplanter hero_of_the_village honey_block_slide kill_a_mob kill_all_mobs kill_mob_near_sculk_catalyst lighten_up lightning_rod_with_villager_no_fire minecraft_trials_edition ol_betsy overoverkill play_jukebox_in_meadows read_power_of_chiseled_bookshelf revaulting root salvage_sherd shoot_arrow sleep_in_bed sniper_duel spear_many_mobs spyglass_at_dragon spyglass_at_ghast spyglass_at_parrot summon_iron_golem throw_trident totem_of_undying trade trade_at_world_height trim_with_all_exclusive_armor_patterns trim_with_any_armor_pattern two_birds_one_arrow under_lock_and_key use_lodestone very_very_frightening voluntary_exile walk_on_powder_snow_with_leather_boots who_needs_rockets whos_the_pillager_now''',
'end': '''dragon_breath dragon_egg elytra enter_end_gateway find_end_city kill_dragon levitate respawn_dragon root''',
'husbandry': '''allay_deliver_cake_to_note_block allay_deliver_item_to_player axolotl_in_a_bucket balanced_diet bred_all_animals breed_an_animal complete_catalogue feed_snifflet fishy_business froglights kill_axolotl_target leash_all_frog_variants make_a_sign_glow obtain_netherite_hoe obtain_sniffer_egg place_dried_ghast_in_water plant_any_sniffer_seed plant_seed remove_wolf_armor repair_wolf_armor ride_a_boat_with_a_goat root safely_harvest_honey silk_touch_nest tactical_fishing tadpole_in_a_bucket tame_an_animal wax_off wax_on whole_pack''',
'nether': '''all_effects all_potions brew_potion charge_respawn_anchor create_beacon create_full_beacon distract_piglin explore_nether fast_travel find_bastion find_fortress get_wither_skull loot_bastion netherite_armor obtain_ancient_debris obtain_blaze_rod obtain_crying_obsidian return_to_sender ride_strider ride_strider_in_overworld_lava root summon_wither uneasy_alliance''',
'story': '''cure_zombie_villager deflect_arrow enchant_item enter_the_end enter_the_nether follow_ender_eye form_obsidian iron_tools lava_bucket mine_diamond mine_stone obtain_armor root shiny_gear smelt_iron upgrade_tools'''}
GOALS=set('''adventure/revaulting adventure/spear_many_mobs adventure/summon_iron_golem adventure/totem_of_undying end/dragon_breath end/dragon_egg end/elytra end/respawn_dragon nether/create_full_beacon story/cure_zombie_villager'''.split())
CHALLENGES=set('''adventure/adventuring_time adventure/arbalistic adventure/blowback adventure/bullseye adventure/hero_of_the_village adventure/kill_all_mobs adventure/kill_mob_near_sculk_catalyst adventure/overoverkill adventure/sniper_duel adventure/trim_with_all_exclusive_armor_patterns adventure/two_birds_one_arrow end/levitate husbandry/balanced_diet husbandry/bred_all_animals husbandry/complete_catalogue husbandry/froglights husbandry/obtain_netherite_hoe husbandry/whole_pack nether/all_effects nether/all_potions nether/explore_nether nether/fast_travel nether/netherite_armor nether/return_to_sender nether/uneasy_alliance'''.split())
REWARDS={'task':5,'goal':50,'challenge':100}
# Radius, not diameter. Every vanilla advancement has its own difficulty rating.
TIERS={
1: "story/root story/mine_stone adventure/root husbandry/root husbandry/plant_seed adventure/sleep_in_bed",
3: "story/upgrade_tools story/lava_bucket adventure/kill_a_mob husbandry/fishy_business husbandry/tame_an_animal husbandry/breed_an_animal husbandry/make_a_sign_glow husbandry/wax_on husbandry/wax_off adventure/shoot_arrow adventure/brush_armadillo adventure/ol_betsy",
5: "story/smelt_iron story/iron_tools story/obtain_armor story/deflect_arrow story/form_obsidian adventure/lighten_up adventure/trade adventure/use_lodestone adventure/walk_on_powder_snow_with_leather_boots husbandry/tactical_fishing husbandry/tadpole_in_a_bucket husbandry/axolotl_in_a_bucket husbandry/safely_harvest_honey",
10: "story/mine_diamond adventure/avoid_vibration adventure/honey_block_slide adventure/salvage_sherd adventure/spyglass_at_parrot adventure/spyglass_at_ghast adventure/whos_the_pillager_now husbandry/ride_a_boat_with_a_goat husbandry/allay_deliver_item_to_player husbandry/repair_wolf_armor husbandry/remove_wolf_armor husbandry/place_dried_ghast_in_water nether/distract_piglin nether/obtain_crying_obsidian nether/ride_strider",
15: "story/enchant_item adventure/read_power_of_chiseled_bookshelf adventure/summon_iron_golem adventure/throw_trident adventure/trim_with_any_armor_pattern adventure/minecraft_trials_edition adventure/voluntary_exile husbandry/silk_touch_nest husbandry/allay_deliver_cake_to_note_block husbandry/plant_any_sniffer_seed husbandry/feed_snifflet husbandry/kill_axolotl_target nether/charge_respawn_anchor nether/obtain_ancient_debris nether/brew_potion",
25: "story/enter_the_nether nether/root nether/find_fortress nether/find_bastion nether/obtain_blaze_rod nether/loot_bastion adventure/crafters_crafting_crafters adventure/craft_decorated_pot_using_only_sherds adventure/under_lock_and_key adventure/heart_transplanter adventure/fall_from_world_height adventure/play_jukebox_in_meadows husbandry/obtain_sniffer_egg husbandry/leash_all_frog_variants adventure/trade_at_world_height",
50: "story/cure_zombie_villager story/shiny_gear story/follow_ender_eye story/enter_the_end end/root end/kill_dragon end/dragon_breath end/dragon_egg end/enter_end_gateway end/find_end_city end/elytra adventure/totem_of_undying adventure/lightning_rod_with_villager_no_fire adventure/very_very_frightening adventure/revaulting adventure/spear_many_mobs adventure/spyglass_at_dragon adventure/who_needs_rockets nether/get_wither_skull nether/summon_wither nether/create_beacon nether/ride_strider_in_overworld_lava",
75: "end/respawn_dragon end/levitate adventure/sniper_duel adventure/bullseye adventure/two_birds_one_arrow adventure/kill_mob_near_sculk_catalyst adventure/blowback husbandry/froglights nether/return_to_sender nether/netherite_armor husbandry/obtain_netherite_hoe",
100: "adventure/hero_of_the_village adventure/arbalistic adventure/overoverkill nether/create_full_beacon nether/uneasy_alliance nether/all_potions nether/explore_nether husbandry/whole_pack husbandry/complete_catalogue",
150: "adventure/kill_all_mobs husbandry/balanced_diet husbandry/bred_all_animals adventure/trim_with_all_exclusive_armor_patterns nether/fast_travel",
250: "adventure/adventuring_time nether/all_effects"
}
DIFFICULTY={key:amount for amount,keys in TIERS.items() for key in keys.split()}
assert len(DIFFICULTY)==sum(len(x.split()) for x in TIERS.values())

def fallback():
    return {f'{group}/{name}': {'frame':'goal' if f'{group}/{name}' in GOALS else 'challenge' if f'{group}/{name}' in CHALLENGES else 'task','title':{'translate':f'advancements.{group}.{name}.title'}} for group,names in GROUPS.items() for name in names.split()}

def from_jar(path):
    out={}
    with zipfile.ZipFile(path) as jar:
        for name in jar.namelist():
            m=re.fullmatch(r'data/minecraft/advancement/(.+)\.json',name)
            if not m or m[1].startswith('recipes/'): continue
            data=json.loads(jar.read(name)); display=data.get('display')
            if display and display.get('frame','task') in REWARDS:
                out[m[1]]={'frame':display.get('frame','task'),'title':display.get('title',{'text':m[1]})}
    if len(out)<100 or 'story/root' not in out: raise ValueError('Not a Minecraft 1.21.11 client JAR with advancement data')
    if set(out)!=set(fallback()): raise ValueError('Advancement IDs differ from 1.21.11. Select the exact client JAR.')
    return out

def js(o): return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def txt(t,c='white'): return {'text':t,'color':c}
def tell(t,c='white',target='@a'): return 'tellraw '+target+' '+js(txt(t,c))
def sc(n): return {'score':{'name':n,'objective':'ae'}}

def build(adv, dest, overrides=False):
    files={}
    def put(path,content): files[path]=content if isinstance(content,str) else json.dumps(content,ensure_ascii=False,indent=2)+'\n'
    def fn(name, lines): put('data/ae/function/'+name+'.mcfunction','\n'.join(lines)+'\n')
    put('pack.mcmeta',{'pack':{'min_format':[94,1],'max_format':[94,1],'description':{'text':'Achievement Expansion v2 | difficulty rewards + expeditions','color':'green'}}})
    for t in ('load','tick'): put(f'data/minecraft/tags/function/{t}.json',{'values':['ae:'+t]})
    fn('load',['scoreboard objectives add ae dummy','scoreboard players add #ready ae 0','scoreboard players add #count ae 0','scoreboard players add #radius ae 0','scoreboard players add #bonus ae 0','scoreboard players add #clock ae 0','scoreboard players add #nether_min ae 0','scoreboard players add #end_min ae 0','scoreboard players add #assist ae 0','scoreboard players set #two ae 2',f'scoreboard players set #total ae {len(adv)}','execute if score #ready ae matches 1 run function ae:apply'])
    fn('tick',['execute if score #ready ae matches 1 run function ae:clock'])
    fn('clock',['scoreboard players add #clock ae 1','execute if score #clock ae matches 20.. run function ae:scan'])
    # explicit new-world initialization, aligned to middle of a single block
    fn('start',[
        'execute if score #ready ae matches 1 run return run '+tell('Мир уже запущен. Прогресс сохранён.','yellow','@s'),
        'execute unless entity @s[type=minecraft:player] run return fail',
        'execute unless dimension minecraft:overworld run return run '+tell('Начни в обычном мире.','red','@s'),
        'execute at @s align xyz positioned ~0.5 ~ ~0.5 run function ae:setup/check'])
    checks=['execute unless block ~ ~-1 ~ minecraft:grass_block run return run '+tell('Встань на ровный блок травы под открытым небом.','red','@s')]
    for y in range(7): checks.append(f'execute unless block ~ ~{y} ~ minecraft:air run return run '+tell('Нужно 7 свободных блоков над землёй. Найди поляну.','red','@s'))
    checks+=['function ae:setup/init']
    fn('setup/check',checks)
    fn('setup/init',[
        'scoreboard players set #ready ae 1','scoreboard players set #radius ae 0','scoreboard players set #bonus ae 0','scoreboard players set #count ae 0','scoreboard players set #clock ae 0','scoreboard players set #nether_min ae 1','scoreboard players set #end_min ae 1','scoreboard players set #assist ae 1',
        'difficulty hard','gamerule minecraft:respawn_radius 0',
        'fill ~ ~ ~ ~ ~4 ~ minecraft:oak_log[axis=y]',
        'fill ~ ~-48 ~ ~ ~-4 ~ minecraft:stone',
        'fill ~ ~-15 ~ ~ ~-13 ~ minecraft:coal_ore',
        'fill ~ ~-21 ~ ~ ~-16 ~ minecraft:iron_ore',
        'fill ~ ~-45 ~ ~ ~-43 ~ minecraft:diamond_ore',
        # optional sapling for renewable wood, only if adjacent ground is suitable
        'setblock ~1 ~-1 ~ minecraft:dirt','setblock ~1 ~ ~ minecraft:oak_sapling',
        'setworldspawn ~ ~ ~','spawnpoint @s ~ ~ ~','tp @s ~ ~5 ~','worldborder center ~ ~',
        'execute in minecraft:the_nether align xz positioned ~0.5 ~ ~0.5 run worldborder center ~ ~',
        'execute in minecraft:the_end run worldborder center 0.5 0.5',
        'function ae:apply',
        tell('ACHIEVEMENT EXPANSION | Мир 1×1. Сруби древесину под ногами, сделай верстак.','green'),
        tell('Зелёная граница расширяется только за новые достижения.','gray') .replace('Зелёная граница','Граница')])
    # vanilla title translation in chat; generated selectors do not modify original advancements
    scan=['scoreboard players set #clock ae 0','scoreboard players set #changed ae 0']
    listing=[]
    for key,data in sorted(adv.items()):
        flag='#'+hashlib.sha256(key.encode()).hexdigest()[:16]
        frame=data['frame']; amount=DIFFICULTY.get(key,REWARDS[frame])
        if overrides and key in ['story/shiny_gear','end/kill_dragon']: amount=50
        listing.append({'id':'minecraft:'+key,'frame':frame,'radius_reward':amount})
        name='reward/'+key
        scan.append(f'execute unless score {flag} ae matches 1 if entity @a[advancements={{minecraft:{key}=true}}] run function ae:{name}')
        title=data['title']; title=title if isinstance(title,dict) else {'text':str(title)}
        reward=[f'scoreboard players set {flag} ae 1','scoreboard players add #count ae 1',f'scoreboard players add #radius ae {amount}','scoreboard players set #changed ae 1',
                'tellraw @a '+js([txt('▸ ','green'),title,txt(f'  +{amount} к радиусу','gold')]),
                'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.15']
        if key in ['story/form_obsidian','story/enter_the_nether','nether/root']:
            reward += ['execute unless score #nether_min ae matches 513.. run scoreboard players set #nether_min ae 513']
        if key in ['story/enter_the_nether','nether/root']:
            reward += ['scoreboard players set #nether_min ae 1025']
        if key in ['story/enter_the_nether','nether/root','story/follow_ender_eye','story/enter_the_end','end/root']:
            reward += ['execute unless score #end_min ae matches 301.. run scoreboard players set #end_min ae 301']
        if key=='end/kill_dragon': reward += ['scoreboard players set #end_min ae 3001']
        fn(name,reward)
    scan+=['execute if score #assist ae matches 1 run function ae:milestones','execute if score #changed ae matches 1 run function ae:apply',
           'execute if score #count ae = #total ae unless score #won ae matches 1 run function ae:win',
           'execute as @a at @s run function ae:hud']
    fn('scan',scan)
    fn('win',['scoreboard players set #won ae 1',tell('ПОБЕДА! Все ванильные достижения собраны!','gold'),'title @a title '+js(txt('ВСЕ ДОСТИЖЕНИЯ!','gold'))])
    fn('apply',[
        'scoreboard players operation #size ae = #radius ae','scoreboard players operation #size ae += #bonus ae','scoreboard players operation #size ae *= #two ae','scoreboard players add #size ae 1',
        'scoreboard players operation #nether_size ae = #size ae','scoreboard players operation #nether_size ae > #nether_min ae',
        'scoreboard players operation #end_size ae = #size ae','scoreboard players operation #end_size ae > #end_min ae',
        'execute store result storage ae:bounds overworld int 1 run scoreboard players get #size ae',
        'execute store result storage ae:bounds nether int 1 run scoreboard players get #nether_size ae',
        'execute store result storage ae:bounds end int 1 run scoreboard players get #end_size ae',
        'function ae:set_bounds with storage ae:bounds'])
    fn('set_bounds',['$execute in minecraft:overworld run worldborder set $(overworld)','$execute in minecraft:the_nether run worldborder set $(nether)','$execute in minecraft:the_end run worldborder set $(end)'])
    fn('hud',[
        'execute if dimension minecraft:overworld run title @s actionbar '+js([txt('Мир ','green'),sc('#size'),txt('×'),sc('#size'),txt('  |  Ачивки ','gold'),sc('#count'),txt('/'),sc('#total')]),
        'execute if dimension minecraft:the_nether run title @s actionbar '+js([txt('Незер ','red'),sc('#nether_size'),txt('×'),sc('#nether_size'),txt('  |  Ачивки ','gold'),sc('#count'),txt('/'),sc('#total')]),
        'execute if dimension minecraft:the_end run title @s actionbar '+js([txt('Энд ','light_purple'),sc('#end_size'),txt('×'),sc('#end_size'),txt('  |  Ачивки ','gold'),sc('#count'),txt('/'),sc('#total')])])
    fn('status',['tellraw @s '+js([txt('Достижения: ','gold'),sc('#count'),txt('/'),sc('#total'),txt(' | Радиус за достижения: '),sc('#radius'),txt(' | Доп. радиус: '),sc('#bonus')]),'tellraw @s '+js([txt('Overworld: '),sc('#size'),txt(' | Nether: '),sc('#nether_size'),txt(' | End: '),sc('#end_size')])])
    fn('enable_expeditions',['scoreboard players set #assist ae 1',tell('Экспедиции включены: бонусы за 10, 25, 50 и 80 достижений.','yellow')])
    fn('disable_expeditions',['scoreboard players set #assist ae 0',tell('Новые бонусы экспедиций отключены. Открытая земля сохранена.','yellow')])
    milestones=[]
    for threshold,bonus in [(10,80),(25,500),(50,4000),(80,8000)]:
        milestones.append(f'execute if score #count ae matches {threshold}.. unless score #milestone{threshold} ae matches 1 run function ae:expedition/{threshold}')
        fn(f'expedition/{threshold}',[f'scoreboard players set #milestone{threshold} ae 1',f'scoreboard players add #bonus ae {bonus}','scoreboard players set #changed ae 1',tell(f'ЭКСПЕДИЦИЯ | {threshold} достижений: +{bonus} к радиусу.','aqua')])
    fn('milestones',milestones)
    for name,bonus in [('rescue_small',8),('rescue',500)]:
        fn(name,['execute unless score #ready ae matches 1 run return fail',f'scoreboard players add #bonus ae {bonus}','function ae:apply',tell(f'Ручное расширение: +{bonus} к радиусу.','yellow')])
    fn('help',[tell('/function ae:start — начало на новой карте.','green','@s'),tell('/function ae:status — статистика.','white','@s'),tell('/function ae:enable_expeditions — дополнительные бонусы за прогресс.','white','@s'),tell('/function ae:rescue_small или ae:rescue — ручное спасение от тупика.','white','@s')])
    put('advancement_manifest.json',listing)
    readme=Path(__file__).with_name('README_RU.txt')
    if readme.exists(): put('README_RU.txt',readme.read_text(encoding='utf-8'))
    assert set(adv)==set(DIFFICULTY), (set(adv)-set(DIFFICULTY),set(DIFFICULTY)-set(adv))
    assert len(listing)==125 and len({x['id'] for x in listing})==len(listing)
    assert len({re.search(r'#([0-9a-f]{16})',x)[1] for x in scan if x.startswith('execute unless score #') and 'advancements=' in x})==len(listing)
    dest=Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for path,content in sorted(files.items()): z.writestr(path,content)
    print(f'{dest}: {len(listing)} advancements; {Counter(x["frame"] for x in listing)}; {len(files)} files')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Achievement Expansion data pack builder')
    parser.add_argument('--jar',type=Path,help='Exact Minecraft 1.21.11 client JAR (optional)')
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'AchievementExpansion-1.21.11.zip')
    parser.add_argument('--bonus-bosses',action='store_true',help='Reward 50 radius for dragon and diamond armor')
    args=parser.parse_args()
    build(from_jar(args.jar) if args.jar else fallback(),args.out,args.bonus_bosses)
