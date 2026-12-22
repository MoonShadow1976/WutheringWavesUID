# 露希尔

# 生命/共鸣效率模板（治疗）。
# 自身伤害默认按 6 链、满塑心施放共鸣解放后的状态计算：
# 收杆准备 + 塑心·同调 + 塑心·追缉 + 塑心·奇袭（二链）默认生效。
# 震谐响应 / 恒谐响应 是条件条目（分别 set_env_tune_rupture / set_env_tune_strain），
# 组队变体条目放在最后；rank 取 0 链基准、无干涉、无组队条件的常规输出轴中期望伤害最高的条目。

from ...api.model import RoleDetailData
from ...ascension.char import WavesCharResult, get_char_detail2
from ...damage.damage import DamageAttribute
from ...damage.utils import (
    SkillTreeMap,
    SkillType,
    attack_damage,
    cast_attack,
    cast_damage,
    cast_healing,
    cast_hit,
    cast_liberation,
    cast_skill,
    heal_bonus,
    hit_damage,
    liberation_damage,
    skill_damage,
    skill_damage_calc,
)
from .damage import echo_damage, phase_damage, weapon_damage


def calc_damage_1(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣解放·钓个大的"""
    attr.set_char_damage(liberation_damage)
    attr.set_char_template("temp_life")
    attr.set_teammate_buff()

    role_name = role.role.roleName
    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣解放"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "1", skillLevel)
    attr.add_skill_multi(skill_multi, "共鸣解放·钓个大的", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    # 共鸣解放：共效超100%每1%→暴击+0.5%（上限80%）、衍射伤害+0.75%（上限120%）
    if attr.energy_regen > 1:
        title = "共鸣解放·钓个大的"
        crit_rate = min(0.8, (attr.energy_regen - 1) * 0.5)
        attr.add_crit_rate(crit_rate, title, f"共效{attr.energy_regen * 100:.1f}%,暴击提升{crit_rate * 100:.1f}%")
        dmg_bonus = min(1.2, (attr.energy_regen - 1) * 0.75)
        attr.add_dmg_bonus(dmg_bonus, title, f"共效{attr.energy_regen * 100:.1f}%,衍射伤害提升{dmg_bonus * 100:.1f}%")

    # 六链·我所坚信的：解放倍率+40%；共效超100%每1%→暴击伤害+3.125%（上限500%）
    if chain_num >= 6:
        title = f"{role_name}-六链"
        attr.add_skill_ratio(0.4, title, "共鸣解放·钓个大的伤害倍率提升40%")
        if attr.energy_regen > 1:
            crit_dmg = min(5.0, (attr.energy_regen - 1) * 3.125)
            attr.add_crit_dmg(crit_dmg, title, f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%")

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_liberation, cast_damage]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage(attr.effect_life):,.0f}"
    expected_damage = f"{attr.calculate_expected_damage(attr.effect_life):,.0f}"
    return crit_damage, expected_damage


def calc_damage_2(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣技能·抛竿技巧"""
    attr.set_char_damage(skill_damage)
    attr.set_char_template("temp_atk")
    attr.set_teammate_buff()

    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣技能"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "1", skillLevel)
    attr.add_skill_multi(skill_multi, "共鸣技能·抛竿技巧", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_skill, cast_damage, cast_healing, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_3(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """共鸣技能·抛竿技巧治疗量"""
    attr.set_char_damage(heal_bonus)
    attr.set_char_template("temp_life")
    attr.set_teammate_buff()

    role_name = role.role.roleName
    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣技能"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "3", skillLevel)
    attr.add_healing_skill_multi(skill_multi, "共鸣技能·抛竿技巧治疗量", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    if chain_num >= 4:
        title = f"{role_name}-四链"
        attr.add_dmg_bonus(0.5, title, "共鸣技能·抛竿技巧的治疗量提升50%")

    # 治疗效果只吃治疗效果加成与治疗提升，不吃合鸣5pc的全属性伤害提升，这里不调用 phase_damage。
    attr.set_phantom_dmg_bonus(needShuxing=False)

    damage_func = [cast_skill, cast_healing]
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    healing_bonus = attr.calculate_healing(attr.effect_life)
    crit_damage = f"{healing_bonus:,.0f}"
    return None, crit_damage


def calc_damage_4(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """普攻·抛竿技巧（3段总伤）"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_atk")
    attr.set_teammate_buff()

    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "常态攻击"
    skillLevel = role.get_skill_level(skill_type)
    for i, param_id in enumerate(["1", "2", "3"]):
        skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], param_id, skillLevel)
        attr.add_skill_multi(skill_multi, f"普攻·抛竿技巧第{i + 1}段", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_attack, cast_damage, cast_healing, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_5(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """普攻·抛竿技巧第3段治疗量"""
    attr.set_char_damage(heal_bonus)
    attr.set_char_template("temp_life")
    attr.set_teammate_buff()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "常态攻击"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "12", skillLevel)
    attr.add_healing_skill_multi(skill_multi, "普攻·抛竿技巧第3段治疗量", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)
    attr.set_phantom_dmg_bonus(needShuxing=False)

    damage_func = [cast_attack, cast_healing]
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    healing_bonus = attr.calculate_healing(attr.effect_life)
    crit_damage = f"{healing_bonus:,.0f}"
    return None, crit_damage


def calc_damage_6(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """拔枪·完美（重击）；1链起附带速射决斗的震谐伤害（4链倍率+30%）"""
    attr.set_char_damage(hit_damage)
    attr.set_char_template("temp_atk")
    attr.set_teammate_buff()

    role_name = role.role.roleName
    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "常态攻击"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "5", skillLevel)
    attr.add_skill_multi(skill_multi, "拔枪·完美", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_hit, cast_damage, cast_healing, cast_liberation]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


def calc_damage_7(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """普攻·逐浪同行（1/2/3段总伤）"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_life")
    attr.set_teammate_buff()

    role_name = role.role.roleName
    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣回路"
    skillLevel = role.get_skill_level(skill_type)
    for i, param_id in enumerate(["1", "2", "3"]):
        skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], param_id, skillLevel)
        attr.add_skill_multi(skill_multi, f"普攻·逐浪同行第{i + 1}段", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    # 五链·伙伴的默契：共效超100%每1%→逐浪同行暴击+0.5%（上限80%）、衍射伤害+0.25%（上限40%）
    if chain_num >= 5 and attr.energy_regen > 1:
        title = f"{role_name}-五链"
        crit_rate = min(0.8, (attr.energy_regen - 1) * 0.5)
        attr.add_crit_rate(crit_rate, title, f"共效{attr.energy_regen * 100:.1f}%,逐浪同行暴击提升{crit_rate * 100:.1f}%")
        dmg_bonus = min(0.4, (attr.energy_regen - 1) * 0.25)
        attr.add_dmg_bonus(dmg_bonus, title, f"共效{attr.energy_regen * 100:.1f}%,逐浪同行衍射伤害提升{dmg_bonus * 100:.1f}%")

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_attack, cast_damage]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage(attr.effect_life):,.0f}"
    expected_damage = f"{attr.calculate_expected_damage(attr.effect_life):,.0f}"
    return crit_damage, expected_damage


def calc_damage_8(attr: DamageAttribute, role: RoleDetailData, isGroup: bool = False) -> tuple[str, str]:
    """普攻·小莫比的震击"""
    attr.set_char_damage(attack_damage)
    attr.set_char_template("temp_atk")
    attr.set_teammate_buff()

    chain_num = role.get_chain_num()

    char_result: WavesCharResult = get_char_detail2(role)
    skill_type: SkillType = "共鸣回路"
    skillLevel = role.get_skill_level(skill_type)
    skill_multi = skill_damage_calc(char_result.skillTrees, SkillTreeMap[skill_type], "4", skillLevel)
    attr.add_skill_multi(skill_multi, "普攻·小莫比的震击", f"技能倍率{skill_multi}")

    attr.set_character_level(role.role.level)

    role_name = role.role.roleName

    # 延奏技能·路见不平：队伍中的角色全伤害加深25%，持续30秒
    title = f"{role_name}-延奏技能"
    msg = "队伍中的角色全伤害加深25%,持续30秒"
    attr.add_dmg_deepen(0.25, title, msg)

    # 共鸣解放消耗4点塑心：附近队伍中所有角色获得收杆准备30秒，偏谐值累积效率提升50%
    title = f"{role_name}-收杆准备"
    msg = "偏谐值累积效率提升50%,持续30秒"
    attr.add_off_tune_buildup_rate(0.5, title, msg)

    # 塑心·同调 / 塑心·追缉：持有收杆准备时攻击提升，共效超100%每0.8%→0.1%，各上限20%
    # 露希尔是生命倍率，攻击提升不会改变自身生命倍率伤害，这里仅登记数值。
    if attr.energy_regen > 1:
        atk_percent = min(0.2, (attr.energy_regen - 1) / 0.008 * 0.001)
        msg = f"共效{attr.energy_regen * 100:.1f}%,攻击提升{atk_percent * 100:.1f}%"
        attr.add_atk_percent(atk_percent, "共鸣回路-塑心·同调", msg)
        if chain_num >= 1:
            attr.add_atk_percent(atk_percent, "共鸣回路-塑心·追缉", msg)

    # 二链·我心我念：同时拥有收杆准备和塑心·奇袭时，共效超100%每1%→暴击伤害+0.25%，上限40%
    if chain_num >= 2 and attr.energy_regen > 1:
        crit_dmg = min(0.4, (attr.energy_regen - 1) * 0.25)
        msg = f"共效{attr.energy_regen * 100:.1f}%,暴击伤害提升{crit_dmg * 100:.1f}%"
        attr.add_crit_dmg(crit_dmg, f"{role_name}-二链-塑心", msg)

    attr.set_phantom_dmg_bonus()

    damage_func = [cast_attack, cast_damage]
    phase_damage(attr, role, damage_func, isGroup)
    echo_damage(attr, isGroup)
    weapon_damage(attr, role.weaponData, damage_func, isGroup)

    crit_damage = f"{attr.calculate_crit_damage():,.0f}"
    expected_damage = f"{attr.calculate_expected_damage():,.0f}"
    return crit_damage, expected_damage


# 按输出轴排布：变奏 → 共鸣解放 → 共鸣技能 → 普攻 → 拔枪·完美 → 逐浪同行 → 小莫比的震击
damage_detail = [
    {
        "title": "共鸣解放·钓个大的",
        "func": lambda attr, role: calc_damage_1(attr, role),
    },
    {
        "title": "共鸣技能·抛竿技巧",
        "func": lambda attr, role: calc_damage_2(attr, role),
    },
    {
        "title": "共鸣技能·抛竿技巧治疗量",
        "func": lambda attr, role: calc_damage_3(attr, role),
    },
    {
        "title": "普攻·抛竿技巧总伤",
        "func": lambda attr, role: calc_damage_4(attr, role),
    },
    {
        "title": "普攻·抛竿技巧第3段治疗量",
        "func": lambda attr, role: calc_damage_5(attr, role),
    },
    {
        "title": "拔枪·完美",
        "func": lambda attr, role: calc_damage_6(attr, role),
    },
    {
        "title": "逐浪同行总伤",
        "func": lambda attr, role: calc_damage_7(attr, role),
    },
    {
        "title": "小莫比的震击",
        "func": lambda attr, role: calc_damage_8(attr, role),
    },
]

rank = damage_detail[0]
