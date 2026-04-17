# CleanCore by DemoSoft

أداة تحسين الخصوصية والأداء لـ Windows و Linux.

## الهيكل

```
cleancore/
├── main.py                        ← نقطة الدخول (GUI)
├── cli.py                         ← واجهة سطر الأوامر
├── requirements.txt
├── src/
│   ├── core/
│   │   ├── engine.py              ← المحرك الرئيسي
│   │   ├── scanner.py             ← Base classes
│   │   └── backup.py              ← Snapshot & Restore
│   ├── modules/
│   │   ├── windows/
│   │   │   ├── telemetry.py       ✅ تعطيل Telemetry
│   │   │   ├── temp_cleaner.py    ✅ حذف الملفات المؤقتة
│   │   │   ├── disk_analyzer.py   ✅ تحليل المساحة
│   │   │   ├── startup.py         ✅ إدارة برامج الإقلاع
│   │   │   ├── services.py        ✅ تعطيل الخدمات غير الضرورية
│   │   │   └── security.py        ✅ SMB, RDP, AutoRun
│   │   └── linux/
│   │       ├── temp_cleaner.py    ✅ حذف الملفات المؤقتة
│   │       ├── log_cleaner.py     ✅ تنظيف journald logs
│   │       ├── packages.py        ✅ إزالة الحزم اليتيمة
│   │       ├── performance.py     ✅ تحسين swappiness
│   │       └── security.py        ✅ Firewall, SSH, Permissions
│   ├── ui/
│   │   └── main_window.py         🔲 GUI (قادم)
│   └── utils/
│       ├── platform.py            ✅
│       ├── logger.py              ✅
│       └── reporter.py            ✅ HTML Report
└── tests/
    ├── test_temp_cleaner.py       ✅ 4 tests passing
    └── test_disk_analyzer.py      ✅
```

## التشغيل

```bash
# إعداد البيئة
python3 -m venv .venv
source .venv/bin/activate        # Linux
.venv\Scripts\activate           # Windows
pip install -r requirements.txt

# CLI
python cli.py scan               # فحص النظام
python cli.py fix --dry-run      # معاينة بدون تطبيق
python cli.py fix                # تطبيق الكل
python cli.py fix -m telemetry   # تطبيق وحدة محددة
python cli.py restore            # استعادة آخر نسخة

# Tests
python -m pytest tests/ -v
```

## المشاكل المعالجة

| # | المشكلة | الوحدة | المنصة |
|---|---------|--------|--------|
| W-01 | Telemetry | telemetry | Windows |
| W-06 | Temp Files | temp_cleaner | Windows |
| W-07/08/09 | Disk Bloat | disk_analyzer | Windows |
| W-10 | Startup Programs | startup | Windows |
| W-11/14 | Unnecessary Services | services | Windows |
| W-16/17/18 | SMB, RDP, AutoRun | security | Windows |
| L-02/05 | Temp & Cache | temp_cleaner | Linux |
| L-02 | Journal Logs | log_cleaner | Linux |
| L-03 | Orphan Packages | packages | Linux |
| L-01 | Swappiness | performance | Linux |
| L-12/14/15 | Firewall, SSH, Perms | security | Linux |
