import sqlite3
from pathlib import Path
from datetime import datetime, date


class Database:
    """
    SQLite 데이터베이스를 관리하는 클래스

    관리 대상:
    1. 일반 일정
    2. 반복 일정 규칙
    3. 반복 일정의 날짜별 완료 상태
    4. 시간표
    """

    def __init__(self):

        # 현재 프로젝트 폴더
        self.base_dir = Path(__file__).resolve().parent

        # 데이터 폴더
        self.data_dir = self.base_dir / "data"
        self.data_dir.mkdir(exist_ok=True)

        # SQLite DB 파일
        self.db_path = self.data_dir / "planner.db"

        # SQLite 연결
        self.connection = sqlite3.connect(
            self.db_path
        )

        # 각 행을 dictionary처럼 사용
        self.connection.row_factory = sqlite3.Row

        # 테이블 생성
        self.create_tables()

    # =================================================
    # 테이블 생성
    # =================================================

    def create_tables(self):

        cursor = self.connection.cursor()

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                date TEXT NOT NULL,

                start_time TEXT NOT NULL,

                end_time TEXT NOT NULL,

                category TEXT NOT NULL DEFAULT 'etc',

                priority INTEGER NOT NULL DEFAULT 2,

                memo TEXT DEFAULT '',

                completed INTEGER NOT NULL DEFAULT 0,

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL
            )
        """)

        # -------------------------------------------------
        # 반복 일정 규칙
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recurring_schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                title TEXT NOT NULL,

                start_date TEXT NOT NULL,

                end_date TEXT,

                start_time TEXT NOT NULL,

                end_time TEXT NOT NULL,

                category TEXT NOT NULL DEFAULT 'etc',

                priority INTEGER NOT NULL DEFAULT 2,

                memo TEXT DEFAULT '',

                frequency TEXT NOT NULL,

                weekdays TEXT NOT NULL,

                enabled INTEGER NOT NULL DEFAULT 1,

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL
            )
        """)

        # -------------------------------------------------
        # 반복 일정의 날짜별 상태
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recurring_exceptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                recurring_id INTEGER NOT NULL,

                occurrence_date TEXT NOT NULL,

                completed INTEGER NOT NULL DEFAULT 0,

                UNIQUE (
                    recurring_id,
                    occurrence_date
                ),

                FOREIGN KEY (
                    recurring_id
                )
                REFERENCES recurring_schedules(id)
                ON DELETE CASCADE
            )
        """)

        # -------------------------------------------------
        # 시간표
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS timetable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                day TEXT NOT NULL,

                start_time TEXT NOT NULL,

                end_time TEXT NOT NULL,

                title TEXT NOT NULL
            )
        """)

        self.connection.commit()

    # =================================================
    # 일반 일정
    # =================================================

    def get_all_schedules(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM schedules
            ORDER BY date, start_time
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def get_schedules_by_date(
        self,
        date
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM schedules
            WHERE date = ?
            ORDER BY start_time
        """, (date,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def get_schedule(
        self,
        schedule_id
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM schedules
            WHERE id = ?
        """, (schedule_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    def add_schedule(
        self,
        title,
        date,
        start_time,
        end_time,
        category="etc",
        priority=2,
        memo="",
        completed=0
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        cursor = self.connection.cursor()

        cursor.execute("""
            INSERT INTO schedules (
                title,
                date,
                start_time,
                end_time,
                category,
                priority,
                memo,
                completed,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            date,
            start_time,
            end_time,
            category,
            priority,
            memo,
            completed,
            now,
            now
        ))

        self.connection.commit()

        return cursor.lastrowid

    def update_schedule(
        self,
        schedule_id,
        title,
        date,
        start_time,
        end_time,
        category,
        priority,
        memo,
        completed
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE schedules
            SET
                title = ?,
                date = ?,
                start_time = ?,
                end_time = ?,
                category = ?,
                priority = ?,
                memo = ?,
                completed = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            title,
            date,
            start_time,
            end_time,
            category,
            priority,
            memo,
            completed,
            now,
            schedule_id
        ))

        self.connection.commit()

    def delete_schedule(
        self,
        schedule_id
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            DELETE FROM schedules
            WHERE id = ?
        """, (schedule_id,))

        self.connection.commit()

    def set_schedule_completed(
        self,
        schedule_id,
        completed
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE schedules
            SET
                completed = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            completed,
            now,
            schedule_id
        ))

        self.connection.commit()

    # =================================================
    # 반복 일정
    # =================================================

    def get_all_recurring_schedules(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM recurring_schedules
            ORDER BY start_date, start_time
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def get_recurring_schedule(
        self,
        recurring_id
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM recurring_schedules
            WHERE id = ?
        """, (recurring_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    def add_recurring_schedule(
        self,
        title,
        start_date,
        end_date,
        start_time,
        end_time,
        category,
        priority,
        memo,
        frequency,
        weekdays
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        # 요일 목록을 "0,2,4" 형태의 문자열로 저장
        weekdays_text = ",".join(
            str(day)
            for day in weekdays
        )

        cursor = self.connection.cursor()

        cursor.execute("""
            INSERT INTO recurring_schedules (
                title,
                start_date,
                end_date,
                start_time,
                end_time,
                category,
                priority,
                memo,
                frequency,
                weekdays,
                enabled,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (
            title,
            start_date,
            end_date,
            start_time,
            end_time,
            category,
            priority,
            memo,
            frequency,
            weekdays_text,
            now,
            now
        ))

        self.connection.commit()

        return cursor.lastrowid

    def update_recurring_schedule(
        self,
        recurring_id,
        title,
        start_date,
        end_date,
        start_time,
        end_time,
        category,
        priority,
        memo,
        frequency,
        weekdays
    ):

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        weekdays_text = ",".join(
            str(day)
            for day in weekdays
        )

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE recurring_schedules
            SET
                title = ?,
                start_date = ?,
                end_date = ?,
                start_time = ?,
                end_time = ?,
                category = ?,
                priority = ?,
                memo = ?,
                frequency = ?,
                weekdays = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            title,
            start_date,
            end_date,
            start_time,
            end_time,
            category,
            priority,
            memo,
            frequency,
            weekdays_text,
            now,
            recurring_id
        ))

        self.connection.commit()

    def delete_recurring_schedule(
        self,
        recurring_id
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            DELETE FROM recurring_schedules
            WHERE id = ?
        """, (recurring_id,))

        self.connection.commit()

    # =================================================
    # 반복 일정의 특정 날짜 발생 여부
    # =================================================

    def is_recurring_on_date(
        self,
        recurring,
        occurrence_date
    ):

        target = date.fromisoformat(
            occurrence_date
        )

        start_date = date.fromisoformat(
            recurring["start_date"]
        )

        if target < start_date:
            return False

        if recurring["end_date"]:

            end_date = date.fromisoformat(
                recurring["end_date"]
            )

            if target > end_date:
                return False

        if not recurring["enabled"]:
            return False

        weekdays = {
            int(value)
            for value in recurring["weekdays"].split(",")
            if value != ""
        }

        # Python weekday:
        # 월요일 = 0
        # 일요일 = 6
        if target.weekday() not in weekdays:
            return False

        if recurring["frequency"] == "daily":
            return True

        if recurring["frequency"] == "weekly":

            weekdays = {
                int(value)
                for value in recurring["weekdays"].split(",")
                if value != ""
            }

            if target.weekday() not in weekdays:
                return False

            return True

        return False

    # =================================================
    # 반복 일정 완료 상태
    # =================================================

    def get_recurring_completed(
        self,
        recurring_id,
        occurrence_date
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT completed
            FROM recurring_exceptions
            WHERE recurring_id = ?
            AND occurrence_date = ?
        """, (
            recurring_id,
            occurrence_date
        ))

        row = cursor.fetchone()

        if row is None:
            return 0

        return int(
            row["completed"]
        )

    def set_recurring_completed(
        self,
        recurring_id,
        occurrence_date,
        completed
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            INSERT INTO recurring_exceptions (
                recurring_id,
                occurrence_date,
                completed
            )
            VALUES (?, ?, ?)

            ON CONFLICT(
                recurring_id,
                occurrence_date
            )
            DO UPDATE SET
                completed = excluded.completed
        """, (
            recurring_id,
            occurrence_date,
            completed
        ))

        self.connection.commit()

    # =================================================
    # 날짜 기준 전체 일정 검색
    # =================================================

    def search_schedules(
        self,
        date,
        keyword="",
        category="all"
    ):

        results = []

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        schedules = self.get_schedules_by_date(
            date
        )

        for schedule in schedules:

            if keyword:

                keyword_lower = keyword.lower()

                if (
                    keyword_lower
                    not in schedule["title"].lower()
                    and
                    keyword_lower
                    not in schedule["memo"].lower()
                ):
                    continue

            if (
                category != "all"
                and schedule["category"] != category
            ):
                continue

            item = dict(schedule)

            item["source"] = "schedule"

            results.append(item)

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        recurring_schedules = (
            self.get_all_recurring_schedules()
        )

        for recurring in recurring_schedules:

            if not self.is_recurring_on_date(
                recurring,
                date
            ):
                continue

            if keyword:

                keyword_lower = keyword.lower()

                if (
                    keyword_lower
                    not in recurring["title"].lower()
                    and
                    keyword_lower
                    not in recurring["memo"].lower()
                ):
                    continue

            if (
                category != "all"
                and recurring["category"] != category
            ):
                continue

            item = dict(recurring)

            item["source"] = "recurring"

            item["occurrence_date"] = date

            item["completed"] = (
                self.get_recurring_completed(
                    recurring["id"],
                    date
                )
            )

            # 일반 일정과 UI에서 같은 필드명 사용
            item["date"] = date
            item["start_time"] = recurring["start_time"]
            item["end_time"] = recurring["end_time"]

            results.append(item)

        # -------------------------------------------------
        # 시간순 정렬
        # -------------------------------------------------

        results.sort(
            key=lambda x: x["start_time"]
        )

        return results

    # =================================================
    # 일정이 존재하는 날짜
    # =================================================

    def get_schedule_dates_for_month(
        self,
        year,
        month
    ):

        result = set()

        # 일반 일정
        for schedule in self.get_all_schedules():

            schedule_date = date.fromisoformat(
                schedule["date"]
            )

            if (
                schedule_date.year == year
                and schedule_date.month == month
            ):

                result.add(
                    schedule["date"]
                )

        # 반복 일정
        recurring_schedules = (
            self.get_all_recurring_schedules()
        )

        # 해당 월의 날짜를 순회
        from calendar import monthrange

        days_in_month = monthrange(
            year,
            month
        )[1]

        for day_number in range(
            1,
            days_in_month + 1
        ):

            current = date(
                year,
                month,
                day_number
            )

            current_string = (
                current.isoformat()
            )

            for recurring in recurring_schedules:

                if self.is_recurring_on_date(
                    recurring,
                    current_string
                ):

                    result.add(
                        current_string
                    )

                    break

        return result

    # =================================================
    # 시간표
    # =================================================

    def get_all_timetable(self):

        cursor = self.connection.cursor()

        cursor.execute("""
            SELECT *
            FROM timetable
            ORDER BY
                CASE day
                    WHEN '월' THEN 1
                    WHEN '화' THEN 2
                    WHEN '수' THEN 3
                    WHEN '목' THEN 4
                    WHEN '금' THEN 5
                    WHEN '토' THEN 6
                    WHEN '일' THEN 7
                END,
                start_time
        """)

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    def add_timetable(
        self,
        day,
        start_time,
        end_time,
        title
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            INSERT INTO timetable (
                day,
                start_time,
                end_time,
                title
            )
            VALUES (?, ?, ?, ?)
        """, (
            day,
            start_time,
            end_time,
            title
        ))

        self.connection.commit()

        return cursor.lastrowid

    def update_timetable(
        self,
        timetable_id,
        day,
        start_time,
        end_time,
        title
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE timetable
            SET
                day = ?,
                start_time = ?,
                end_time = ?,
                title = ?
            WHERE id = ?
        """, (
            day,
            start_time,
            end_time,
            title,
            timetable_id
        ))

        self.connection.commit()

    def delete_timetable(
        self,
        timetable_id
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            DELETE FROM timetable
            WHERE id = ?
        """, (timetable_id,))

        self.connection.commit()

    # =================================================
    # 종료
    # =================================================

    def close(self):

        if self.connection:

            self.connection.close()