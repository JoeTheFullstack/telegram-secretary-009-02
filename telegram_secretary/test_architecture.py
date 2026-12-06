"""Offline tests for the split architecture (no Telegram, no Ollama)."""
import os
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

sys.modules['ollama'] = types.SimpleNamespace(chat=lambda **kwargs: None)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core
import intents
import prompts

# 1. NO_PROXY is set by every entry point, in a clean process.
for module in ("supervisor", "bot"):
    env = {k: v for k, v in os.environ.items() if 'proxy' not in k.lower()}
    code = f"import sys,os,types; sys.modules['ollama']=types.SimpleNamespace(chat=None); sys.path.insert(0,r'{HERE}'); import {module}; print(os.environ.get('NO_PROXY',''))"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout
    assert "127.0.0.1" in out and "localhost" in out, f"{module} lost NO_PROXY: {out!r}"

# 2. Customer prompt must not promise a tool the customer does not have.
assert "ALWAYS call search_properties" not in prompts.customer_prompt("x")
assert "no tools" in prompts.customer_prompt("x").lower()

# 3. One listing-intent definition, two strictness levels.
assert intents.customer_listing_query("I want to buy something") is not None
assert intents.admin_listing_query("I want to buy something") is None
assert intents.admin_listing_query("املاک امام علی") is not None
assert intents.admin_listing_query("/search املاک") is None

with tempfile.TemporaryDirectory(prefix="secretary_arch_") as tmp:
    import agent_local
    agent_local.memory.MEMORY_FILE = Path(tmp) / "memory.json"
    core.INFO = Path(tmp) / "info.txt"
    core.INFO.write_text("نام شرکت: نمونه\nخدمات: املاک", encoding="utf-8")
    conn = core.connect(Path(tmp) / "t.sqlite3")
    sent, seen = [], []
    send = lambda cid, text: sent.append((cid, text))
    def model(messages, tools=None):
        seen.append(messages)
        return "پاسخ آزمایشی"
    def admin_model(q, m):
        raise AssertionError("customer reached the admin agent")
    # 4. Listing question: catalogue result is attached to the USER turn; no-match is explicit.
    # The query asks for 99 bedrooms so the no-match branch is exercised whatever
    # the real properties.xlsx contains (it holds 4 available listings now).
    core.dispatch(conn, 7, "مشتری", "یک آپارتمان ۹۹ خوابه میخوام", 1, send, model, admin_model)
    last_user = seen[-1][-1]
    assert last_user["role"] == "user" and prompts.CATALOGUE_MARK.strip() in last_user["content"]
    assert prompts.NO_MATCH_NOTE in last_user["content"], "no-match must be stated, not invented"
    # 5. Non-listing question carries no catalogue block.
    core.dispatch(conn, 7, "مشتری", "ساعت کاری شما؟", 1, send, model, admin_model)
    assert prompts.CATALOGUE_MARK.strip() not in seen[-1][-1]["content"]
    # 6. Hand-off word never calls the model.
    n = len(seen)
    core.dispatch(conn, 7, "مشتری", "با مدیر صحبت کنم", 1, send, model, admin_model)
    assert len(seen) == n
    # 7. Unknown admin slash command and /inbox still work.
    core.dispatch(conn, 1, "مدیر", "/nope", 1, send, model, admin_model)
    assert any("Unknown command" in t for _, t in sent)
    core.dispatch(conn, 1, "مدیر", "/inbox", 1, send, model, admin_model)
    assert any("مشتری" in t and "|" in t for c, t in sent if c == 1)
    # 8. Update de-duplication.
    assert not core.already_processed(conn, 500)
    core.mark_processed(conn, 500)
    assert core.already_processed(conn, 500)
    # 9. History pruning keeps the newest rows per chat.
    for i in range(30):
        core.log(conn, 9, "user", f"m{i}")
    core.prune_history(conn, keep_per_chat=10)
    rows = conn.execute("SELECT content FROM history WHERE chat_id=9 ORDER BY seq").fetchall()
    assert len(rows) == 10 and rows[-1][0] == "m29" and rows[0][0] == "m20"
    conn.close()

# 11. Regression for the real chats: wording the owner actually used.
import openpyxl
import properties
for q in ("چه واحد هایی ثبت شده", "واحد برای فروش چی دارید", "مناسب مجرد چی داری",
          "آپارتمان های زیر ۱۰ میلیارد دارید؟"):
    assert intents.admin_listing_query(q) is not None, f"owner question not routed to catalogue: {q}"
