<div dir="rtl">

# מורה פרטי בעברית שלומד אותך

סקיל ל-Claude שמלמד חומר של קורס מתוך המצגות והסיכומים שלך, בשיחה ולא בסיכום ארוך: מקטע קצר, שאלה אחת, משוב, ושוב.

כל מפגש נשמר בפרופיל למידה אישי, כך שהמורה מתאים את עצמו אליך יותר בכל פעם: כמה טקסט, כמה תרשימים, כמה שאלות, באיזה קצב ובאיזו לשון פנייה.

## למה זה עובד

השיטה בנויה על מה שהמחקר בלמידה מראה שעובד, ולא על קריאה חוזרת של מצגות:

- **שליפה מהזיכרון:** כל הודעה נגמרת בשאלה, כי לענות מלמד יותר מלקרוא.
- **ניחוש לפני הסבר:** טעות בהתחלה מכינה את הראש להסבר שבא אחריה.
- **רמזים לפני תשובות:** קודם שאלה מכוונת, ורק אחר כך התשובה עצמה.
- **תרשים ליד המילים:** כשיש תהליך, שכבות או מעבר בין מצבים.
- **הסבר במילים שלך:** כל שלושה מושגים, כדי לגלות את הפער האמיתי.
- **חזרה מרווחת:** תוכנית חזרות לפי תאריך המבחן.

המקורות המחקריים נמצאים בקובץ `skills/hebrew-study/references/pedagogy.md`.

## מתאים את עצמו אליך

בפעם הראשונה המורה שואל שלוש שאלות קצרות (אפשר לדלג): איך לפנות אליך, מה עוזר לך ללמוד, ומה כבר מוכר לך.

במהלך המפגש הוא שם לב למה שעובד: אם עונים נכון יותר אחרי תרשימים, יהיו יותר תרשימים. אם מקטעים ארוכים מפילים, הם יתקצרו. אם החומר נקלט מהר, השאלות יקשו.

בקשה ישירה ("פחות טקסט", "עוד ציורים", "עוד שאלות") משנה את ההגדרה מיד.

בסוף כל מפגש מתעדכן הקובץ `learner-profile.md`, שכתוב בעברית ושייך לך: אפשר לקרוא ולערוך אותו.

## מה מקבלים

- **מפגש למידה:** "תלמד אותי X ו-Y ממצגות 1-3".
- **מצב בחינה:** "תבחני אותי על פרק 2", בלי חומר חדש.
- **סיכום מפגש:** מה כבר יושב, מה לשאול שוב ואיזה הרגל לשנות.
- **דף כרטיסיות וחידון:** קובץ HTML אחד שנפתח בדפדפן ושומר התקדמות.
- **תוכנית חזרות:** לפי תאריך המבחן.

## התקנה

### ב-Claude (אתר, אפליקציית דסקטופ)

1. מורידים את `hebrew-study.zip` מעמוד ה-[Releases](https://github.com/TomerTasa100/hebrew-study/releases/latest).
2. ב-Claude נכנסים לעמוד Plugins, לוחצים Add ובוחרים Upload plugin.
3. בוחרים את הקובץ.

צריך שהרצת קוד ויצירת קבצים יהיו מופעלות בהגדרות.

### ב-Claude Code

</div>

```bash
claude plugin marketplace add TomerTasa100/hebrew-study
claude plugin install hebrew-study@tomertasa
```

<div dir="rtl">

## איך משתמשים

מצרפים את המצגות (PDF, PowerPoint, Word או Markdown) וכותבים, למשל:

- "תלמד אותי תהליכונים וסנכרון ממצגות 3 ו-4"
- "יש לי מבחן ב-20 לינואר, תבחן אותי על פרק 2"

בסוף המפגש מקבלים שני קבצים: `session-log.md` (איפה עצרנו בנושא) ו-`learner-profile.md` (הפרופיל שלך).

כדי להמשיך, מעלים אותם בצ'אט חדש וכותבים "תמשיך את המפגש על X".

טיפ: ב-Project של Claude אפשר לשים את הפרופיל בקבצי הפרויקט, וכך הוא זמין בכל צ'אט. אחרי כל מפגש מחליפים אותו בגרסה החדשה.

## פרטיות

הסקיל לא שולח מידע לשום מקום. הפרופיל והסיכומים הם קבצים אצלך.

הפרופיל שומר רק דברים שקשורים ללמידה, ולא פרטים אישיים.

דף הכרטיסיות טוען ספריות (גופנים, נוסחאות ותרשימים) מהאינטרנט, וההתקדמות בו נשמרת רק בדפדפן שלך.

## רישיון

הרישיון הוא MIT: מותר להשתמש, לשנות ולשתף.

</div>

---

## English

**hebrew-study** is a Claude skill (packaged as a Claude Code plugin) that tutors university course material in fluent Israeli Hebrew, straight from your own slides and notes. It teaches as a dialogue: a short chunk tied to what you already know, one question, feedback, then the next chunk, with teach-backs, a recap, optional flashcards and quiz page, and a spaced review plan.

It adapts to each learner. A `learner-profile.md` file records what works for you (diagrams vs. text, chunk size, how many questions, pace, Hebrew form of address) and is updated after every session, based on explicit requests and on observed results rather than self-reported "learning styles".

**Install on claude.ai:** download `hebrew-study.zip` from [Releases](https://github.com/TomerTasa100/hebrew-study/releases/latest), then Plugins › Add › Upload plugin.

**Install in Claude Code:**

```bash
claude plugin marketplace add TomerTasa100/hebrew-study
claude plugin install hebrew-study@tomertasa
```

Supports `.pdf`, `.pptx`, `.docx`, `.md` and `.txt`. Requires Python 3 (PyMuPDF, python-pptx and python-docx are installed on first use).

License: MIT.
