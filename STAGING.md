# Staging — شهر تجريبي

فرع `staging` للنشر على ريلواي والاختبار لمدة شهر قبل الإنتاج.

## الفروع

| الفرع | الاستخدام |
|-------|-----------|
| `staging` | ريلواي — اختبار المستخدم |
| `main` | الإنتاج لاحقاً (بعد الموافقة النهائية) |

## ريلواي — الخادم

1. مشروع ريلواي → خدمة `aquawash-backend`
2. **Settings → Source → Branch:** `staging`
3. أضف **MySQL** واربطه بالخدمة
4. المتغيرات:

```
DEBUG=False
SECRET_KEY=<سلسلة-عشوائية-طويلة>
ALLOWED_HOSTS=localhost,.railway.app
CORS_ALLOWED_ORIGINS=https://<رابط-الواجهة>.up.railway.app
SEED_DEMO=true
```

5. تحقق: `GET /api/health/` → `"status": "ok"`

## حسابات التجربة (بعد seed_demo)

| المستخدم | كلمة المرور | الدور |
|----------|-------------|-------|
| demo | demo | مدير |
| cashier1 | cashier1 | كاشير |
| holder1 | holder1 | حامل |

## بعد شهر الاختبار

1. دمج `staging` → `main`
2. نشر الإنتاج من `main`
3. `SEED_DEMO=false`
4. تغيير كلمات المرور التجريبية
5. إدخال بيانات الفروع والعملاء الحقيقية