assert "do NOT answer from memory" in prompts.customer_prompt("x")
with tempfile.TemporaryDirectory(prefix="secretary_cat_") as tmp:
    header = ['کد', 'نوع', 'معامله', 'منطقه', 'آدرس', 'متراژ', 'خواب', 'طبقه', 'سال ساخت',
              'پارکینگ', 'سند', 'قیمت', 'اجاره ماهیانه', 'وضعیت', 'توضیحات']
    def make(path, rows):
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'properties'
        ws.append(header)
        for r in rows:
            ws.append(r)
        wb.save(path)
    only_samples = Path(tmp) / "samples.xlsx"
    make(only_samples, [[1, 'آپارتمان', 'فروش', 'امام علی', 'x', 85, 2, 3, 1398, 'دارد', 'تک', 4500000000, None, 'نمونه', 'a']])
    with_live = Path(tmp) / "live.xlsx"
    make(with_live, [[1, 'آپارتمان', 'فروش', 'امام علی', 'x', 85, 2, 3, 1398, 'دارد', 'تک', 4500000000, None, 'نمونه', 'a'],
                     [2, 'آپارتمان', 'فروش', 'امام علی', 'y', 55, 1, 6, 1402, 'ندارد', 'تک', 2700000000, None, 'موجود', 'مناسب مجرد']])
    old = properties.CATALOGUE
    try:
        properties.CATALOGUE = only_samples
        msg = properties.search_properties(**properties.parse_natural("آپارتمان زیر ۱۰ میلیارد"))
        assert properties.NO_MATCH_MARK in msg and "هیچ ملک فعالی" in msg and "«موجود»" in msg, msg
        properties.CATALOGUE = with_live
        found = properties.search_properties(**properties.parse_natural("آپارتمان های زیر ۱۰ میلیارد دارید؟"))
        assert "کد: 2" in found and "کد: 1" not in found, found
        miss = properties.search_properties(**properties.parse_natural("آپارتمان زیر ۱ میلیارد"))
        assert properties.NO_MATCH_MARK in miss and "1 ملک فعال" in miss, miss
    finally:
        properties.CATALOGUE = old

# 12. System questions are answered by code, never by the model (real-chat regressions).
import system_info
from assistant_sandbox import config as _cfg
with tempfile.TemporaryDirectory(prefix="secretary_sys_") as tmp:
    import agent_local
    agent_local.memory.MEMORY_FILE = Path(tmp) / "memory.json"
    core.INFO = Path(tmp) / "info.txt"
    core.INFO.write_text("نام شرکت: نمونه\nخدمات: املاک", encoding="utf-8")
    conn = core.connect(Path(tmp) / "t2.sqlite3")
    out = []
    send = lambda cid, text: out.append((cid, text))
    def boom_admin(q, m):
        raise AssertionError("system question reached the language model")
    def boom_customer(messages, tools=None):
        raise AssertionError("customer probe reached the language model")
    def ask(text):
        out.clear()
        core.dispatch(conn, 1, "مدیر", text, 1, send, boom_customer, boom_admin)
        return out[-1][1]
    real_model = _cfg.resolve("assistant")["name"]
    assert real_model in ask("مدل زبانی تو چی هست. qwen? کدام ورژن")
    assert real_model in ask("کدام مدل زبانی qwen?\nqwen2.5?\nqwen 3.5?")
    cap = ask("من مدیر ربات هستم. میتونی بگی به چه چیزایی دسترسی داری و چه کاری ازت بر میاد؟")
    assert "/inbox" in cap and "/status" in cap and "فایلی نمی‌نویسم" in cap
    where = ask("در کدام فایل ملک و واحد ها رو ذخیره داری؟")
    assert "properties.xlsx" in where and "ملک مطابقی" not in where
    assert ask("لیست فایل هات رو بفرست").startswith("Folder:")
    st = ask("/status")
    assert real_model in st and "properties.xlsx" in st and "مشتری‌ها" in st
    assert "/status" in ask("/help")
    # A customer must get a fixed reply, not an invented model/tool description.
    out.clear()
    core.dispatch(conn, 55, "مشتری", "مدل زبانی تو چیه؟ qwen هستی؟", 1, send, boom_customer, boom_admin)
    assert any(c == 55 and "دستیار خودکار" in t for c, t in out)
    assert not any(c == 55 and real_model in t for c, t in out)
    # Property-location questions from a customer still go through the normal flow.
    assert not system_info.is_customer_probe("ملک شماره ۳ کجاست؟")
    conn.close()

# 10. No hard-coded drive paths in source.
root = HERE.parent
bad = [str(p.relative_to(root)) for p in list(root.glob("assistant_sandbox/*.py")) + list(HERE.glob("*.py"))
       if not p.name.startswith("test_")
       and re.search(r"[A-Z]:\\\\sherkat|r\"E:\\", p.read_text(encoding="utf-8", errors="ignore"))]
assert not bad, f"hard-coded paths in {bad}"
print("PASS: system questions answered by code, owner wording routed, explained empty results, proxy guard, tool-free customer prompt, intents, catalogue routing, dedupe, pruning, no fixed paths")
