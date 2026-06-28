# AquaWash Backend

واجهة برمجة تطبيقات أكواواش (جانغو).

## الصلاحيات

مصدر الصلاحيات: `shared/permissions.json`

```bash
python manage.py seed_demo   # يزرع الصلاحيات والأدوار والبيانات التجريبية
```

مزامنة الواجهة (من مجلد aquawash-frontend):

```bash
pnpm sync:permissions
```

## النشر على ريلواي

### ١. قاعدة البيانات

1. أضف خدمة **MySQL** في مشروع ريلواي
2. اربطها بخدمة الخادم — ريلواي يضبط تلقائياً: `MYSQLHOST`, `MYSQLPORT`, `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLDATABASE`

### ٢. متغيرات الخادم

| المتغير | القيمة |
|---------|--------|
| `DEBUG` | `False` |
| `SECRET_KEY` | سلسلة عشوائية طويلة |
| `ALLOWED_HOSTS` | `localhost,.railway.app` |
| `CORS_ALLOWED_ORIGINS` | رابط الواجهة العام، مثل `https://your-frontend.up.railway.app` |
| `SEED_DEMO` | `true` للنشر الأول فقط، ثم `false` |

### ٣. ماذا يحدث عند التشغيل؟

سكربت `docker-entrypoint.sh` يقوم تلقائياً بـ:

1. `migrate` — تحديث جداول قاعدة البيانات
2. `seed_demo` — إذا `SEED_DEMO=true` (صلاحيات، أدوار، فروع، مستخدمين تجريبيين)
3. تشغيل **Gunicorn** على المنفذ الذي يحدده ريلواي

### ٤. فحص الصحة

```
GET /api/health/
```

### ٥. اختبار محلي بالدوكر

```bash
docker compose up --build
```

يفتح الخادم على `http://localhost:8000` مع قاعدة بيانات محلية.

## التطوير المحلي (بدون دوكر)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
