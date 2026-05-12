import json
import re
import requests
from .db import get_db

SYSTEM_PROMPT = (
    "你是一个插槽填充助手。根据模板和用户意图返回 JSON。"
    "只填充与用户意图有明确语义关联的 slot。"
    '无关联的 slot 返回空字符串 ""。'
    "不要推测、不要编造。宁缺毋滥。"
    "Return ONLY valid JSON, no other text."
)

SYSTEM_PROMPT_SINGLE = (
    "You are a slot-filling assistant. Given a prompt template with slots, "
    "return values that match the template's context and tone. "
    "Return ONLY valid JSON, no other text."
)

def _get_client() -> tuple[str, str, str]:
    row = get_db().execute("SELECT * FROM ai_config WHERE id = 1").fetchone()
    if not row or not row["api_key"]:
        raise ValueError("AI 未配置：请先在设置中填写 API Key")
    return row["base_url"], row["api_key"], row["model"]

def _call_api(messages: list[dict]) -> dict:
    base_url, api_key, model = _get_client()
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": model, "messages": messages, "temperature": 0.3}
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    resp.raise_for_status()
    return resp.json()

def _parse_json(text: str) -> dict:
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        text = match.group(0)
    return json.loads(text)

def fill_slots_by_context(template_id: int, template_content: str, slot_names: list[str], already_filled: dict[str, str]) -> dict[str, str]:
    user_msg = f"Template: {template_content}\nSlots to fill: {slot_names}\nAlready filled: {json.dumps(already_filled, ensure_ascii=False)}\n\nReturn: {{\"slot_name\": \"filled value\", ...}}"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT_SINGLE},
        {"role": "user", "content": user_msg},
    ]
    data = _call_api(messages)
    content = data["choices"][0]["message"]["content"]
    return _parse_json(content)

def fill_slots_by_intent(template_content: str, slot_names: list[str], user_intent: str, ai_prompt: str = "") -> dict[str, str]:
    user_msg = f"模板: {template_content}\n插槽: {slot_names}\n用户意图: {user_intent}"
    if ai_prompt:
        user_msg += f"\n补充要求: {ai_prompt}"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]
    data = _call_api(messages)
    content = data["choices"][0]["message"]["content"]
    return _parse_json(content)

def test_connection(base_url: str, api_key: str, model: str) -> bool:
    url = f"{base_url.rstrip('/')}/chat/completions"
    try:
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5},
            timeout=10,
        )
        resp.raise_for_status()
        return True
    except Exception:
        return False

def save_ai_config(base_url: str, api_key: str, model: str) -> None:
    conn = get_db()
    conn.execute("UPDATE ai_config SET base_url=?, api_key=?, model=? WHERE id=1", (base_url, api_key, model))
    conn.commit()

def get_ai_config() -> dict:
    row = get_db().execute("SELECT * FROM ai_config WHERE id=1").fetchone()
    return dict(row) if row else {"base_url": "", "api_key": "", "model": ""}

def has_ai_config() -> bool:
    return bool(get_ai_config()["api_key"])
