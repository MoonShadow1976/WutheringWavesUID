# 安娜


from ...api.model import RoleDetailData
from ...ascension.char import WavesCharResult, get_char_detail2
from ...damage.damage import DamageAttribute, calc_percent_expression
from ...damage.utils import (
    SkillTreeMap,
    SkillType,
    attack_damage,
    cast_attack,
    cast_damage,
    cast_liberation,
    cast_skill,
    liberation_damage,
    skill_damage,
    skill_damage_calc,
)
from .damage import echo_damage, phase_damage, weapon_damage


def calc_damage_1(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣技能·繁欲烬身（欲壑满100点后施放，进入赤月魅影）"""
    attr.set_char_damage(skill_damage)
    attr.set_char_template("temp_atk")
    attr.set_character_level(role.role.level)
    attr.add_effect("默认手法", "欲壑满100点后施放,进入赤月魅影")

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣回路"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "3", skillLevel)
    title = "共鸣技能·繁欲烬身"
    attr.add_skill_multi(skill_multi, title, f"技能倍率{skill_multi}")

    title = f"{role.role.roleName}-共鸣模态"
    attr.set_env_tune_rupture()
    attr.set_env_tune_concord()
    attr.add_effect(title, "繁欲烬身可附加【震谐/恒谐·偏移】")
    attr.set_teammate_buff()

    """固有技能·生花：施放共鸣解放后，谐度破坏增幅+40(30秒)、普攻伤害加成+40%(8秒)。"""
    title = "固有技能-生花"
    msg = "施放共鸣解放后,谐度破坏增幅提升40点,持续30秒"
    attr.add_tune_break_boost(40, title, msg)

    chain_num = role.get_chain_num()
    if chain_num >= 4:
        title = f"{role.role.roleName}-四链"
        msg = "攻击提升20%"
        attr.add_atk_percent(0.2, title, msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_skill, cast_damage, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_2(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """普攻·黯月轮舞循环(总伤)：第1段→第2段→开幕→第3段→终幕→第4段"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_atk")
    attr.set_character_level(role.role.level)
    attr.add_effect("默认手法", "赤月魅影形态:第1段→第2段→开幕→第3段→终幕→第4段")

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "常态攻击"
    skillLevel = role.get_skill_level(skill_type)
    # 1/2段、开幕、3段、终幕、4段
    part_ids = ["5", "6", "9", "7", "10", "8"]
    part_multi = [skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], pid, skillLevel) for pid in part_ids]
    skill_multi = calc_percent_expression("+".join(part_multi))
    title = "普攻·黯月轮舞(总伤)"
    attr.add_skill_multi(skill_multi, title, f"技能倍率{skill_multi * 100:.2f}%")

    title = f"{role.role.roleName}-共鸣模态"
    attr.set_env_tune_rupture()
    attr.set_env_tune_concord()
    attr.add_effect(title, "黯月轮舞第3/4段可附加【震谐/恒谐·偏移】")
    attr.set_teammate_buff()

    """固有技能·生花：施放共鸣解放后，谐度破坏增幅+40(30秒)、普攻伤害加成+40%(8秒)。"""
    title = "固有技能-生花"
    msg = "施放共鸣解放后,谐度破坏增幅提升40点,持续30秒"
    attr.add_tune_break_boost(40, title, msg)

    msg = "施放共鸣解放后,普攻伤害加成提升40%,持续8秒"
    attr.add_dmg_bonus(0.4, title, msg)

    chain_num = role.get_chain_num()
    if chain_num >= 1:
        title = f"{role.role.roleName}-一链"
        msg = "普攻·黯月轮舞伤害倍率提升100%"
        attr.add_skill_ratio(1.0, title, msg)

    if chain_num >= 4:
        title = f"{role.role.roleName}-四链"
        msg = "攻击提升20%"
        attr.add_atk_percent(0.2, title, msg)

    if chain_num >= 6:
        title = f"{role.role.roleName}-六链"
        msg = "繁欲烬身强化:黯月轮舞和妄欲·月蚀暴击伤害提升300%"
        attr.add_crit_dmg(3.0, title, msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_attack, cast_skill, cast_damage, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_3(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣解放·吻以月色（获得40层嗜血，触发固有技能·生花）"""
    attr.set_char_damage(liberation_damage)
    attr.set_char_template("temp_atk")
    attr.set_character_level(role.role.level)
    attr.add_effect("默认手法", "施放共鸣解放,获得40层嗜血并触发生花")

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣解放"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "1", skillLevel)
    title = "共鸣解放·吻以月色"
    attr.add_skill_multi(skill_multi, title, f"技能倍率{skill_multi}")

    title = f"{role.role.roleName}-共鸣模态"
    attr.set_env_tune_rupture()
    attr.set_env_tune_concord()
    attr.add_effect(title, "吻以月色可附加【震谐/恒谐·偏移】")
    attr.set_teammate_buff()

    """固有技能·生花：施放共鸣解放后，谐度破坏增幅+40(30秒)、普攻伤害加成+40%(8秒)。"""
    title = "固有技能-生花"
    msg = "施放共鸣解放后,谐度破坏增幅提升40点,持续30秒"
    attr.add_tune_break_boost(40, title, msg)

    chain_num = role.get_chain_num()
    if chain_num >= 4:
        title = f"{role.role.roleName}-四链"
        msg = "攻击提升20%"
        attr.add_atk_percent(0.2, title, msg)

    if chain_num >= 5:
        title = f"{role.role.roleName}-五链"
        msg = "共鸣解放·吻以月色伤害倍率提升50%"
        attr.add_skill_ratio(0.5, title, msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_liberation, cast_damage]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_4(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣技能·妄欲·月蚀（血狂满100点、月蚀未冷却时施放，消耗100层嗜血）"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_atk")
    attr.set_character_level(role.role.level)
    attr.add_effect("默认手法", "血狂满100点:施放妄欲·月蚀,消耗100层嗜血")

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣回路"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "4", skillLevel)
    title = "共鸣技能·妄欲·月蚀"
    attr.add_skill_multi(skill_multi, title, f"技能倍率{skill_multi}")

    title = f"{role.role.roleName}-共鸣模态"
    attr.set_env_tune_rupture()
    attr.set_env_tune_concord()
    attr.add_effect(title, "妄欲·月蚀可附加【震谐/恒谐·偏移】")
    attr.set_teammate_buff()

    """固有技能·生花：施放共鸣解放后，谐度破坏增幅+40(30秒)、普攻伤害加成+40%(8秒)。"""
    title = "固有技能-生花"
    msg = "施放共鸣解放后,谐度破坏增幅提升40点,持续30秒"
    attr.add_tune_break_boost(40, title, msg)

    msg = "施放共鸣解放后,普攻伤害加成提升40%,持续8秒"
    attr.add_dmg_bonus(0.4, title, msg)

    chain_num = role.get_chain_num()

    # 嗜血上限100层:施放月蚀时消耗至多100层,每层使该技能伤害加成提升2%(六链额外+2%)
    title = "共鸣回路-嗜血"
    msg = "消耗100层嗜血,每层使该技能伤害加成提升2%"
    attr.add_dmg_bonus(2.0, title, msg)
    if chain_num >= 6:
        title = f"{role.role.roleName}-六链"
        msg = "每消耗1层嗜血,该技能伤害加成额外提升2%"
        attr.add_dmg_bonus(2.0, title, msg)

    if chain_num >= 3:
        title = f"{role.role.roleName}-三链"
        msg = "共鸣技能·妄欲·月蚀/永夜伤害倍率提升80%"
        attr.add_skill_ratio(0.8, title, msg)

    if chain_num >= 4:
        title = f"{role.role.roleName}-四链"
        msg = "攻击提升20%"
        attr.add_atk_percent(0.2, title, msg)

    if chain_num >= 6:
        title = f"{role.role.roleName}-六链"
        msg = "繁欲烬身强化:黯月轮舞和妄欲·月蚀暴击伤害提升300%"
        attr.add_crit_dmg(3.0, title, msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_skill, cast_attack, cast_damage, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_5(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣技能·妄欲·永夜（血狂满100点、月蚀冷却中时施放）"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_atk")
    attr.set_character_level(role.role.level)
    attr.add_effect("默认手法", "血狂满100点且月蚀冷却中:施放妄欲·永夜")

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣回路"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "5", skillLevel)
    title = "共鸣技能·妄欲·永夜"
    attr.add_skill_multi(skill_multi, title, f"技能倍率{skill_multi}")

    title = f"{role.role.roleName}-共鸣模态"
    attr.set_env_tune_rupture()
    attr.set_env_tune_concord()
    attr.add_effect(title, "妄欲·永夜可附加【震谐/恒谐·偏移】")
    attr.set_teammate_buff()

    """固有技能·生花：施放共鸣解放后，谐度破坏增幅+40(30秒)、普攻伤害加成+40%(8秒)。"""
    title = "固有技能-生花"
    msg = "施放共鸣解放后,谐度破坏增幅提升40点,持续30秒"
    attr.add_tune_break_boost(40, title, msg)

    msg = "施放共鸣解放后,普攻伤害加成提升40%,持续8秒"
    attr.add_dmg_bonus(0.4, title, msg)

    chain_num = role.get_chain_num()
    if chain_num >= 3:
        title = f"{role.role.roleName}-三链"
        msg = "共鸣技能·妄欲·月蚀/永夜伤害倍率提升80%"
        attr.add_skill_ratio(0.8, title, msg)

    if chain_num >= 4:
        title = f"{role.role.roleName}-四链"
        msg = "攻击提升20%"
        attr.add_atk_percent(0.2, title, msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_skill, cast_attack, cast_damage, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_10(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = True) -> tuple[str, str]:
    attr.set_teammate((1209, 0, 1), (1509, 0, 1))

    return calc_damage_4(attr, role, isGroup)


def calc_damage_11(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = True) -> tuple[str, str]:
    attr.set_teammate((1505, 0, 1), (1102, 0, 1))

    return calc_damage_4(attr, role, isGroup)


# 按输出轴排布:变奏→解放→妄欲如玫→繁欲烬身→黯月轮舞循环→月蚀→永夜
damage_detail = [
    {
        "title": "共鸣解放·吻以月色",
        "func": lambda attr, role: calc_damage_3(attr, role),
    },
    {
        "title": "共鸣技能·繁欲烬身",
        "func": lambda attr, role: calc_damage_1(attr, role),
    },
    {
        "title": "普攻·黯月轮舞(总伤)",
        "func": lambda attr, role: calc_damage_2(attr, role),
    },
    {
        "title": "共鸣技能·妄欲·月蚀",
        "func": lambda attr, role: calc_damage_4(attr, role),
    },
    {
        "title": "共鸣技能·妄欲·永夜",
        "func": lambda attr, role: calc_damage_5(attr, role),
    },
    {
        "title": "01莫/01琳/妄欲·月蚀",
        "func": lambda attr, role: calc_damage_10(attr, role),
    },
    {
        "title": "01守/01散/妄欲·月蚀",
        "func": lambda attr, role: calc_damage_11(attr, role),
    },
]

rank = damage_detail[3]
