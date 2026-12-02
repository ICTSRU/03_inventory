# التحديث التلقائي — Automated Update (GitHub → Apps Script)

كل `push` إلى فرع `main` يشغّل `.github/workflows/deploy-apps-script.yml`:

| # | المرحلة / Stage | عند الفشل / On failure |
|---|---|---|
| 1 | تطابق رقم الإصدار في كل الملفات + سجل CHANGELOG (`scripts/check_version.py`) | يتوقف — لا نشر |
| 2 | اختبارات الخادم `tests/server.test.js` | يتوقف — لا نشر |
| 3 | اختبارات المتصفح `tests/browser_test.py` | يتوقف — لا نشر |
| 4 | سحب المشروع الحي: الاحتفاظ بـ `appsscript.json` كما هو، والتوقف إن وُجد ملف في المشروع غير موجود في `apps-script/` | يتوقف — لا يُحذف شيء |
| 5 | `clasp push` ثم `clasp deploy --deploymentId` على **نفس النشر** | رابط `/exec` لا يتغير |

يمكن أيضًا التشغيل يدويًا: **Actions ▸ Test & deploy to Apps Script ▸ Run workflow**.

## الإعداد لمرة واحدة / One-time setup (≈10 دقائق)

### 1) تفعيل Apps Script API
افتح <https://script.google.com/home/usersettings> بحساب المالك وفعّل **Google Apps Script API**.

### 2) إنشاء بيانات الدخول (على جهازك)
```bash
npm install -g @google/clasp@2.4.2
clasp login            # سجّل بحساب m.elmahdy@sr.edu.sa
```
ينشئ الملف `~/.clasprc.json` (على Windows: `C:\Users\<you>\.clasprc.json`). انسخ **محتواه كاملًا**.

### 3) معرّف المشروع والنشر
- **SCRIPT_ID:** محرر Apps Script ▸ ⚙️ Project Settings ▸ Script ID.
- **DEPLOYMENT_ID:** Deploy ▸ Manage deployments ▸ النشر الحالي ▸ Deployment ID (يبدأ بـ `AKfycb…`، وهو نفسه الموجود في رابط `/exec`).

### 4) إضافة الأسرار في GitHub
المستودع ▸ **Settings ▸ Secrets and variables ▸ Actions ▸ New repository secret**:

| الاسم / Name | القيمة / Value |
|---|---|
| `CLASPRC_JSON` | محتوى `~/.clasprc.json` كاملًا |
| `SCRIPT_ID` | معرّف المشروع |
| `DEPLOYMENT_ID` | معرّف النشر الحالي |

بدون هذه الأسرار تعمل الاختبارات ويُتخطّى النشر بتحذير، دون فشل.

## دورة التحديث بعد الإعداد / Release flow
1. عدّل الملفات وارفع رقم الإصدار في كل المواضع (القاعدة: رقم واحد بعد الفاصلة، بعد x.9 يأتي (x+1).0).
2. أضف قسم `## vX.Y` في أعلى `CHANGELOG.md`.
3. `push` إلى `main` ← اختبار ثم نشر تلقائي. النتيجة في تبويب **Actions**.

## حدود يجب معرفتها / Known limits
- **الصلاحيات الجديدة لا تُمنح تلقائيًا.** إذا استخدم الكود خدمة Google جديدة (بريد، Drive، تقويم…) فافتح المحرر مرة واحدة ▸ Run لأي دالة ▸ Allow. هذا قيد أمني من Google ولا يمكن أتمتته.
- **أمان المفتاح:** `CLASPRC_JSON` يمنح صلاحية على مشاريع Apps Script لحساب المالك. المستودع **عام**: الأسرار لا تظهر للزوار ولا لطلبات الدمج من الـ forks، لكن قيّد صلاحية الكتابة على المستودع، وألغِ المفتاح من <https://myaccount.google.com/permissions> عند الشك ثم أعد `clasp login`.
- `clasp push` يستبدل كل ملفات المشروع؛ لذلك المرحلة 4 توقف النشر إن كان في المشروع الحي ملف غير موجود في المستودع.
