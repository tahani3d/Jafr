# Jafr Android

این پروژه نسخه اندرویدی برنامه محاسبات جفر است. رابط دسکتاپ Tkinter با Kivy جایگزین شده و منطق محاسباتی فایل پایتون مبنا بازنویسی شده است.

## ساخت APK در GitHub

1. یک Repository جدید در GitHub بسازید.
2. تمام محتویات این ZIP را در ریشه Repository آپلود کنید.
3. وارد زبانه **Actions** شوید.
4. Workflow با نام **Build Jafr APK** را اجرا کنید (یا پس از Push به شاخه main به صورت خودکار اجرا می‌شود).
5. پس از پایان موفق، در بخش Artifacts فایل `Jafr-Android-APK` را دانلود کنید.
6. ZIP مربوط به Artifact را باز کنید و APK را روی گوشی نصب کنید.

## نکات

- این پروژه برای ساخت APK اندروید با GitHub Actions آماده شده است؛ فایل APK از قبل داخل ZIP قرار ندارد.
- اولین ساخت ممکن است چند دقیقه طول بکشد.
- خروجی محاسبات در جدول قابل مشاهده و با دکمه «کپی نتیجه» قابل کپی است.
- برای نمایش بهتر حروف فارسی از `arabic-reshaper` و `python-bidi` استفاده شده است.
- ورودی‌های فاقد حروف پشتیبانی‌شده نادیده گرفته می‌شوند. حروف گ، چ، پ و ژ به معادل‌های تعریف‌شده در برنامه تبدیل می‌شوند.


## Android compatibility

Minimum Android API is set to 24 (Android 7.0) to avoid the known pwritev declaration/API-level issue while compiling Python remote debugging support.
