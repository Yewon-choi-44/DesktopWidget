import sqlite3
from pathlib import Path
from datetime import datetime


class Database:
    """
    SQLite 데이터베이스를 관리하는 클래스

    역할:
    - 데이터베이스 연결
    - 테이블 생성
    - 일정 CRUD
    - 시간표 CRUD
    """

    def __init__(self):

        # 현재 프로젝트 폴더
        self.base_dir = Path(__file__).resolve().parent

        # 데이터 폴더
        self.data_dir = self.base_dir / "data"

        # data 폴더가 없으면 생성
        self.data_dir.mkdir(exist_ok=True)

        # SQLite 데이터베이스 파일
        self.db_path = self.data_dir / "planner.db"

        # 데이터베이스 연결
        self.connection = sqlite3.connect(
            self.db_path
        )

        # 결과를 dictionary처럼 사용할 수 있도록 설정
        self.connection.row_factory = sqlite3.Row

        # 테이블 생성
        self.create_tables()

    # =================================================
    # 데이터베이스 초기화
    # =================================================

    def create_tables(self):

        cursor = self.connection.cursor()

        # 일정 테이블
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

        # 시간표 테이블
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
    # 일정 조회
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

    def search_schedules(
        self,
        date,
        keyword="",
        category="all"
    ):
        """
        특정 날짜의 일정을 검색한다.

        date:
            검색할 날짜

        keyword:
            제목 또는 메모에 포함된 검색어

        category:
            카테고리
            all이면 전체 검색
        """

        cursor = self.connection.cursor()

        sql = """
            SELECT *
            FROM schedules
            WHERE date = ?
        """

        params = [date]

        # -------------------------------
        # 키워드 검색
        # -------------------------------

        if keyword:

            sql += """
                AND (
                    title LIKE ?
                    OR memo LIKE ?
                )
            """

            search_keyword = f"%{keyword}%"

            params.append(search_keyword)
            params.append(search_keyword)

        # -------------------------------
        # 카테고리 필터
        # -------------------------------

        if category != "all":

            sql += """
                AND category = ?
            """

            params.append(category)

        # -------------------------------
        # 정렬
        # -------------------------------

        sql += """
            ORDER BY start_time
        """

        cursor.execute(
            sql,
            params
        )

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

    # =================================================
    # 일정 추가
    # =================================================

    def add_schedule(
        self,
        title,
        date,
        start_time,
        end_time,
        category="etc",
        priority=2,
        memo=""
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
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
        """, (
            title,
            date,
            start_time,
            end_time,
            category,
            priority,
            memo,
            now,
            now
        ))

        self.connection.commit()

        return cursor.lastrowid

    # =================================================
    # 일정 수정
    # =================================================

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

    # =================================================
    # 일정 삭제
    # =================================================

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

    # =================================================
    # 일정 완료 상태 변경
    # =================================================

    def set_schedule_completed(
        self,
        schedule_id,
        completed
    ):

        cursor = self.connection.cursor()

        cursor.execute("""
            UPDATE schedules
            SET
                completed = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            completed,
            datetime.now().isoformat(
                timespec="seconds"
            ),
            schedule_id
        ))

        self.connection.commit()

    # =================================================
    # 시간표 조회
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

    # =================================================
    # 시간표 추가
    # =================================================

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

    # =================================================
    # 시간표 수정
    # =================================================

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

    # =================================================
    # 시간표 삭제
    # =================================================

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