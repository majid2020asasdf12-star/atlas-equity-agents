# ATLAS: Equity Analysis Agents

## About (English)

**The problem:** Analyzing a stock means looking at trend, risk and valuation at the same time.

**What I built:** A local research prototype where several small "agents" each analyze one side of a stock and a coordinator combines their views. It runs with sample data and no API keys. Keys, if used, come only from environment variables.

**Tools:** Python, JavaScript, HTML/CSS

**Result:** 12 automated tests pass. Not a broker or trading bot.

**How to run:** See the instructions below.

> Built with the help of AI tools. I reviewed the code, ran the tests and checked the numbers myself.

---

## Details

### ATLAS — Adaptive Equity Intelligence

Local research prototype for equity analysis, not a broker or trading bot. Python 3.10+ and a modern browser. Default mode runs without dependencies or API keys. UI is English; Arabic quickstart below.

## تشغيل على Windows
1. فك ضغط الملف كاملاً إلى مجلد مستقل.
2. شغّل `START_WINDOWS.bat` (يتطلب Python 3.10 أو أحدث). أو من الطرفية: `python app.py`.
3. افتح `http://127.0.0.1:8765` إذا لم يفتح المتصفح تلقائياً.
4. جرّب Synthetic demo ثم High-risk market واضغط Run research. لاحظ أن التوجيه يفعّل Stress scenarios فقط عندما تظهر إشارة تصعيد. البيانات التجريبية مصطنعة بالكامل، لا تمثل سهماً حقيقياً.
5. للبيانات الفعلية: شغّل `INSTALL_LIVE_WINDOWS.bat` مرة واحدة، أعد تشغيل البرنامج، اختر Market data (Yahoo)، ثم رمز مثل AAPL أو MSFT أو 2222.SR. اختر مؤشر مقارنة مناسب لنفس العملة والسوق. البيانات يومية وقد تكون متأخرة. لا تُستبدل البيانات الحقيقية المفقودة ببيانات وهمية.
6. CSV: ملف بعمودي Date وClose أو Adj Close، وVolume اختياري. أدخل العملة والرمز. مثال في `sample_prices.csv` (مصطنع؛ عند الاستيراد يعامل كملف مستخدم غير موثق). استخدم البيانات اليومية المعدلة عند الإمكان.
7. Export evidence يحفظ تقرير JSON مع الحسابات والبيانات وسجل التنفيذ والتحذيرات.

## تفعيل وكيلَي الذكاء الاصطناعي الاختياريين
الوضع الافتراضي يستخدم وحدات حسابية حتمية وتوجيهًا قائمًا على قواعد، وليس نموذجًا لغويًا. عند إعداد النموذج، تظهر إمكانية تفعيل LLM research + critique. الوكيلان يفسران الأدلة ويقدمان مراجعة نقدية، دون صلاحية تداول أو وصول مباشر للملفات. المراجعة لا تضمن صحة الاستنتاجات؛ التحقق الهيكلي من معرفات الأدلة ليس تحققاً من صحة الادعاء.

**Ollama (local, optional):** install Ollama and pull a model that fits your hardware. Example in PowerShell, after installing `qwen2.5:7b`:
```powershell
ollama pull qwen2.5:7b
$env:ATLAS_LLM='ollama'
$env:ATLAS_MODEL='qwen2.5:7b'
python app.py
```
**OpenAI (optional, paid API):** provide your own API key as an environment variable, never in code or a committed file. Choose an available Chat Completions model supporting JSON mode.
```powershell
$env:ATLAS_LLM='openai'
$env:ATLAS_MODEL='gpt-4o-mini'
# Set OPENAI_API_KEY securely in the current environment before starting.
python app.py
```
Only evidence aggregates and limitations are sent to the selected model; don't enable external AI for confidential data. Provider failure retains deterministic output. No key is bundled. The subscription to ChatGPT is separate from API billing.

## Architecture
`app.py` local loopback HTTP server → `engine.py` data validation → parallel technical/risk/fundamental/relative specialists → rule-based adaptive router → conditional historical bootstrap + frozen-rule strategy lab → evidence audit → optional LLM interpreter and skeptical reviewer. `index.html`, `style.css`, `ui.js` are dependency-free UI. No database, no trading access, no autonomous self-training, no persistent API keys.

## Methods and limitations
- Technical: daily adjusted closes where available; SMA 20/50/200, Wilder RSI 14; 21/63 session returns. No intraday execution.
- Risk: annualized sample standard deviation (252 sessions), peak-to-trough drawdown, historical 95% VaR/CVaR (loss floors at zero). The 252-session assumption is approximate and exchange-specific calendars are not checked.
- Fundamentals: optional Yahoo Finance snapshot fields; timing varies. Verify issuer filings, currencies and sector-specific valuation before using. No DCF, earnings transcript analysis, or independently verified current news.
- Relative: date intersection, beta, correlation and return spread; no FX normalization; choose a suitable benchmark.
- Stress: 1,200 resamples of four five-day historical return blocks; a hypothetical 20-session distribution, not a calibrated probability forecast. Assumes observed blocks are representative.
- Strategy: fixed SMA 50/200 rule, historical final ~30% after warmup; signal uses close t-2, executes close t-1, earns return to close t. 10 bps per turnover, no terminal liquidation, taxes, borrowing or cash yield. No claim of profitability, no walk-forward parameter search, no survivorship correction. A single ticker backtest cannot establish an investment edge.
- Router thresholds are heuristics (annual volatility >25%, drawdown <−15%, downtrend, extreme RSI or data caveat); not optimized or calibrated.
- Yahoo/yfinance is unofficial, potentially rate-limited; review provider terms before commercial use. Do not expose this development server publicly. Production requires authentication, licensed data, operational hardening, monitoring, independent validation and regulatory review.

## Verification
`python -m unittest -v test_engine.py` — deterministic unit tests, including synthetic routing, data validation, RSI/risk, missing data, no silent fallback, backtest costs, and mocked optional model calls. Live market feed and actual model calls require user-side network/credentials and have not been verified end-to-end in the build environment.

## References
- https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
- https://developers.openai.com/api/docs/guides/structured-outputs
- https://docs.ollama.com/api/chat
