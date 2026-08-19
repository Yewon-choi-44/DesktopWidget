import json
from pathlib import Path


class DataManager:
    """
    일정과 시간표 데이터를 JSON 파일에 저장하고 읽어오는 클래스
    """

    def __init__(self):
        # 현재 프로젝트 폴더
        self.base_dir = Path(__file__).resolve().parent

        # 데이터를 저장할 폴더
        self.data_dir = self.base_dir / "data"

        # data 폴더가 없으면 생성
        self.data_dir.mkdir(exist_ok=True)

        # JSON 파일 경로
        self.schedule_file = self.data_dir / "schedules.json"
        self.timetable_file = self.data_dir / "timetable.json"
        self.settings_file = self.data_dir / "settings.json"

        # 파일이 없으면 기본 데이터 생성
        self._create_file_if_missing(
            self.schedule_file,
            []
        )

        self._create_file_if_missing(
            self.timetable_file,
            []
        )

        self._create_file_if_missing(
            self.settings_file,
            {
                "geometry": None
            }
        )

    def _create_file_if_missing(self, path, default_data):
        """
        파일이 존재하지 않을 경우 기본 데이터를 저장
        """

        if not path.exists():
            self._save_json(path, default_data)

    def _load_json(self, path, default_data):
        """
        JSON 파일을 읽는다.
        """

        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)

        except (json.JSONDecodeError, FileNotFoundError):
            return default_data

    def _save_json(self, path, data):
        """
        데이터를 JSON 파일로 저장한다.
        """

        with open(path, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    # -------------------------------------------------
    # 일정
    # -------------------------------------------------

    def load_schedules(self):
        return self._load_json(
            self.schedule_file,
            []
        )

    def save_schedules(self, schedules):
        self._save_json(
            self.schedule_file,
            schedules
        )

    # -------------------------------------------------
    # 시간표
    # -------------------------------------------------

    def load_timetable(self):
        return self._load_json(
            self.timetable_file,
            []
        )

    def save_timetable(self, timetable):
        self._save_json(
            self.timetable_file,
            timetable
        )

    # -------------------------------------------------
    # 설정
    # -------------------------------------------------

    def load_settings(self):
        return self._load_json(
            self.settings_file,
            {
                "geometry": None
            }
        )

    def save_settings(self, settings):
        self._save_json(
            self.settings_file,
            settings
        )