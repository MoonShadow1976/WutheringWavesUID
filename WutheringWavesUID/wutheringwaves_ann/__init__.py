import asyncio
import random

from gsuid_core.aps import scheduler
from gsuid_core.bot import Bot
from gsuid_core.logger import logger
from gsuid_core.models import Event
from gsuid_core.subscribe import gs_subscribe
from gsuid_core.sv import SV

from ..utils.waves_api import waves_api
from ..wutheringwaves_config import WutheringWavesConfig
from .ann_card import ann_detail_card, ann_list_card, clean_ann_card

sv_ann = SV("鸣潮公告")
sv_ann_sub = SV("订阅鸣潮公告", pm=3)

task_name_ann = "订阅鸣潮公告"
ann_minute_check: int = WutheringWavesConfig.get_config("AnnMinuteCheck").data


@sv_ann.on_command("公告")
async def ann_(bot: Bot, ev: Event):
    ann_id = ev.text
    if not ann_id:
        img = await ann_list_card()
        return await bot.send(img)

    ann_id_str = ann_id.replace("#", "")
    if not ann_id_str.isdigit():
        raise Exception("公告ID不正确")
    ann_id_int = int(ann_id_str)

    img = await ann_detail_card(ann_id_int, ev=ev)

    if isinstance(img, str):
        return await bot.send(img)

    link_text = ""
    if WutheringWavesConfig.get_config("WavesAnnSendLink").data:
        ann_list = await waves_api.get_ann_list()
        content = [x for x in ann_list if x["id"] == ann_id_int]
        if content:
            post_id = content[0].get("postId", "")
            if post_id:
                link_text = f"https://www.kurobbs.com/mc/post/{post_id}?enter_source=2"

    if link_text:
        if isinstance(img, list):
            img.append(f"原帖链接：{link_text}")  # type: ignore
        else:
            img = [img, f"原帖链接：{link_text}"]

    await bot.send(img)  # type: ignore


@sv_ann_sub.on_fullmatch("订阅公告")
async def sub_ann_(bot: Bot, ev: Event):
    if ev.bot_id != "onebot":
        logger.debug(f"非onebot禁止订阅鸣潮公告 【{ev.bot_id}】")
        return

    if ev.group_id is None:
        return await bot.send("请在群聊中订阅")
    if not WutheringWavesConfig.get_config("WavesAnnOpen").data:
        return await bot.send("鸣潮公告推送功能已关闭")

    data = await gs_subscribe.get_subscribe(task_name_ann)
    if data:
        for subscribe in data:
            if subscribe.group_id == ev.group_id:
                return await bot.send("已经订阅了鸣潮公告！")

    await gs_subscribe.add_subscribe(
        "session",
        task_name=task_name_ann,
        event=ev,
        extra_message="",
    )

    logger.info(data)
    await bot.send("成功订阅鸣潮公告!")


@sv_ann_sub.on_fullmatch(("取消订阅公告", "取消公告", "退订公告"))
async def unsub_ann_(bot: Bot, ev: Event):
    if ev.bot_id != "onebot":
        logger.debug(f"非onebot禁止订阅鸣潮公告 【{ev.bot_id}】")
        return

    if ev.group_id is None:
        return await bot.send("请在群聊中取消订阅")

    data = await gs_subscribe.get_subscribe(task_name_ann)
    if data:
        for subscribe in data:
            if subscribe.group_id == ev.group_id:
                await gs_subscribe.delete_subscribe("session", task_name_ann, ev)
                return await bot.send("成功取消订阅鸣潮公告!")
    else:
        if not WutheringWavesConfig.get_config("WavesAnnOpen").data:
            return await bot.send("鸣潮公告推送功能已关闭")

    return await bot.send("未曾订阅鸣潮公告！")


@scheduler.scheduled_job("interval", minutes=ann_minute_check)
async def check_waves_ann():
    if not WutheringWavesConfig.get_config("WavesAnnOpen").data:
        return
    await check_waves_ann_state()


async def check_waves_ann_state():
    logger.info("[鸣潮公告] 定时任务: 鸣潮公告查询..")
    datas = await gs_subscribe.get_subscribe(task_name_ann)
    if not datas:
        logger.info("[鸣潮公告] 暂无群订阅")
        return

    ids = WutheringWavesConfig.get_config("WavesAnnNewIds").data
    new_ann_list = await waves_api.get_ann_list()
    if not new_ann_list:
        return

    new_ann_ids = [x["id"] for x in new_ann_list]
    if not ids:
        WutheringWavesConfig.set_config("WavesAnnNewIds", new_ann_ids)
        logger.info("[鸣潮公告] 初始成功, 将在下个轮询中更新.")
        return

    new_ann_need_send = []
    for ann_id in new_ann_ids:
        if ann_id not in ids:
            new_ann_need_send.append(ann_id)

    if not new_ann_need_send:
        logger.info("[鸣潮公告] 没有最新公告")
        return

    logger.info(f"[鸣潮公告] 更新公告id: {new_ann_need_send}")
    save_ids = sorted(ids, reverse=True)[:50] + new_ann_ids
    WutheringWavesConfig.set_config("WavesAnnNewIds", list(set(save_ids)))

    for ann_id in new_ann_need_send:
        try:
            img = await ann_detail_card(ann_id, is_check_time=True)
            if isinstance(img, str):
                continue

            link_text = ""
            if WutheringWavesConfig.get_config("WavesAnnSendLink").data:
                content = [x for x in new_ann_list if x["id"] == ann_id]
                if content:
                    post_id = content[0].get("postId", "")
                    if post_id:
                        link_text = f"https://www.kurobbs.com/mc/post/{post_id}?enter_source=2"

            if link_text:
                if isinstance(img, list):
                    img.append(f"原帖链接：{link_text}")  # type: ignore
                else:
                    img = [img, f"原帖链接：{link_text}"]

            for subscribe in datas:
                await subscribe.send(img)  # type: ignore
                await asyncio.sleep(random.uniform(1, 3))
        except Exception as e:
            logger.exception(e)

    # 仅有新公告时清理 ww公告 已无法读取的旧公告缓存
    del_count = clean_ann_card(new_ann_list)
    if del_count:
        logger.info(f"[鸣潮公告] 已清理 {del_count} 个无法读取的旧公告缓存")

    logger.info("[鸣潮公告] 推送完毕")
