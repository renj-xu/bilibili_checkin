import requests
from datetime import datetime, timedelta, timezone
from loguru import logger

def format_push_message(all_results):
    content = ["### Bilibili 任务报告\n"]
    
    for result in all_results:
        user_info = result.get('user_info')
        if user_info:
            account_name = user_info['uname']
            content.append(f"--- \n#### 账号: {account_name} (Lv.{user_info['level_info']['current_level']})")
        else:
            account_name = f"账号 {result['account_index']}"
            content.append(f"--- \n#### {account_name}")

        for name, (success, message) in result['tasks'].items():
            status_icon = "✅" if success else "❌"
            reason = f" - {message}" if message else ""
            content.append(f"- **{name}**: {status_icon}{reason}")
            
        if user_info:
            content.append(f"- **硬币余额**: {user_info['money']}")
            gained = result.get('exp_gained')
            if gained is not None:
                content.append(f"- **今日获得经验**: {'+' if gained >= 0 else ''}{gained}")
            li = user_info.get('level_info') or {}
            lv = li.get('current_level')
            exp = li.get('current_exp') or 0
            nxt = li.get('next_exp') or 0
            if lv is not None and nxt and nxt > 0:
                gap = max(nxt - exp, 0)
                pct = min(exp * 100 // nxt, 100)
                content.append(
                    f"- **升级进度**: Lv.{lv} → Lv.{lv+1} 还差 {gap:,} 经验"
                    f"（当前 {exp:,} / {nxt:,}，已 {pct}%）"
                )
            elif lv is not None:
                content.append(f"- **升级进度**: Lv.{lv}，已达最高等级（当前 {exp:,} 经验）")
    
    beijing_time = datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
    content.append(f"\n> 报告时间: {beijing_time}")
    
    return "\n".join(content)

def send_to_pushplus(token, title, content):
    url = "http://www.pushplus.plus/send"
    data = {"token": token, "title": title, "content": content, "template": "markdown"}
    try:
        res = requests.post(url, json=data)
        if res.json().get('code') == 200:
            logger.info('PushPlus 推送成功！')
        else:
            logger.error(f'PushPlus 推送失败: {res.json().get("msg", "未知错误")}')
    except Exception as e:
        logger.error(f'PushPlus 推送异常: {e}')

def send_to_serverchan(key, title, content):
    url = f"https://sctapi.ftqq.com/{key}.send"
    try:
        res = requests.post(url, data={"title": title[:32], "desp": content}, timeout=30)
        if res.json().get('code') == 0:
            logger.info('ServerChan 推送成功！')
        else:
            logger.error(f'ServerChan 推送失败: {res.json().get("message", "未知错误")}')
    except Exception as e:
        logger.error(f'ServerChan 推送异常: {e}')