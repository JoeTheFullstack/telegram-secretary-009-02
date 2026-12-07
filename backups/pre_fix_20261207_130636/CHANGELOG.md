# تغییرات — ۶ دسامبر ۲۰۲۶ (۱۵ آذر ۱۴۰۵)

مبنا: `E:\sherkat2_portable_fixed-4 ChatGPT+claude patch\sherkat2`
کدهای قدیمی در `E:\sherkat` و کپی Downloads دیگر مبنا نیستند.

## ۱. توقف ربات دیگر مدل را تخلیه نمی‌کند

**قبل:** `panel.on_stop` و `panel.on_close` هر دو `supervisor.unload_ollama_models()`
را صدا می‌زدند؛ یعنی بستن پنجره یا Stop، مدل را از RAM/VRAM بیرون می‌کرد.

**حالا:** Stop فقط پروسهٔ `bot.py` را می‌بندد و در لاگ می‌نویسد که مدل در حافظه
مانده است. بستن پنجره هم مدل را تخلیه نمی‌کند. تخلیه فقط با دکمهٔ جدید
**Unload model** یا هنگام تغییر مدل انجام می‌شود.

فایل‌ها: `telegram_secretary/panel.py`

## ۲. چرخهٔ امن تغییر مدل

ترتیب جدید در `Save and restart` وقتی مدل عوض شده باشد:

1. توقف ربات (درخواست جاری تمام می‌شود؛ `BotProcess.stop` تا پایان صبر می‌کند)
2. تخلیهٔ مدل قبلی با `ollama stop MODEL` — اگر CLI نبود، `keep_alive=0` روی API
3. تأیید با `/api/ps` (و معادل `ollama ps`)
4. گزارش RAM و VRAM قبل/بعد + تعداد مدل‌های مقیم
5. لود مدل جدید (تأیید با `/api/ps`)
6. نوشتن `config.env` و اجرای دوبارهٔ ربات

اگر تخلیه شکست بخورد: تنظیمات تغییر نمی‌کند، ربات با مدل قبلی برمی‌گردد و
خطای واقعی در پنل و لاگ نشان داده می‌شود. حافظهٔ آزادشده هرگز ادعا نمی‌شود
مگر با اندازه‌گیری.

نام مدل فقط از `config.env` / `config.py` خوانده می‌شود؛ fallbackهای
hard-code مثل `hermes-gpu8k:latest` حذف شدند (اگر تنظیمات خوانده نشود، پنل
خطا می‌دهد نه اینکه مدلی حدس بزند).

لود مدل جدید با `num_ctx` و `keep_alive` همان پروفایلِ همان مدل انجام می‌شود.
اندازه‌گیری واقعی: `qwen2.5:1.5b` بدون `num_ctx` با ctx پیش‌فرض ۳۲k روی
۲۱۷۵ MB و ۲۷٪ GPU می‌نشست؛ با ctx=4096 پروفایل به ۱۳۲۸ MB و ۴۵٪ GPU رسید.

فایل‌ها: `telegram_secretary/supervisor.py` (`loaded_models`, `model_is_loaded`,
`wait_until_unloaded`, `memory_snapshot`, `format_memory`, `unload_model`,
`load_model`)، `telegram_secretary/panel.py` (دکمهٔ Unload، اجرای غیرمسدودکننده
با `_run_bg`، به‌روزرسانی حالت)

## ۳. تست دیگر در پوشهٔ پروژه فایل نمی‌سازد

`test_assistant.py` فایل `_hdr_test.xlsx` را داخل `assistant_sandbox/` می‌ساخت.
حالا در پوشهٔ موقت همان تست ساخته می‌شود و `a.ROOT` فقط برای همان بلوک به پوشهٔ
موقت اشاره می‌کند (چون `read_excel` فقط مسیرهای داخل ROOT را می‌پذیرد)، سپس
برگردانده می‌شود. یک assert هم اضافه شد که فایل در پوشهٔ پروژه نمانده باشد.

فایل‌ها: `assistant_sandbox/test_assistant.py`

## ۴. فهرست املاک واقعی (رشت) و ستون‌های تازه

- ۱۲ ردیف نمونه/فیک حذف شد؛ ۴ ملک واقعی از دیوار جای آن‌ها نشست.
- ستون‌های تازه: **شهر**، **اتاق** (جدا از خواب)، **قیمت هر متر**.
- ملک تجاری: `اتاق=2` و `خواب` **خالی** (نه صفر).
- `properties.py`: alias و فیلتر `city` / `min_rooms`، نمایش شهر/اتاق/قیمت هر متر،
  تشخیص «رشت» و «N اتاق» و واژه‌های تجاری/کلینیک/مطب در `parse_natural`.
- شیت `راهنما` به‌روز شد.

فایل‌ها: `telegram_secretary/properties.xlsx` (بکاپ قبلی در
`backups/pre_rasht_*`)، `telegram_secretary/properties.py`

## ۵. پاک‌سازی داده‌های آزمایشی

`secretary.sqlite3` (۱ مشتری، ۱۲۳ پیام، ۵ update)، `memory.json` (یادداشت
آزمایشی Acme) و `assistant_session.json` پاک شدند. نسخهٔ قبلی در
`backups/pre_reset_*` نگه داشته شد. دیتابیس با اسکیمای خالی بازسازی شد.

## ۶. پنجرهٔ «فعالیت ابزارها و فایل‌ها»

- `assistant_sandbox/activity.py`: هر فراخوانی ابزار در
  `logs/tool_events.jsonl` ثبت می‌شود (ابزار، آرگومان‌ها، مسیر مطلق فایل،
  مدت، موفق/خطا، خلاصهٔ نتیجه). خطای لاگ هرگز پاسخ را خراب نمی‌کند.
- `assistant.run_tool` این لاگ را پر می‌کند؛ ابزار ناشناخته هم ثبت می‌شود
  (نشان می‌دهد مدل چه چیزی صدا زده).
- `tools/activity_window.py`: پنجرهٔ جدا و مستقل از پنل با جدول زنده، فیلتر
  متنی، «فقط خطاها»، توقف/ادامه، پاک‌کردن نمایش و جزئیات JSON هر فراخوانی.

## ۷. بسته‌بندی و Git

- `.gitignore` ریشه: توکن، دیتابیس، حافظه، لاگ‌ها، `backups/`، `__pycache__`.
- `requirements.txt` با نسخه‌های واقعاً نصب‌شده (ollama 0.6.3، pandas 3.1.1،
  openpyxl 3.1.5). tkinter جزو پایتون است و در فایل توضیح داده شده.
- `README.md` ریشه: نصب، اجرا، تست، بکاپ، انتقال، بازیابی، تغییر مدل.

## تست‌هایی که اجرا شد

| تست | نتیجه |
|---|---|
| `assistant_sandbox/test_assistant.py` | PASS (بدون فایل اضافه در پروژه) |
| `telegram_secretary/test_bot.py` | PASS |
| `telegram_secretary/test_architecture.py` | PASS |
| `telegram_secretary/test_portability.py` | PASS |
| `telegram_secretary/test_properties.py` | PASS |
| پنل (پنجرهٔ مخفی، بدون کلیک) | PASS — دکمه‌ها موجود، بستن پنجره چیزی را تخلیه نمی‌کند |
| چرخهٔ واقعی مدل روی Ollama | PASS — لود hermes (1231MB/100% GPU) → `ollama stop` → VRAM صفر |
