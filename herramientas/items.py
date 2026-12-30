"""Genera los .yml de ExecutableItems de los objetos especiales."""
import os

os.makedirs('out/ei', exist_ok=True)


def grad(text, a, b):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    n = max(len(text) - 1, 1); out = ''
    for k, ch in enumerate(text):
        if ch == ' ':
            out += ' '; continue
        c = ''.join(f'{round(a[j] + (b[j] - a[j]) * k / n):02X}' for j in range(3))
        out += '§x' + ''.join('§' + d for d in c) + '§l' + ch
    return out


def act(n, option, cmds=None, ent=None, slots=(-1,), cd=0, extra=''):
    s = f"""  activator{n}:
    name: Activator name
    option: {option}
    usageModification: 0
    cancelEvent: false
    silenceOutput: true
    cooldownOptions:
      cooldown: {cd}
      isCooldownInTicks: false
      cooldownMsg: '&cEspera &e%time_M%m %time_S%s &cpara volver a usarlo.'
      displayCooldownMessage: {'true' if cd > 5 else 'false'}
      cancelEventIfInCooldown: false
    detailedSlots:
""" + ''.join(f'    - {x}\n' for x in slots)
    s += '    commands:' + (''.join(f"\n    - '{c}'" for c in cmds) if cmds else ' []') + '\n'
    if ent is not None:
        s += '    entityCommands:' + ''.join(f"\n    - '{c}'" for c in ent) + '\n'
    return s + extra


ORE = [('IRON_ORE', 'IRON_INGOT', '1|2'), ('DEEPSLATE_IRON_ORE', 'IRON_INGOT', '1|2'),
       ('GOLD_ORE', 'GOLD_INGOT', '1|2'), ('DEEPSLATE_GOLD_ORE', 'GOLD_INGOT', '1|2'),
       ('COPPER_ORE', 'COPPER_INGOT', '2|5'), ('DEEPSLATE_COPPER_ORE', 'COPPER_INGOT', '2|5'),
       ('ANCIENT_DEBRIS', 'NETHERITE_SCRAP', '1|1')]


def smelt():
    out = ''
    for k, (blk, ing, r) in enumerate(ORE, 1):
        out += act(k, 'PLAYER_BLOCK_BREAK', extra=f"""    desactiveDrops: true
    detailedBlocks:
      blocks:
      - {blk}
      cancelEventIfNotValid: false
      messageIfNotValid: ''
    blockCommands:
    - DROPITEM {ing} %rand:{r}%
""")
    return out


