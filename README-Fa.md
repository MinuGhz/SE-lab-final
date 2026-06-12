# پایش میرورهای بسته‌های نرم‌افزاری ایران

[![English README](https://img.shields.io/badge/README-English-2563eb)](README.md)
[![راهنمای فارسی](https://img.shields.io/badge/README-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-0f8f9d)](README-Fa.md)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQLite-default-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![pytest](https://img.shields.io/badge/tests-pytest-green?logo=pytest&logoColor=white)](tests/)

این پروژه یک سامانه کامل **رابط گرافیکی وب + ابزار خط فرمان** برای پایش و رتبه‌بندی میرورهای بسته‌های نرم‌افزاری ایران است. سرویس‌های `PyPI/pip`، `npm`، `Debian`، `Ubuntu` و `Docker` را بررسی می‌کند و نتیجه را در یک داشبورد فارسی راست‌به‌چپ، API و CLI نمایش می‌دهد.

سازنده: **MinooGhandriz** / **مینو قندریز**

## ویژگی‌های شاخص

| بخش | قابلیت | ارزش پروژه |
| --- | --- | --- |
| داشبورد فارسی RTL | کارت‌های KPI، جدول رتبه‌بندی، لاگ رنگی، progress bar و وضعیت آنلاین/آفلاین. | پروژه را برای ارائه دانشگاهی واضح و حرفه‌ای می‌کند. |
| CLI کامل | دستورهای `setup`، `serve`، `seed`، `scan`، `rank` و `test`. | نشان می‌دهد پروژه فقط UI نیست و قابلیت automation دارد. |
| Probe واقعی | بررسی مسیرهای مخصوص هر سرویس مثل `/simple/pip/`، `/-/ping`، `Release` و `/v2/`. | سلامت واقعی mirror را در مسیر کاربردی همان package manager می‌سنجد. |
| اسکن سراسری زنده | اسکن در backend ادامه پیدا می‌کند، با تغییر tab متوقف نمی‌شود و جدول live آپدیت می‌شود. | رفتار حرفه‌ای برای یک ابزار مانیتورینگ. |
| رتبه‌بندی شفاف | امتیاز بر اساس دسترس‌پذیری، تاخیر، دانلود و تازگی مخزن. | معیارها قابل دفاع و قابل توضیح هستند. |
| تب گزارش‌ها | خلاصه مدیریتی، تحلیل سرویس‌ها، نکات قابل ارائه، چاپ، خروجی CSV، JSON و Markdown. | داده خام را به گزارش قابل تحویل تبدیل می‌کند. |
| نمودار تاخیر زنده | با دکمه `تاخیر زنده` فعال می‌شود و بازه پیش‌فرض آن ۵ ثانیه است. | قابلیت observability زنده به پروژه اضافه می‌کند. |
| هشدار timeout | اگر mirror در زمان استاندارد پاسخ ندهد، popup نمایش داده می‌شود. | خطاهای شبکه پنهان نمی‌شوند. |
| تست‌ها | تست برای رتبه‌بندی، probeها، API، CLI و fixtureها. | کیفیت و اطمینان پروژه را بالا می‌برد. |

## نحوه کار

```mermaid
flowchart LR
    A["Seed میرورها"] --> B["اجرای اسکن از GUI یا CLI"]
    B --> C["Probe مخصوص هر سرویس"]
    C --> D["ذخیره ProbeRun و ProbeResult"]
    D --> E["رتبه‌بندی با امتیاز"]
    E --> F["داشبورد و گزارش‌ها"]
    E --> G["خروجی CLI"]
    D --> H["لاگ ساختاریافته"]
```

## راهنمای تصویری

> **نکته شبکه:** یک اسکن کامل بیش از ۳۹ endpoint را بررسی می‌کند و سرعت دانلود واقعی را اندازه‌گیری می‌کند.
> حداقل **۳۰۰ مگابیت بر ثانیه** اتصال توصیه می‌شود — تمام میرورهای ایرانی این ظرفیت را دارند.
> با اتصال کندتر، اسکن کامل ممکن است تا **۱ دقیقه** طول بکشد.

### داشبورد — رتبه‌بندی Debian

![داشبورد — فیلتر Debian](docs/screenshots/01-dashboard-debian.png)

داشبورد اصلی تمام میرورهای Debian را بر اساس امتیاز ترکیبی رتبه‌بندی می‌کند. کارت‌های KPI سریع‌ترین میرور، میانگین تاخیر و درصد دسترس‌پذیری را نمایش می‌دهند. تب «همه» نتایج همه سرویس‌ها را یکجا نشان می‌دهد.

### پیشرفت اسکن زنده

![اسکن در حال انجام](docs/screenshots/02-dashboard-scan-progress.png)

با کلیک روی «رتبه‌بندی همه» یک اسکن سراسری شروع می‌شود. نوار پیشرفت به‌صورت زنده آپدیت می‌شود و تعداد endpoint های بررسی‌شده را نمایش می‌دهد. اسکن در backend ادامه پیدا می‌کند و با تغییر تب متوقف نمی‌شود.

### نمودار تاخیر زنده

![نمودار تاخیر زنده](docs/screenshots/03-live-latency-chart.png)

با فشردن «تاخیر زنده» نمونه‌برداری هر ۵ ثانیه شروع می‌شود و میانگین تاخیر هر میرور را در طول زمان رسم می‌کند. بازه نمونه‌برداری قابل تنظیم است. با «توقف تاخیر زنده» می‌توان آن را متوقف کرد.

### فیلتر سرویس و هشدار timeout

![فیلتر Ubuntu با هشدارهای timeout](docs/screenshots/04-dashboard-ubuntu-toasts.png)

با تغییر به تب Ubuntu، میرورها بر اساس نتایج probe مخصوص Ubuntu رتبه‌بندی می‌شوند. میرورهایی که در زمان استاندارد پاسخ ندهند، یک popup هشدار نمایش می‌دهند — خطاهای شبکه هرگز پنهان نمی‌شوند.

### گزارش‌ها — همه سرویس‌ها

![گزارش‌ها — همه سرویس‌ها](docs/screenshots/05-reports-all-services.png)

تب گزارش‌ها خلاصه مدیریتی کاملی نشان می‌دهد: بهترین میرور، درصد آنلاین، میانگین تاخیر، نمودار دسترس‌پذیری هر سرویس و نکات قابل ارائه. خروجی CSV، JSON، Markdown و چاپ مرورگر در دسترس است.

### کارت‌های وضعیت میرورها

![کارت‌های وضعیت میرورها](docs/screenshots/06-mirrors-cards.png)

صفحه میرورها هر mirror را به صورت یک کارت نمایش می‌دهد که شامل وضعیت آنلاین/آفلاین، آخرین پیام خطا و لینک تأیید endpoint است که با کلیک، وب‌سایت میرور را برای بررسی دستی باز می‌کند.

### لاگ‌های ساختاریافته

![لاگ‌های ساختاریافته](docs/screenshots/07-logs-structured.png)

صفحه لاگ‌ها یک گزارش رنگی و ساختاریافته از هر مرحله probe نمایش می‌دهد: اطلاع (سبز)، هشدار (زرد)، خطا (قرمز)، جزئیات (آبی). هر ردیف شامل زمان، نام میرور، سطح و پیام است.

### خروجی CSV

![خروجی CSV](docs/screenshots/08-csv-export.png)

خروجی CSV یک جدول تمیز با ستون‌های rank، provider، service، status، latency_ms، download_kbps، upload (N/A به‌عمد)، freshness_seconds، score و base_url تولید می‌کند.

### CLI — حالت headless برای سرور

![اسکن CLI](docs/screenshots/09-cli-scan.png)

![خروجی رتبه‌بندی CLI](docs/screenshots/10-cli-rank.png)

![پیشرفت CLI](docs/screenshots/11-cli-progress.png)

نیازی به مرورگر نیست. کل سیستم مانیتورینگ از ترمینال اجرا می‌شود — مناسب برای سرورها، cron job و اتوماسیون اسکریپتی. با نصب `rich`، اسکن‌ها با نوار پیشرفت رنگی، وضعیت آنلاین/آفلاین هر endpoint و جدول رتبه‌بندی نهایی نمایش داده می‌شوند.

## راه‌اندازی سریع

```powershell
python -m pip install -r requirements.txt
python run.py setup
python run.py serve
```

سپس باز کنید:

```text
http://127.0.0.1:8000
```

Docker لازم نیست. پایگاه داده پیش‌فرض SQLite است و فایل `.env` واقعی اجباری نیست.

## دستورهای CLI

```powershell
python run.py setup
python run.py serve
python run.py seed
python run.py scan --service all
python run.py scan --service ubuntu
python run.py scan --service all --loop --interval 3600
python run.py rank --service docker
python run.py test
```

در CLI، اسکن‌ها با progress bar رنگی و وضعیت endpointها نمایش داده می‌شوند.

## نکات مهم GUI

- اگر نتیجه قبلی وجود نداشته باشد، با باز شدن داشبورد اولین اسکن خودکار شروع می‌شود.
- اسکن global است و با تغییر tab متوقف نمی‌شود.
- جدول رتبه‌بندی در زمان اسکن live آپدیت می‌شود.
- رتبه‌بندی همیشه از بالاترین امتیاز مرتب می‌شود.
- برای timeoutها popup هشدار نمایش داده می‌شود.
- نمودار تاخیر زنده در ابتدا غیرفعال است و با `تاخیر زنده` روشن می‌شود.
- تب گزارش‌ها خروجی‌های CSV، JSON، Markdown و چاپ آماده ارائه دارد.

## API

```http
GET  /api/mirrors/?service=all
POST /api/runs/
GET  /api/runs/status/?service=all
GET  /api/runs/latest/?service=all
GET  /api/latency/sample/?service=all
GET  /api/settings/
POST /api/settings/
```

## فرمول امتیازدهی

| معیار | وزن |
| --- | ---: |
| دسترس‌پذیری | ۴۰٪ |
| تاخیر | ۲۵٪ |
| سرعت دانلود | ۲۵٪ |
| تازگی مخزن | ۱۰٪ |
| سرعت آپلود | ۰٪ |

میرور آفلاین همیشه امتیاز `0` می‌گیرد. آپلود به صورت `N/A` نمایش داده می‌شود، چون میرورهای عمومی بسته‌های نرم‌افزاری مقصد آپلود کلاینت نیستند. این یک تصمیم درست و قابل دفاع در طراحی probe است.

## مستندات

- [English README](README.md)
- [معماری پروژه](docs/architecture.md)
- [منابع میرورها](docs/mirrors.md)

## اجرای تست‌ها

```powershell
python run.py test
```

## چرا این پروژه برای ارائه قوی است؟

این پروژه فقط یک صفحه نمایشی نیست. یک سامانه مانیتورینگ واقعی با مدل داده، seed قابل تکرار، probeهای مخصوص هر سرویس، progress زنده، گزارش قابل خروجی، CLI قابل automation، مستندات دوزبانه و تست‌های رفتاری است. همین ترکیب باعث می‌شود پروژه از نظر مهندسی، ارائه بصری و دفاع دانشگاهی قوی باشد.
