import sys
from common.db import create_db_and_tables, get_session
from common.repositories import save_study
from scraper_api import fetch_studies

def run_scraper(page_size: int = 5) -> None:
    # 1. אתחול הטבלאות קורה רק פעם אחת בראש הריצה
    create_db_and_tables()

    print("🔗 Starting data pull from API")
    try:
        # 2. משיכת הנתונים מה-API
        studies = fetch_studies(page_size=page_size)
        print(f"📦 Successfully pulled {len(studies)} studies.")

        # 3. הגנה ארכיטקטונית: אם אין מחקרים, לא נוגעים ב-DB ולא פותחים טרנזקציה סתם
        if not studies:
            print("--- No new studies found. Skipping DB transaction. ---")
            return

        # 4. ניהול הטרנזקציה בתוך בלוק ה-with
        with get_session() as session:
            try:
                for study in studies:
                    save_study(session, study)
                
                # ביצוע ה-Commit רק אם כל ה-Loop עבר בהצלחה
                session.commit()
                print("--- Transaction committed successfully. ---")
                
            except Exception as db_error:
                # 🎯 חובה: אם משהו נכשל *בתוך* הלולאה או ב-Commit, מבצעים Rollback מיידי!
                session.rollback()
                # מרימים מחדש את השגיאה כדי שה-except החיצוני יתפוס ויטפל בלוגים
                raise db_error

    except Exception as e:
        # 5. תפיסת כל השגיאות (API ו-DB) בצורה מרוכזת
        print(f"An error occurred during scraper operation: {e}", file=sys.stderr)

if __name__ == "__main__":
    run_scraper()