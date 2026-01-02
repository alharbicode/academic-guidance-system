# Academic Guidance System (Django)

منصة إرشاد أكاديمي للطلاب تساعدهم باختيار التخصص الجامعي الأنسب بناءً على:
- المعدل
- أسئلة ديناميكية من بنك الأسئلة
- نظام توصية ذكي (Rule-based AI)

## Features
- لوحة تحكم Django Admin + إحصائيات ورسوم
- تسجيل/دخول للطلاب
- اختبار ميول ديناميكي (10 أسئلة)
- نتيجة + نسبة توافق + Top3 + رسم بياني
- استعراض التخصصات + تفاصيل تخصص
- طباعة/حفظ PDF للنتيجة

## Tech
- Django 6
- SQLite
- Chart.js
- Custom Templates + CSS

## Run locally
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
