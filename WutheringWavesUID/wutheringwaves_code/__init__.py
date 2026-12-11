from datetime import datetime
import json
import re

from gsuid_core.bot import Bot
from gsuid_core.logger import logger
from gsuid_core.models import Event
from gsuid_core.sv import SV
import httpx

from ..utils.resource.download_github import check_speed

sv_waves_code = SV("鸣潮兑换码")

invalid_code_list = ("MINGCHAO",)

# 兑换码来源: https://gachafeed.moe/zh/wuwa/codes/
# 页面内嵌 <script type="application/json"> 存放所有兑换码（含已过期的），只需请求一次
gachafeed_url = "https://gachafeed.moe/zh/wuwa/codes/"
gachafeed_headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
}
gachafeed_json_pattern = re.compile(r'<script type="application/json">(.*?)</script>', re.DOTALL)


def is_code_expired(etime: str) -> bool:
    """检查国际服兑换码是否已过期（over_time 格式: 2026-06-01 00:00:00）"""
    if not etime:
        return False

    try:
        expire_date = datetime.strptime(etime, "%Y-%m-%d %H:%M:%S")
        now = datetime.now()
        return now > expire_date
    except Exception:
        return False


def parse_expire_time(etime: str) -> datetime | None:
    """解析 gachafeed 的 ISO8601(UTC) 截止时间并转换为本地时间"""
    if not etime:
        return None

    try:
        return datetime.fromisoformat(etime.replace("Z", "+00:00")).astimezone()
    except Exception:
        return None


def filter_oversea_codes(code_list: list[dict]) -> list[dict]:
    """过滤国际服兑换码中已失效、已过期的条目"""
    result = []
    for code in code_list:
        if code.get("is_fail", "0") == "1":
            continue
        order = code.get("order", "")
        if order in invalid_code_list or not order:
            continue
        if is_code_expired(code.get("over_time", "")):
            continue
        result.append(code)
    return result


@sv_waves_code.on_fullmatch(("code", "兑换码"))
async def get_sign_func(bot: Bot, ev: Event):
    # 分别获取结果
    gacha_codes = await get_code_list()  # gachafeed
    oversea_codes = filter_oversea_codes(await get_oversea_code_list())  # 国际服

    # 国际服的条目带中文奖励说明，重复时优先展示国际服的
    oversea_orders = {code.get("order", "") for code in oversea_codes}

    msgs = []
    msgs.append("（前瞻兑换码互通都可使用）")
    shown_codes = set()

    # 处理 gachafeed 兑换码
    for code in gacha_codes:
        order = code.get("code", "")
        if order in invalid_code_list or not order or order in shown_codes or order in oversea_orders:
            continue
        shown_codes.add(order)
        reward = code.get("rewards", "")
        expire = parse_expire_time(code.get("expiresAt", ""))
        label = f"截止时间: {expire:%Y-%m-%d %H:%M}" if expire else ""

        msg = [f"兑换码: {order}", f"奖励: {reward}", label]
        msgs.append("\n".join(line for line in msg if line))

    # 处理国际服兑换码
    for code in oversea_codes:
        order = code.get("order", "")
        if order in invalid_code_list or not order or order in shown_codes:
            continue
        shown_codes.add(order)

        msg = [f"兑换码: {order}", f"奖励: {code.get('reward', '')}", code.get("label", "")]
        msgs.append("\n".join(line for line in msg if line))

    if len(msgs) <= 1:  # 只有开头提示，没有有效兑换码
        return await bot.send("[获取兑换码失败] 没有找到有效的兑换码或均已过期")

    await bot.send("\n\n".join(msgs))


def parse_gachafeed_codes(content: str) -> list[dict]:
    """从 gachafeed 页面内嵌的 JSON 中取出可用的鸣潮兑换码"""
    for raw in gachafeed_json_pattern.findall(content):
        try:
            json_data = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(json_data, list):
            continue

        codes = [code for code in json_data if isinstance(code, dict) and code.get("game") == "wuwa"]
        if not codes:
            continue

        result = []
        for code in codes:
            order = str(code.get("code") or "").strip()
            if not order or order in invalid_code_list:
                continue
            if code.get("status") != "active":
                continue
            expire = parse_expire_time(str(code.get("expiresAt") or ""))
            if expire is not None and datetime.now(expire.tzinfo) > expire:
                continue
            result.append(code)
        return result

    return []


async def get_code_list():
    """获取 gachafeed 的鸣潮兑换码（https://gachafeed.moe/zh/wuwa/codes/）"""
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15, headers=gachafeed_headers) as client:
            res = await client.get(gachafeed_url)
            if res.status_code != 200:
                logger.error(f"[获取兑换码-gachafeed] 无效响应 {res.status_code}: {gachafeed_url}")
                return []
            content = res.text
    except Exception as e:
        logger.exception(f"[获取兑换码-gachafeed] 请求失败: {e}")
        return []

    code_list = parse_gachafeed_codes(content)
    logger.debug(f"[获取兑换码-gachafeed] codeList:{code_list}")
    if not code_list:
        logger.warning("[获取兑换码-gachafeed] 未找到有效的鸣潮兑换码")
    return code_list


async def get_oversea_code_list():
    """获取国际服兑换码（复用 check_speed 选择 GitHub 镜像站）"""
    try:
        _tag, base_url = await check_speed()
        url = f"{base_url.rstrip('/')}/js/oversea_codes.js"
        async with httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
            res = await client.get(url, timeout=10)
            if res.status_code != 200:
                logger.error(f"[获取兑换码-国际服] 无效响应 {res.status_code}: {url}")
                return []
            content = res.text
    except Exception as e:
        logger.exception(f"[获取兑换码-国际服] 请求失败: {e}")
        return []

    try:
        # oversea_codes.js 格式: var mlList = [...];
        json_data = content.split("=", 1)[1].strip().rstrip(";")
        logger.debug(f"[获取兑换码-国际服] codeList:{json_data}")
        return json.loads(json_data)
    except (IndexError, json.JSONDecodeError) as e:
        logger.exception(f"[获取兑换码-国际服] 解析文件失败: {e}")
        return []
