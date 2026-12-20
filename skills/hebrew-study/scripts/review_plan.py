#!/usr/bin/env python3
"""Print a dated spaced-review plan in Hebrew markdown.

Usage: review_plan.py [--exam YYYY-MM-DD] [--start YYYY-MM-DD] [--topic "X ו-Y"]

Spacing follows two findings: the optimal gap grows with the time until the test (Cepeda et al. 2008:
roughly 10-20% of the retention interval for long horizons, more for a week), and items recalled once
in each of several spaced sessions are retained far better than items drilled in one sitting
(Rawson & Dunlosky, successive relearning). With no exam date the plan uses 1, 4, 10 and 21 days.
"""
import argparse
import datetime as dt

SESSION_TASKS = [
    "כרטיסיות: כל הכרטיסים שמופיעים כ'לפירעון' + חידון שלב 2 על השגיאות של הפעם הקודמת",
    "חידון שלבים 2–3 בלבד (ללא רב-ברירה) + 'הסבר בחזרה' על מושג אחד מהזיכרון",
    "כל המוקשים כשאלות + כרטיסיות 'למה'/'השוואה' בלבד",
    "סימולציית מבחן קצרה: 5 שאלות יישום מעורבות בין הנושאים, בלי להסתכל במצגות",
]


def plan_days(interval):
    if interval is None:
        return [1, 4, 10, 21]
    if interval <= 3:
        return [d for d in (1, 2) if d < interval] or [max(interval - 1, 1)]
    s1 = 1 if interval <= 60 else 2
    s2 = min(max(round(0.2 * interval), 3), 14)
    s3 = max(round(0.5 * interval), s2 + 3)
    days = [s1, s2, s3]
    final = interval - 2
    if final > s3 + 1:
        days.append(final)
    return sorted(set(d for d in days if d < interval))


def avoid_saturday(date, days_to_exam):
    """Shabbat is a poor default study day; slide to Sunday unless that lands on the exam."""
    if date.weekday() != 5:
        return date
    if days_to_exam is not None and days_to_exam <= 1:
        return date
    return date + dt.timedelta(days=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exam", default=None)
    ap.add_argument("--start", default=None, help="date of today's session (default: today)")
    ap.add_argument("--topic", default="הנושאים שנלמדו")
    args = ap.parse_args()

    start = dt.date.fromisoformat(args.start) if args.start else dt.date.today()
    exam = dt.date.fromisoformat(args.exam) if args.exam else None
    interval = (exam - start).days if exam else None
    if interval is not None and interval <= 0:
        print("תאריך המבחן כבר עבר או שהוא היום; אין מה לתכנן.")
        return
    days = plan_days(interval)
    heb_days = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]

    print(f"# תוכנית חזרות: {args.topic}")
    print()
    if exam:
        print(f"מועד המבחן: {exam.isoformat()} (עוד {interval} ימים). הרווחים גדלים ככל שהמבחן רחוק יותר, "
              f"והחזרה האחרונה נופלת יומיים לפניו.")
    else:
        print("לא צוין תאריך מבחן, אז הרווחים הם 1, 4, 10 ו-21 ימים. אם יש תאריך, הריצו שוב עם `--exam`.")
    print()
    print("| מפגש | תאריך | יום | מה עושים |")
    print("|---|---|---|---|")
    for i, d in enumerate(days, 1):
        date = start + dt.timedelta(days=d)
        date = avoid_saturday(date, (exam - date).days if exam else None)
        task = SESSION_TASKS[min(i - 1, len(SESSION_TASKS) - 1)]
        print(f"| חזרה {i} | {date.isoformat()} | {heb_days[date.weekday()]} | {task} |")
    print()
    print("כלל עצירה לכל פריט: שלוש היזכרויות נכונות בשלושה ימים שונים. פריט שנענה בביטחון גבוה ולא נכון "
          "חוזר ראשון במפגש הבא, כי שגיאות כאלה מרגישות 'ידועות' ונוטות לחזור.")


if __name__ == "__main__":
    main()
