import json
from pathlib import Path


class DataManager:
    """
    일정과 시간표 데이터를 JSON 파일에 저장하고 불러오는 클래스
    """

    def __init__(self):

        # 현재 프로젝트 폴더
        self.base_dir = Path(__file__).resolve().parent

        # 데이터 폴더
        self.data_dir = self.base_dir / "data"

        # 데이터 폴더가 없으면 생성
        self.data_dir.mkdir(exist_ok=True)

        # JSON 파일 경로
        self.schedule_file = self.data_dir / "schedules.json"
        self.timetable_file = self.data_dir / "timetable.json"
        self.settings_file = self.data_dir / "settings.json"

        # 파일이 없으면 기본값으로 생성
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

    # =================================================
    # 기본 JSON 처리
    # =================================================

    def _create_file_if_missing(self, path, default_data):

        if not path.exists():
            self._save_json(
                path,
                default_data
            )

    def _load_json(self, path, default_data):

        try:

            with open(
                path,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except (
            json.JSONDecodeError,
            FileNotFoundError
        ):

            return default_data

    def _save_json(self, path, data):

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    # =================================================
    # 일정
    # =================================================

    def load_schedules(self):

        schedules = self._load_json(
            self.schedule_file,
            []
        )

        # V1에서 생성된 일정에는
        # end_time이 없을 수 있으므로
        # 기본값을 추가한다.
        for schedule in schedules:

            if "end_time" not in schedule:
                schedule["end_time"] = schedule.get(
                    "time",
                    "23:59"
                )

        return schedules

    def save_schedules(self, schedules):

        self._save_json(
            self.schedule_file,
            schedules
        )

    # =================================================
    # 시간표
    # =================================================

    def load_timetable(self):

        timetable = self._load_json(
            self.timetable_file,
            []
        )

        # V1 데이터 호환
        for item in timetable:

            if "end_time" not in item:

                item["end_time"] = item.get(
                    "time",
                    "23:59"
                )

        return timetable

    def save_timetable(self, timetable):

        self._save_json(
            self.timetable_file,
            timetable
        )

    # =================================================
    # 설정
    # =================================================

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