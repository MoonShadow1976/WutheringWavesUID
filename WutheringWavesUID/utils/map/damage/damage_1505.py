# 守岸人
from ...api.model import RoleDetailData
from ...ascension.char import WavesCharResult, get_char_detail
from ...damage.damage import DamageAttribute
from ...damage.utils import (
    cast_healing,
    cast_liberation,
    cast_skill,
    cast_variation,
    heal_bonus,
    liberation_damage,
    skill_damage_calc,
)
from .damage import echo_damage, phase_damage, weapon_damage


def calc_damage_1(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    damage_func = [cast_skill, cast_healing]
    attr.set_char_damage(heal_bonus)
    attr.set_char_template("temp_life")

    role_name = role.role.roleName
    role_id = role.role.roleId
    role_level = role.role.level
    role_breach = role.role.breach
    char_result: WavesCharResult = get_char_detail(role_id, role_level, role_breach)

    # 技能等级
    skillLevel = role.get_skill_level("共鸣技能")
    # 技能倍率
    skill_multi = skill_damage_calc(char_result.skillTrees, "2", "2", skillLevel)
    attr.set_teammate_buff()
    title = "混沌理论"
    msg = f"技能倍率{skill_multi}"
    attr.add_healing_skill_multi(skill_multi, title, msg)

    # 设置角色等级
    attr.set_character_level(role_level)

    echo_damage(attr, isGroup)

    attr.set_phantom_dmg_bonus(needShuxing=False)

    chain_num = role.get_chain_num()
    if chain_num >= 4:
        title = f"{role_name}-四链"
        msg = "施放共鸣技能混沌理论时，治疗效果加成提升70%。"
        attr.add_dmg_bonus(0.7, title, msg)

    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    healing_bonus = attr.calculate_healing(attr.effect_life)

    crit_damage = f"{healing_bonus:,.0f}"
    return None, crit_damage


def calc_damage_2(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    damage_func = [cast_skill]
    attr.set_char_damage(heal_bonus)
    attr.set_char_template("temp_life")

    role_name = role.role.roleName
    role_id = role.role.roleId
    role_level = role.role.level
    role_breach = role.role.breach
    char_result: WavesCharResult = get_char_detail(role_id, role_level, role_breach)

    # 技能等级
    skillLevel = role.get_skill_level("共鸣解放")
    # 技能倍率
    skill_multi = skill_damage_calc(char_result.skillTrees, "3", "1", skillLevel)
    attr.set_teammate_buff()
    title = "终末回环"
    msg = f"技能倍率{skill_multi}"
    attr.add_healing_skill_multi(skill_multi, title, msg)

    # 设置角色等级
    attr.set_character_level(role_level)

    echo_damage(attr, isGroup)

    attr.set_phantom_dmg_bonus(needShuxing=False)

    chain_num = role.get_chain_num()
    if chain_num >= 4:
        title = f"{role_name}-四链"
        msg = "施放共鸣技能混沌理论时，治疗效果加成提升70%。"
        attr.add_dmg_bonus(0.7, title, msg)

    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    healing_bonus = attr.calculate_healing(attr.effect_life)

    crit_damage = f"{healing_bonus:,.0f}"
    return None, crit_damage


def calc_damage_3(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = True) -> tuple[str, str]:
    attr.set_char_damage(liberation_damage)
    attr.set_char_template("temp_life")

    role_name = role.role.roleName
    role_id = role.role.roleId
    role_level = role.role.level
    role_breach = role.role.breach
    char_result: WavesCharResult = get_char_detail(role_id, role_level, role_breach)

    # 技能等级
    skillLevel = role.get_skill_level("变奏技能")
    # 技能倍率
    skill_multi = skill_damage_calc(char_result.skillTrees, "6", "2", skillLevel)
    attr.set_teammate_buff()
    title = "洞悉伤害"
    msg = f"技能倍率{skill_multi}"
    attr.add_skill_multi(skill_multi, title, msg)

    damage_func = [cast_variation, cast_liberation, cast_healing]
    phase_damage(attr, role, damage_func, isGroup)

    # 设置角色等级
    attr.set_character_level(role_level)

    echo_damage(attr, isGroup)

    title = "守岸人-共鸣解放-深潜星域"
    value = min(0.0001 * (attr.energy_regen * 1000 // 2), 0.125)
    msg = f"每0.2%共鸣效率提升0.01%暴击,上限12.5%,当前{value * 100:.2f}%"
    attr.add_crit_rate(value, title, msg)

    title = "守岸人-共鸣解放-解限星域"
    value = min(0.0001 * (attr.energy_regen * 1000 // 1), 0.25)
    msg = f"每0.1%共鸣效率提升0.01%暴击伤害,上限25%,当前{value * 100:.2f}%"
    attr.add_crit_dmg(value, title, msg)

    title = "守岸人-延奏技能"
    msg = "队伍中的角色全伤害加深15%"
    attr.add_dmg_deepen(0.15, title, msg)

    attr.set_phantom_dmg_bonus()

    chain_num = role.get_chain_num()
    if chain_num >= 6:
        title = f"{role_name}-六链"
        msg = "洞悉伤害倍率提升42%。守岸人的暴击伤害提升500%。"
        attr.add_skill_ratio(0.42, title, msg)
        attr.add_crit_dmg(5)

    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage(attr.effect_life):,.0f}"
    return None, crit_damage


damage_detail = [
    {
        "title": "混沌理论治疗量",
        "func": lambda attr, role: calc_damage_1(attr, role),
    },
    {
        "title": "终末回环治疗量",
        "func": lambda attr, role: calc_damage_2(attr, role),
    },
    {
        "title": "洞悉伤害",
        "func": lambda attr, role: calc_damage_3(attr, role),
    },
]

rank = damage_detail[2]