AROUND = 'AROUND distance:8 displayMsgIfNoPlayer:false throughBlocks:true safeDistance:0 {minecraft:effect give %around_target% minecraft:strength 30 0}'
# id, material, cmd, nombre, colores, lore de efecto, encantamientos, activadores, extra
ITEMS = [
    ('espada_escarcha', 'DIAMOND_SWORD', 7701, 'Espada de Escarcha', '#E8FBFF', '#4AA8D8',
     ['§bCongela: ralentiza a quien golpeas.'], [('Sharpness', 5), ('Unbreaking', 3)],
     act(1, 'PLAYER_HIT_ENTITY', ent=['minecraft:effect give %entity_uuid% minecraft:slowness 3 1'])
     + act(2, 'PLAYER_HIT_PLAYER', extra="    targetCommands:\n    - 'minecraft:effect give %target% minecraft:slowness 2 0'\n")),
    ('hacha_jarl', 'NETHERITE_AXE', 7702, 'Hacha del Jarl', '#C9A24A', '#B23A2A',
     ['§6Golpe del Jarl: +3 de daño a criaturas.'], [('Sharpness', 5), ('Unbreaking', 3)],
     act(1, 'PLAYER_HIT_ENTITY', ent=['DAMAGE 3'])),
    ('pico_brasa', 'NETHERITE_PICKAXE', 7704, 'Pico de Brasa', '#FFB12E', '#D8401F',
     ['§6Funde al picar: hierro, oro, cobre', '§6y escombros ancestrales.'], [('Efficiency', 5), ('Unbreaking', 3)],
     smelt()),
    ('daga_sombria', 'IRON_SWORD', 7705, 'Daga Sombría', '#B9A7D9', '#6B4FA3',
     ['§5Agáchate para volverte invisible', '§55 segundos (cada minuto).'], [('Sharpness', 4), ('Unbreaking', 3)],
     act(1, 'PLAYER_ENABLE_SNEAK', cmds=['minecraft:effect give %player% minecraft:invisibility 5 0 true'], cd=60)),
    ('cuerno_guerra', 'GOAT_HORN', 7706, 'Cuerno de Guerra', '#E8DCC2', '#8A2A1F',
     ['§cClic derecho: fuerza 30 s para ti', '§cy los jugadores cercanos (cada 5 min).'], [],
     act(1, 'PLAYER_RIGHT_CLICK', cmds=['minecraft:effect give %player% minecraft:strength 30 0', AROUND], cd=300)),
    ('amuleto_dragon', 'HEART_OF_THE_SEA', 7707, 'Amuleto del Dragón', '#FF5A3A', '#D8B24A',
     ['§cEn la mano izquierda: regeneración.'], [],
     act(1, 'LOOP', cmds=['minecraft:effect give %player% minecraft:regeneration 30 0 true'], slots=(40,),
         extra='    delay: 25\n    delayInTick: false\n')),
    ('escudo_runico', 'SHIELD', 7708, 'Escudo Rúnico', '#55E0FF', '#24425F',
     ['§bEn la mano izquierda: resistencia.'], [('Unbreaking', 3)],
     act(1, 'LOOP', cmds=['minecraft:effect give %player% minecraft:resistance 30 0 true'], slots=(40,),
         extra='    delay: 25\n    delayInTick: false\n')),
    ('abismo_casco', 'NETHERITE_HELMET', 7709, 'Yelmo del Abismo', '#FF2A2A', '#6B1E2A',
     ['§cVisión nocturna mientras lo llevas.'], [('Protection', 4), ('Unbreaking', 3)],
     act(1, 'PLAYER_EQUIP_THE_EI', cmds=['minecraft:effect give %player% minecraft:night_vision infinite 0 true'], slots=(39,))
     + act(2, 'PLAYER_UNEQUIP_THE_EI', cmds=['minecraft:effect clear %player% minecraft:night_vision'], slots=(-1,))
     + act(3, 'PLAYER_RESPAWN', cmds=['minecraft:effect give %player% minecraft:night_vision infinite 0 true'], slots=(39,)), 'HEAD'),
    ('abismo_pechera', 'NETHERITE_CHESTPLATE', 7710, 'Coraza del Abismo', '#FF2A2A', '#6B1E2A',
     ['§cResistente al fuego mientras la llevas.'], [('Protection', 4), ('Unbreaking', 3)],
     act(1, 'PLAYER_EQUIP_THE_EI', cmds=['minecraft:effect give %player% minecraft:fire_resistance infinite 0 true'], slots=(38,))
     + act(2, 'PLAYER_UNEQUIP_THE_EI', cmds=['minecraft:effect clear %player% minecraft:fire_resistance'], slots=(-1,))
     + act(3, 'PLAYER_RESPAWN', cmds=['minecraft:effect give %player% minecraft:fire_resistance infinite 0 true'], slots=(38,)), 'CHEST'),
    ('abismo_grebas', 'NETHERITE_LEGGINGS', 7711, 'Grebas del Abismo', '#FF2A2A', '#6B1E2A',
     [], [('Protection', 4), ('Unbreaking', 3)], '', 'LEGS'),
    ('abismo_botas', 'NETHERITE_BOOTS', 7712, 'Botas del Abismo', '#FF2A2A', '#6B1E2A',
     [], [('Protection', 4), ('Feather_falling', 4), ('Unbreaking', 3)], '', 'FEET'),
]

for it in ITEMS:
    i, mat, cmd, nombre, ca, cb, efecto, ench, acts = it[:9]
    slot = it[9] if len(it) > 9 else None
    lore = ['']
    if efecto:
        lore += efecto + ['']
    lore += ['§fÍtem obtenido en', '§atienda.farweb.es']
    y = f"name: {grad(nombre, ca, cb)}\nlore:\n" + ''.join(f"- '{l}'\n" for l in lore)
    y += f"material: {mat}\nunbreakable: true\nkeepDefaultAttributes: true\nignoreKeepDefaultAttributesFeature: false\n"
    y += f"customModelData: {cmd}\nconfig_5: true\nconfig_update: true\ndisableStack: true\n"
    y += 'enchantments:' + (''.join(f"\n  enchantment{k}:\n    enchantment: {e}\n    level: {l}" for k, (e, l) in enumerate(ench)) if ench else ' {}') + '\n'
    y += 'repairableFeatures:\n  enable: true\n  repairCost: 99999\n'
    if slot:
        y += f"equippableFeatures:\n  enable: true\n  slot: {slot}\n  enableSound: true\n  sound: ITEM.ARMOR.EQUIP_NETHERITE\n  model: farcraft:abismo\n  damageableOnHurt: false\n  dispensable: true\n  swappable: true\n  allowedEntities:\n  - PLAYER\n"
    y += 'activators:' + ('\n' + acts if acts else ' {}\n')
    open(f'out/ei/{i}.yml', 'w', encoding='utf-8').write(y)
print('ok', len(ITEMS))
