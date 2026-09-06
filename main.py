import sys
from datetime import datetime

from PySide6.QtCore import (
    Qt,
    QTimer,
    QDate,
    QTime,
)

from PySide6.QtGui import (
    QTextCharFormat,
    QColor,
)

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QDialog,
    QLineEdit,
    QTimeEdit,
    QDialogButtonBox,
    QDateEdit,
    QMessageBox,
    QTabWidget,
    QComboBox,
    QCalendarWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QTextEdit,
    QSpinBox,
    QCheckBox,
    QGroupBox,
)

from database import Database
from data_manager import DataManager


# =====================================================
# 일정 추가 / 수정 Dialog
# =====================================================

class ScheduleDialog(QDialog):

    def __init__(
        self,
        parent=None,
        schedule=None,
        selected_date=None
    ):

        super().__init__(parent)

        self.schedule = schedule

        # -------------------------------------------------
        # 창 제목
        # -------------------------------------------------

        if schedule:

            if schedule.get("source") == "recurring":

                self.setWindowTitle(
                    "반복 일정 수정"
                )

            else:

                self.setWindowTitle(
                    "일정 수정"
                )

        else:

            self.setWindowTitle(
                "일정 추가"
            )

        self.setFixedWidth(440)

        layout = QVBoxLayout(self)

        # =================================================
        # 날짜
        # =================================================

        layout.addWidget(
            QLabel("시작 날짜")
        )

        self.date_edit = QDateEdit()

        self.date_edit.setCalendarPopup(
            True
        )

        if schedule:

            date_string = schedule.get(
                "start_date",
                schedule.get(
                    "date",
                    ""
                )
            )

            date = QDate.fromString(
                date_string,
                "yyyy-MM-dd"
            )

            if date.isValid():

                self.date_edit.setDate(
                    date
                )

            else:

                self.date_edit.setDate(
                    QDate.currentDate()
                )

        elif selected_date:

            self.date_edit.setDate(
                selected_date
            )

        else:

            self.date_edit.setDate(
                QDate.currentDate()
            )

        layout.addWidget(
            self.date_edit
        )

        # =================================================
        # 시작 시간
        # =================================================

        layout.addWidget(
            QLabel("시작 시간")
        )

        self.start_time_edit = QTimeEdit()

        self.start_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if schedule:

            start_time = schedule.get(
                "start_time",
                schedule.get(
                    "time",
                    "00:00"
                )
            )

            start_time_value = QTime.fromString(
                start_time,
                "HH:mm"
            )

            if start_time_value.isValid():

                self.start_time_edit.setTime(
                    start_time_value
                )

        else:

            self.start_time_edit.setTime(
                QTime.currentTime()
            )

        layout.addWidget(
            self.start_time_edit
        )

        # =================================================
        # 종료 시간
        # =================================================

        layout.addWidget(
            QLabel("종료 시간")
        )

        self.end_time_edit = QTimeEdit()

        self.end_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if schedule:

            end_time = schedule.get(
                "end_time",
                "01:00"
            )

            end_time_value = QTime.fromString(
                end_time,
                "HH:mm"
            )

            if end_time_value.isValid():

                self.end_time_edit.setTime(
                    end_time_value
                )

        else:

            self.end_time_edit.setTime(
                QTime.currentTime().addSecs(
                    3600
                )
            )

        layout.addWidget(
            self.end_time_edit
        )

        # =================================================
        # 일정 제목
        # =================================================

        layout.addWidget(
            QLabel("일정")
        )

        self.title_edit = QLineEdit()

        self.title_edit.setPlaceholderText(
            "예: Python 공부"
        )

        if schedule:

            self.title_edit.setText(
                schedule.get(
                    "title",
                    ""
                )
            )

        layout.addWidget(
            self.title_edit
        )

        # =================================================
        # 카테고리
        # =================================================

        layout.addWidget(
            QLabel("카테고리")
        )

        self.category_combo = QComboBox()

        self.category_combo.addItem(
            "📚 공부",
            "study"
        )

        self.category_combo.addItem(
            "💼 업무",
            "work"
        )

        self.category_combo.addItem(
            "👤 개인",
            "personal"
        )

        self.category_combo.addItem(
            "🏃 운동",
            "exercise"
        )

        self.category_combo.addItem(
            "📌 기타",
            "etc"
        )

        if schedule:

            index = (
                self.category_combo.findData(
                    schedule.get(
                        "category",
                        "etc"
                    )
                )
            )

            if index >= 0:

                self.category_combo.setCurrentIndex(
                    index
                )

        layout.addWidget(
            self.category_combo
        )

        # =================================================
        # 우선순위
        # =================================================

        layout.addWidget(
            QLabel("우선순위")
        )

        self.priority_spin = QSpinBox()

        self.priority_spin.setRange(
            1,
            3
        )

        self.priority_spin.setValue(
            schedule.get(
                "priority",
                2
            )
            if schedule
            else 2
        )

        self.priority_spin.setSuffix(
            "  (1 낮음 / 2 보통 / 3 높음)"
        )

        layout.addWidget(
            self.priority_spin
        )

        # =================================================
        # 메모
        # =================================================

        layout.addWidget(
            QLabel("메모")
        )

        self.memo_edit = QTextEdit()

        self.memo_edit.setPlaceholderText(
            "일정에 대한 메모"
        )

        if schedule:

            self.memo_edit.setPlainText(
                schedule.get(
                    "memo",
                    ""
                )
            )

        layout.addWidget(
            self.memo_edit
        )

        # =================================================
        # 완료 여부
        # =================================================

        self.completed_check = QCheckBox(
            "완료된 일정"
        )

        # 반복 일정은 날짜별 완료 상태를 사용하므로
        # Dialog의 전체 완료 체크는 사용하지 않는다.
        if (
            schedule
            and schedule.get("source") != "recurring"
        ):

            self.completed_check.setChecked(
                bool(
                    schedule.get(
                        "completed",
                        0
                    )
                )
            )

        layout.addWidget(
            self.completed_check
        )

        # =================================================
        # 반복 일정 GroupBox
        # =================================================

        self.recurrence_group = QGroupBox(
            "반복 일정"
        )

        # GroupBox 자체를 체크 가능하게 만든다.
        self.recurrence_group.setCheckable(
            True
        )

        # 기본값: 일반 일정
        self.recurrence_group.setChecked(
            False
        )

        recurrence_layout = QVBoxLayout(
            self.recurrence_group
        )

        # -------------------------------------------------
        # 반복 주기
        # -------------------------------------------------

        frequency_layout = QHBoxLayout()

        frequency_layout.addWidget(
            QLabel("반복 주기")
        )

        self.frequency_combo = QComboBox()

        self.frequency_combo.addItem(
            "매일",
            "daily"
        )

        self.frequency_combo.addItem(
            "매주",
            "weekly"
        )

        frequency_layout.addWidget(
            self.frequency_combo
        )

        recurrence_layout.addLayout(
            frequency_layout
        )

        # -------------------------------------------------
        # 반복 요일
        # -------------------------------------------------

        recurrence_layout.addWidget(
            QLabel("반복 요일")
        )

        weekday_layout = QHBoxLayout()

        self.weekday_checks = []

        weekdays = [
            ("월", 0),
            ("화", 1),
            ("수", 2),
            ("목", 3),
            ("금", 4),
            ("토", 5),
            ("일", 6),
        ]

        for name, day_number in weekdays:

            checkbox = QCheckBox(
                name
            )

            # Python의 datetime.weekday()와 동일하게
            # 월요일=0, 일요일=6을 사용한다.
            checkbox.day_number = (
                day_number
            )

            self.weekday_checks.append(
                checkbox
            )

            weekday_layout.addWidget(
                checkbox
            )

        recurrence_layout.addLayout(
            weekday_layout
        )

        # -------------------------------------------------
        # 종료 날짜
        # -------------------------------------------------

        self.end_date_label = QLabel(
            "종료 날짜"
        )

        recurrence_layout.addWidget(
            self.end_date_label
        )

        self.end_date_edit = QDateEdit()

        self.end_date_edit.setCalendarPopup(
            True
        )

        self.end_date_edit.setDate(
            QDate.currentDate().addMonths(3)
        )

        recurrence_layout.addWidget(
            self.end_date_edit
        )

        self.no_end_date_check = QCheckBox(
            "종료 날짜 없음"
        )

        recurrence_layout.addWidget(
            self.no_end_date_check
        )

        # GroupBox를 메인 Layout에 추가
        layout.addWidget(
            self.recurrence_group
        )

        # =================================================
        # 기존 반복 일정 데이터 로드
        # =================================================

        if (
            schedule
            and schedule.get("source") == "recurring"
        ):

            # 반복 일정이므로 GroupBox 체크
            self.recurrence_group.setChecked(
                True
            )

            # 종료 날짜
            if schedule.get("end_date"):

                self.no_end_date_check.setChecked(
                    False
                )

                end_date = QDate.fromString(
                    schedule["end_date"],
                    "yyyy-MM-dd"
                )

                if end_date.isValid():

                    self.end_date_edit.setDate(
                        end_date
                    )

            else:

                self.no_end_date_check.setChecked(
                    True
                )

            # 반복 주기
            index = (
                self.frequency_combo.findData(
                    schedule.get(
                        "frequency",
                        "weekly"
                    )
                )
            )

            if index >= 0:

                self.frequency_combo.setCurrentIndex(
                    index
                )

            # 반복 요일
            stored_days = {
                int(value)
                for value in schedule.get(
                    "weekdays",
                    ""
                ).split(",")
                if value != ""
            }

            for checkbox in self.weekday_checks:

                checkbox.setChecked(
                    checkbox.day_number
                    in stored_days
                )

        # =================================================
        # 반복 UI 이벤트 연결
        # =================================================

        self.recurrence_group.toggled.connect(
            self.update_recurrence_ui
        )

        self.no_end_date_check.toggled.connect(
            self.update_end_date_state
        )

        self.frequency_combo.currentIndexChanged.connect(
            self.update_frequency_state
        )

        # =================================================
        # 초기 UI 상태 반영
        # =================================================

        self.update_recurrence_ui(
            self.recurrence_group.isChecked()
        )

        # =================================================
        # 버튼
        # =================================================

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(
            self.validate
        )

        buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(
            buttons
        )

    # =================================================
    # 반복 UI 전체 상태
    # =================================================

    def update_recurrence_ui(
        self,
        enabled
    ):

        # GroupBox 자체는 체크 가능해야 한다.
        # QGroupBox의 checked 상태에 따라
        # 내부 위젯이 자동 활성/비활성된다.

        self.frequency_combo.setEnabled(
            enabled
        )

        self.no_end_date_check.setEnabled(
            enabled
        )

        self.end_date_label.setEnabled(
            enabled
        )

        self.end_date_edit.setEnabled(
            enabled
            and not self.no_end_date_check.isChecked()
        )

        for checkbox in self.weekday_checks:

            checkbox.setEnabled(
                enabled
            )

        # 반복 일정에서는 특정 날짜의 완료 여부를
        # 별도의 recurring_exceptions 테이블에서
        # 관리하므로 Dialog의 완료 체크는 비활성화한다.
        self.completed_check.setEnabled(
            not enabled
        )

        self.update_frequency_state()

    # =================================================
    # 종료 날짜 상태
    # =================================================

    def update_end_date_state(
        self,
        checked
    ):

        enabled = (
            self.recurrence_group.isChecked()
        )

        self.end_date_edit.setEnabled(
            enabled
            and not checked
        )

    # =================================================
    # 반복 주기 상태
    # =================================================

    def update_frequency_state(
        self,
        index=None
    ):

        enabled = (
            self.recurrence_group.isChecked()
        )

        is_weekly = (
            self.frequency_combo.currentData()
            == "weekly"
        )

        # 매일 반복에서는 요일을 선택할 필요가 없다.
        for checkbox in self.weekday_checks:

            checkbox.setEnabled(
                enabled
                and is_weekly
            )

    # =================================================
    # 입력값 검증
    # =================================================

    def validate(self):

        # -------------------------------------------------
        # 제목
        # -------------------------------------------------

        title = (
            self.title_edit.text().strip()
        )

        if not title:

            QMessageBox.warning(
                self,
                "입력 오류",
                "일정 제목을 입력하세요."
            )

            return

        # -------------------------------------------------
        # 시간
        # -------------------------------------------------

        start_time = (
            self.start_time_edit.time()
        )

        end_time = (
            self.end_time_edit.time()
        )

        if end_time <= start_time:

            QMessageBox.warning(
                self,
                "시간 오류",
                "종료 시간은 시작 시간보다 늦어야 합니다."
            )

            return

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        if self.recurrence_group.isChecked():

            frequency = (
                self.frequency_combo.currentData()
            )

            # 매주 반복일 때만 요일 검사
            if frequency == "weekly":

                selected_days = [
                    checkbox
                    for checkbox in self.weekday_checks
                    if checkbox.isChecked()
                ]

                if not selected_days:

                    QMessageBox.warning(
                        self,
                        "입력 오류",
                        "반복할 요일을 하나 이상 선택하세요."
                    )

                    return

            # 종료 날짜 검사
            if not self.no_end_date_check.isChecked():

                start_date = (
                    self.date_edit.date()
                )

                end_date = (
                    self.end_date_edit.date()
                )

                if end_date < start_date:

                    QMessageBox.warning(
                        self,
                        "날짜 오류",
                        "종료 날짜는 시작 날짜보다 빠를 수 없습니다."
                    )

                    return

        self.accept()

    # =================================================
    # 데이터 반환
    # =================================================

    def get_data(self):

        is_recurring = (
            self.recurrence_group.isChecked()
        )

        data = {
            "is_recurring": is_recurring,

            "title": (
                self.title_edit.text().strip()
            ),

            "start_date": (
                self.date_edit.date().toString(
                    "yyyy-MM-dd"
                )
            ),

            "start_time": (
                self.start_time_edit.time().toString(
                    "HH:mm"
                )
            ),

            "end_time": (
                self.end_time_edit.time().toString(
                    "HH:mm"
                )
            ),

            "category": (
                self.category_combo.currentData()
            ),

            "priority": (
                self.priority_spin.value()
            ),

            "memo": (
                self.memo_edit.toPlainText().strip()
            ),

            "completed": int(
                self.completed_check.isChecked()
            ),
        }

        # 반복 일정인 경우만 반복 정보 추가
        if is_recurring:

            data["frequency"] = (
                self.frequency_combo.currentData()
            )

            # 매일 반복은 요일 목록이 필요 없다.
            if data["frequency"] == "daily":

                data["weekdays"] = []

            else:

                data["weekdays"] = [
                    checkbox.day_number
                    for checkbox in self.weekday_checks
                    if checkbox.isChecked()
                ]

            if self.no_end_date_check.isChecked():

                data["end_date"] = None

            else:

                data["end_date"] = (
                    self.end_date_edit.date().toString(
                        "yyyy-MM-dd"
                    )
                )

        return data


# =====================================================
# 시간표 추가 / 수정 Dialog
# =====================================================

class TimetableDialog(QDialog):

    def __init__(
        self,
        parent=None,
        timetable=None
    ):

        super().__init__(parent)

        self.timetable = timetable

        if timetable:

            self.setWindowTitle(
                "시간표 수정"
            )

        else:

            self.setWindowTitle(
                "시간표 추가"
            )

        self.setFixedWidth(360)

        layout = QVBoxLayout(self)

        # =================================================
        # 요일
        # =================================================

        layout.addWidget(
            QLabel("요일")
        )

        self.day_combo = QComboBox()

        self.day_combo.addItems([
            "월",
            "화",
            "수",
            "목",
            "금",
            "토",
            "일"
        ])

        if timetable:

            index = (
                self.day_combo.findText(
                    timetable["day"]
                )
            )

            if index >= 0:

                self.day_combo.setCurrentIndex(
                    index
                )

        layout.addWidget(
            self.day_combo
        )

        # =================================================
        # 시작 시간
        # =================================================

        layout.addWidget(
            QLabel("시작 시간")
        )

        self.start_time_edit = QTimeEdit()

        self.start_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if timetable:

            self.start_time_edit.setTime(
                QTime.fromString(
                    timetable["start_time"],
                    "HH:mm"
                )
            )

        else:

            self.start_time_edit.setTime(
                QTime.currentTime()
            )

        layout.addWidget(
            self.start_time_edit
        )

        # =================================================
        # 종료 시간
        # =================================================

        layout.addWidget(
            QLabel("종료 시간")
        )

        self.end_time_edit = QTimeEdit()

        self.end_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if timetable:

            self.end_time_edit.setTime(
                QTime.fromString(
                    timetable["end_time"],
                    "HH:mm"
                )
            )

        else:

            self.end_time_edit.setTime(
                QTime.currentTime().addSecs(
                    3600
                )
            )

        layout.addWidget(
            self.end_time_edit
        )

        # =================================================
        # 과목 / 활동
        # =================================================

        layout.addWidget(
            QLabel("과목 / 활동")
        )

        self.title_edit = QLineEdit()

        self.title_edit.setPlaceholderText(
            "예: 딥러닝"
        )

        if timetable:

            self.title_edit.setText(
                timetable["title"]
            )

        layout.addWidget(
            self.title_edit
        )

        # =================================================
        # 버튼
        # =================================================

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(
            self.validate
        )

        buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(
            buttons
        )

    # =================================================
    # 검증
    # =================================================

    def validate(self):

        title = (
            self.title_edit.text().strip()
        )

        if not title:

            QMessageBox.warning(
                self,
                "입력 오류",
                "과목 또는 활동명을 입력하세요."
            )

            return

        if (
            self.end_time_edit.time()
            <= self.start_time_edit.time()
        ):

            QMessageBox.warning(
                self,
                "시간 오류",
                "종료 시간은 시작 시간보다 늦어야 합니다."
            )

            return

        self.accept()

    # =================================================
    # 데이터
    # =================================================

    def get_data(self):

        return {
            "day": (
                self.day_combo.currentText()
            ),

            "start_time": (
                self.start_time_edit.time().toString(
                    "HH:mm"
                )
            ),

            "end_time": (
                self.end_time_edit.time().toString(
                    "HH:mm"
                )
            ),

            "title": (
                self.title_edit.text().strip()
            )
        }


# =====================================================
# 메인 위젯
# =====================================================

class DesktopPlanner(QWidget):

    def __init__(self):

        super().__init__()

        # =================================================
        # Database
        # =================================================

        self.db = Database()

        # 기존 JSON → SQLite
        self.migrate_json_data()

        # UI
        self.create_ui()

        # 초기 상태
        self.select_today()

        self.update_calendar_marks()

        self.update_timetable()

        self.update_clock()

        # 1초마다 갱신
        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_everything
        )

        self.timer.start(
            1000
        )

    # =================================================
    # JSON → SQLite
    # =================================================

    def migrate_json_data(self):

        data_manager = DataManager()

        schedules = (
            data_manager.load_schedules()
        )

        timetable = (
            data_manager.load_timetable()
        )

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        if schedules:

            existing = (
                self.db.get_all_schedules()
            )

            if not existing:

                for item in schedules:

                    self.db.add_schedule(
                        title=item["title"],
                        date=item["date"],
                        start_time=item.get(
                            "start_time",
                            item.get(
                                "time",
                                "00:00"
                            )
                        ),
                        end_time=item.get(
                            "end_time",
                            item.get(
                                "time",
                                "23:59"
                            )
                        ),
                        category="etc",
                        priority=2,
                        memo="",
                        completed=0
                    )

        # -------------------------------------------------
        # 시간표
        # -------------------------------------------------

        if timetable:

            existing = (
                self.db.get_all_timetable()
            )

            if not existing:

                for item in timetable:

                    self.db.add_timetable(
                        day=item["day"],
                        start_time=item.get(
                            "start_time",
                            item.get(
                                "time",
                                "00:00"
                            )
                        ),
                        end_time=item.get(
                            "end_time",
                            item.get(
                                "time",
                                "23:59"
                            )
                        ),
                        title=item["title"]
                    )

    # =================================================
    # UI 생성
    # =================================================

    def create_ui(self):

        self.setWindowTitle(
            "Desktop Planner V3"
        )

        self.setMinimumSize(
            780,
            720
        )

        self.resize(
            900,
            800
        )

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        main_layout = QVBoxLayout(
            self
        )

        main_layout.setContentsMargins(
            15,
            15,
            15,
            15
        )

        main_layout.setSpacing(
            10
        )

        # =================================================
        # Header
        # =================================================

        header = QHBoxLayout()

        self.date_label = QLabel()

        self.date_label.setObjectName(
            "dateLabel"
        )

        header.addWidget(
            self.date_label
        )

        header.addStretch()

        self.clock_label = QLabel()

        self.clock_label.setObjectName(
            "clockLabel"
        )

        header.addWidget(
            self.clock_label
        )

        close_button = QPushButton(
            "✕"
        )

        close_button.setFixedSize(
            32,
            32
        )

        close_button.clicked.connect(
            self.close
        )

        header.addWidget(
            close_button
        )

        main_layout.addLayout(
            header
        )

        # =================================================
        # Tabs
        # =================================================

        self.tabs = QTabWidget()

        # =================================================
        # 일정 탭
        # =================================================

        self.schedule_tab = QWidget()

        schedule_layout = QHBoxLayout(
            self.schedule_tab
        )

        # -------------------------------------------------
        # Calendar
        # -------------------------------------------------

        self.calendar = QCalendarWidget()

        self.calendar.setGridVisible(
            True
        )

        self.calendar.clicked.connect(
            self.on_date_selected
        )

        self.calendar.currentPageChanged.connect(
            self.on_calendar_page_changed
        )

        schedule_layout.addWidget(
            self.calendar,
            1
        )

        # -------------------------------------------------
        # 오른쪽 일정 영역
        # -------------------------------------------------

        schedule_right = QVBoxLayout()

        # 검색
        self.search_edit = QLineEdit()

        self.search_edit.setPlaceholderText(
            "일정 또는 메모 검색..."
        )

        self.search_edit.textChanged.connect(
            self.refresh_schedule_list
        )

        schedule_right.addWidget(
            self.search_edit
        )

        # 카테고리
        self.category_filter = QComboBox()

        self.category_filter.addItem(
            "전체",
            "all"
        )

        self.category_filter.addItem(
            "📚 공부",
            "study"
        )

        self.category_filter.addItem(
            "💼 업무",
            "work"
        )

        self.category_filter.addItem(
            "👤 개인",
            "personal"
        )

        self.category_filter.addItem(
            "🏃 운동",
            "exercise"
        )

        self.category_filter.addItem(
            "📌 기타",
            "etc"
        )

        self.category_filter.currentIndexChanged.connect(
            self.refresh_schedule_list
        )

        schedule_right.addWidget(
            self.category_filter
        )

        # 선택 날짜
        self.selected_date_label = QLabel()

        self.selected_date_label.setObjectName(
            "sectionTitle"
        )

        schedule_right.addWidget(
            self.selected_date_label
        )

        # -------------------------------------------------
        # 일정 목록
        # -------------------------------------------------

        self.schedule_list = QListWidget()

        self.schedule_list.itemClicked.connect(
            self.show_schedule_detail
        )

        self.schedule_list.itemDoubleClicked.connect(
            self.edit_schedule
        )

        schedule_right.addWidget(
            self.schedule_list
        )

        # -------------------------------------------------
        # 상세 정보
        # -------------------------------------------------

        self.detail_label = QLabel()

        self.detail_label.setWordWrap(
            True
        )

        self.detail_label.setObjectName(
            "scheduleDetail"
        )

        self.detail_label.setMinimumHeight(
            160
        )

        self.detail_label.setText(
            "일정을 선택하면 상세 정보가 표시됩니다."
        )

        schedule_right.addWidget(
            self.detail_label
        )

        # -------------------------------------------------
        # 일정 버튼
        # -------------------------------------------------

        buttons = QHBoxLayout()

        add_button = QPushButton(
            "＋ 추가"
        )

        add_button.clicked.connect(
            self.add_schedule
        )

        edit_button = QPushButton(
            "수정"
        )

        edit_button.clicked.connect(
            self.edit_schedule
        )

        complete_button = QPushButton(
            "완료/미완료"
        )

        complete_button.clicked.connect(
            self.toggle_schedule_completed
        )

        delete_button = QPushButton(
            "삭제"
        )

        delete_button.clicked.connect(
            self.delete_schedule
        )

        buttons.addWidget(
            add_button
        )

        buttons.addWidget(
            edit_button
        )

        buttons.addWidget(
            complete_button
        )

        buttons.addWidget(
            delete_button
        )

        schedule_right.addLayout(
            buttons
        )

        schedule_layout.addLayout(
            schedule_right,
            1
        )

        self.tabs.addTab(
            self.schedule_tab,
            "📅 일정"
        )

        # =================================================
        # 시간표 탭
        # =================================================

        self.timetable_tab = QWidget()

        timetable_layout = QVBoxLayout(
            self.timetable_tab
        )

        self.current_class_label = QLabel()

        self.current_class_label.setObjectName(
            "currentClass"
        )

        timetable_layout.addWidget(
            self.current_class_label
        )

        self.timetable_table = QTableWidget()

        self.timetable_table.setColumnCount(
            5
        )

        self.timetable_table.setHorizontalHeaderLabels([
            "요일",
            "시간",
            "과목 / 활동",
            "상태",
            "ID"
        ])

        # ID는 내부적으로만 사용
        self.timetable_table.setColumnHidden(
            4,
            True
        )

        self.timetable_table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.timetable_table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        header = (
            self.timetable_table.horizontalHeader()
        )

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.Stretch
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeToContents
        )

        timetable_layout.addWidget(
            self.timetable_table
        )

        # -------------------------------------------------
        # 시간표 버튼
        # -------------------------------------------------

        timetable_buttons = QHBoxLayout()

        add_timetable = QPushButton(
            "＋ 시간표 추가"
        )

        add_timetable.clicked.connect(
            self.add_timetable
        )

        edit_timetable = QPushButton(
            "수정"
        )

        edit_timetable.clicked.connect(
            self.edit_timetable
        )

        delete_timetable = QPushButton(
            "삭제"
        )

        delete_timetable.clicked.connect(
            self.delete_timetable
        )

        timetable_buttons.addWidget(
            add_timetable
        )

        timetable_buttons.addWidget(
            edit_timetable
        )

        timetable_buttons.addWidget(
            delete_timetable
        )

        timetable_layout.addLayout(
            timetable_buttons
        )

        self.tabs.addTab(
            self.timetable_tab,
            "📚 시간표"
        )

        main_layout.addWidget(
            self.tabs
        )

        # =================================================
        # Style
        # =================================================

        self.setStyleSheet("""
            QWidget {
                background-color: #202124;
                color: white;
                font-family: "Malgun Gothic";
                font-size: 13px;
            }

            #dateLabel {
                font-size: 20px;
                font-weight: bold;
            }

            #clockLabel {
                font-size: 28px;
                font-weight: bold;
            }

            #sectionTitle {
                font-size: 18px;
                font-weight: bold;
                padding: 5px;
            }

            #scheduleDetail {
                background-color: #303134;
                border-radius: 8px;
                padding: 12px;
                font-size: 13px;
            }

            #currentClass {
                background-color: #303134;
                border-radius: 8px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }

            QGroupBox {
                border: 1px solid #5f6368;
                border-radius: 6px;
                margin-top: 10px;
                padding: 10px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }

            QTabWidget::pane {
                border: none;
            }

            QTabBar::tab {
                padding: 9px 18px;
                background-color: #303134;
            }

            QTabBar::tab:selected {
                background-color: #505154;
            }

            QListWidget {
                background-color: #303134;
                border: none;
                border-radius: 8px;
                padding: 5px;
            }

            QListWidget::item {
                padding: 9px;
                border-bottom: 1px solid #45464a;
            }

            QListWidget::item:selected {
                background-color: #4a4b4f;
            }

            QPushButton {
                background-color: #3c4043;
                border: none;
                border-radius: 6px;
                padding: 8px;
            }

            QPushButton:hover {
                background-color: #5f6368;
            }

            QLineEdit,
            QTimeEdit,
            QDateEdit,
            QComboBox,
            QSpinBox,
            QTextEdit {
                background-color: #303134;
                color: white;
                border: 1px solid #5f6368;
                border-radius: 5px;
                padding: 6px;
            }

            QCalendarWidget {
                background-color: #303134;
            }

            QTableWidget {
                background-color: #303134;
                border: none;
                gridline-color: #45464a;
            }

            QHeaderView::section {
                background-color: #3c4043;
                padding: 8px;
                border: none;
            }

            QCheckBox {
                padding: 5px;
            }
        """)

    # =================================================
    # 날짜 선택
    # =================================================

    def select_today(self):

        today = QDate.currentDate()

        self.calendar.setSelectedDate(
            today
        )

        self.on_date_selected(
            today
        )

    def on_date_selected(
        self,
        date
    ):

        self.selected_date = date

        date_string = date.toString(
            "yyyy-MM-dd"
        )

        self.selected_date_label.setText(
            date.toString(
                "yyyy년 MM월 dd일"
            )
        )

        self.load_schedules_for_date(
            date_string
        )

    def on_calendar_page_changed(
        self,
        year,
        month
    ):

        self.update_calendar_marks()

    # =================================================
    # 일정 조회
    # =================================================

    def load_schedules_for_date(
        self,
        date_string
    ):

        self.current_date_string = (
            date_string
        )

        self.refresh_schedule_list()

    # =================================================
    # 일정 목록 갱신
    # =================================================

    def refresh_schedule_list(self):

        self.schedule_list.clear()

        if not hasattr(
            self,
            "current_date_string"
        ):

            return

        keyword = (
            self.search_edit.text().strip()
        )

        category = (
            self.category_filter.currentData()
        )

        schedules = (
            self.db.search_schedules(
                date=self.current_date_string,
                keyword=keyword,
                category=category
            )
        )

        for schedule in schedules:

            status = (
                "☑"
                if schedule["completed"]
                else "☐"
            )

            priority_text = {
                1: "낮음",
                2: "보통",
                3: "높음"
            }.get(
                schedule["priority"],
                "보통"
            )

            category_icon = {
                "study": "📚",
                "work": "💼",
                "personal": "👤",
                "exercise": "🏃",
                "etc": "📌"
            }.get(
                schedule["category"],
                "📌"
            )

            recurring_icon = (
                "🔁 "
                if schedule["source"] == "recurring"
                else ""
            )

            text = (
                f"{status} "
                f"{schedule['start_time']} ~ "
                f"{schedule['end_time']}   "
                f"{recurring_icon}"
                f"{category_icon} "
                f"{schedule['title']}   "
                f"[{priority_text}]"
            )

            item = QListWidgetItem(
                text
            )

            # -------------------------------------------------
            # 일반 일정
            # -------------------------------------------------

            if schedule["source"] == "schedule":

                item.setData(
                    Qt.UserRole,
                    (
                        "schedule",
                        schedule["id"]
                    )
                )

            # -------------------------------------------------
            # 반복 일정
            # -------------------------------------------------

            else:

                item.setData(
                    Qt.UserRole,
                    (
                        "recurring",
                        schedule["id"],
                        schedule["occurrence_date"]
                    )
                )

            self.schedule_list.addItem(
                item
            )

        self.detail_label.setText(
            "일정을 선택하면 상세 정보가 표시됩니다."
        )

    # =================================================
    # 일정 추가
    # =================================================

    def add_schedule(self):

        dialog = ScheduleDialog(
            self,
            selected_date=self.selected_date
        )

        if dialog.exec() != QDialog.Accepted:

            return

        data = dialog.get_data()

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        if data["is_recurring"]:

            self.db.add_recurring_schedule(
                title=data["title"],
                start_date=data["start_date"],
                end_date=data["end_date"],
                start_time=data["start_time"],
                end_time=data["end_time"],
                category=data["category"],
                priority=data["priority"],
                memo=data["memo"],
                frequency=data["frequency"],
                weekdays=data["weekdays"]
            )

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        else:

            self.db.add_schedule(
                title=data["title"],
                date=data["start_date"],
                start_time=data["start_time"],
                end_time=data["end_time"],
                category=data["category"],
                priority=data["priority"],
                memo=data["memo"],
                completed=data["completed"]
            )

        self.update_calendar_marks()

        self.on_date_selected(
            QDate.fromString(
                data["start_date"],
                "yyyy-MM-dd"
            )
        )

    # =================================================
    # 일정 수정
    # =================================================

    def edit_schedule(self):

        item = (
            self.schedule_list.currentItem()
        )

        if item is None:

            QMessageBox.information(
                self,
                "알림",
                "수정할 일정을 선택하세요."
            )

            return

        item_data = item.data(
            Qt.UserRole
        )

        if item_data is None:
            return

        source = item_data[0]

        # =================================================
        # 일반 일정
        # =================================================

        if source == "schedule":

            schedule_id = item_data[1]

            schedule = (
                self.db.get_schedule(
                    schedule_id
                )
            )

            if schedule is None:
                return

            schedule["source"] = "schedule"

            dialog = ScheduleDialog(
                self,
                schedule=schedule
            )

            if dialog.exec() != QDialog.Accepted:

                return

            data = dialog.get_data()

            # 일반 → 반복
            if data["is_recurring"]:

                self.db.delete_schedule(
                    schedule_id
                )

                self.db.add_recurring_schedule(
                    title=data["title"],
                    start_date=data["start_date"],
                    end_date=data["end_date"],
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    category=data["category"],
                    priority=data["priority"],
                    memo=data["memo"],
                    frequency=data["frequency"],
                    weekdays=data["weekdays"]
                )

            # 일반 → 일반
            else:

                self.db.update_schedule(
                    schedule_id=schedule_id,
                    title=data["title"],
                    date=data["start_date"],
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    category=data["category"],
                    priority=data["priority"],
                    memo=data["memo"],
                    completed=data["completed"]
                )

            self.update_calendar_marks()

            self.on_date_selected(
                QDate.fromString(
                    data["start_date"],
                    "yyyy-MM-dd"
                )
            )

        # =================================================
        # 반복 일정
        # =================================================

        elif source == "recurring":

            recurring_id = item_data[1]

            recurring = (
                self.db.get_recurring_schedule(
                    recurring_id
                )
            )

            if recurring is None:
                return

            recurring["source"] = "recurring"

            dialog = ScheduleDialog(
                self,
                schedule=recurring
            )

            if dialog.exec() != QDialog.Accepted:

                return

            data = dialog.get_data()

            # 반복 → 일반
            if not data["is_recurring"]:

                self.db.delete_recurring_schedule(
                    recurring_id
                )

                self.db.add_schedule(
                    title=data["title"],
                    date=data["start_date"],
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    category=data["category"],
                    priority=data["priority"],
                    memo=data["memo"],
                    completed=data["completed"]
                )

            # 반복 → 반복
            else:

                self.db.update_recurring_schedule(
                    recurring_id=recurring_id,
                    title=data["title"],
                    start_date=data["start_date"],
                    end_date=data["end_date"],
                    start_time=data["start_time"],
                    end_time=data["end_time"],
                    category=data["category"],
                    priority=data["priority"],
                    memo=data["memo"],
                    frequency=data["frequency"],
                    weekdays=data["weekdays"]
                )

            self.update_calendar_marks()

            self.on_date_selected(
                QDate.fromString(
                    data["start_date"],
                    "yyyy-MM-dd"
                )
            )

    # =================================================
    # 완료 / 미완료
    # =================================================

    def toggle_schedule_completed(self):

        item = (
            self.schedule_list.currentItem()
        )

        if item is None:

            QMessageBox.information(
                self,
                "알림",
                "상태를 변경할 일정을 선택하세요."
            )

            return

        item_data = item.data(
            Qt.UserRole
        )

        source = item_data[0]

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        if source == "schedule":

            schedule_id = item_data[1]

            schedule = (
                self.db.get_schedule(
                    schedule_id
                )
            )

            if schedule is None:
                return

            new_status = (
                0
                if schedule["completed"]
                else 1
            )

            self.db.set_schedule_completed(
                schedule_id,
                new_status
            )

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        else:

            recurring_id = item_data[1]

            occurrence_date = item_data[2]

            current_status = (
                self.db.get_recurring_completed(
                    recurring_id,
                    occurrence_date
                )
            )

            new_status = (
                0
                if current_status
                else 1
            )

            self.db.set_recurring_completed(
                recurring_id,
                occurrence_date,
                new_status
            )

        self.refresh_schedule_list()

    # =================================================
    # 일정 상세 정보
    # =================================================

    def show_schedule_detail(
        self,
        item
    ):

        item_data = item.data(
            Qt.UserRole
        )

        if item_data is None:
            return

        source = item_data[0]

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        if source == "schedule":

            schedule = (
                self.db.get_schedule(
                    item_data[1]
                )
            )

            if schedule is None:
                return

            recurring_text = (
                "일반 일정"
            )

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        else:

            schedule = (
                self.db.get_recurring_schedule(
                    item_data[1]
                )
            )

            if schedule is None:
                return

            occurrence_date = (
                item_data[2]
            )

            schedule["completed"] = (
                self.db.get_recurring_completed(
                    schedule["id"],
                    occurrence_date
                )
            )

            schedule["date"] = (
                occurrence_date
            )

            schedule["start_time"] = (
                schedule["start_time"]
            )

            recurring_text = (
                "🔁 반복 일정"
            )

        category_text = {
            "study": "📚 공부",
            "work": "💼 업무",
            "personal": "👤 개인",
            "exercise": "🏃 운동",
            "etc": "📌 기타"
        }.get(
            schedule["category"],
            "📌 기타"
        )

        priority_text = {
            1: "낮음",
            2: "보통",
            3: "높음"
        }.get(
            schedule["priority"],
            "보통"
        )

        status_text = (
            "☑ 완료"
            if schedule["completed"]
            else "☐ 미완료"
        )

        memo = (
            schedule["memo"]
            if schedule["memo"]
            else "메모 없음"
        )

        # -------------------------------------------------
        # 반복 일정 상세
        # -------------------------------------------------

        if source == "recurring":

            frequency_text = (
                "매일"
                if schedule["frequency"] == "daily"
                else "매주"
            )

            detail = f"""
<b>{schedule["title"]}</b>

{recurring_text}

📅 발생 날짜
{schedule["date"]}

⏰ {schedule["start_time"]} ~ {schedule["end_time"]}

🔁 {frequency_text}

{category_text}

우선순위: {priority_text}

상태: {status_text}

📝 메모
{memo}
"""

        # -------------------------------------------------
        # 일반 일정 상세
        # -------------------------------------------------

        else:

            detail = f"""
<b>{schedule["title"]}</b>

{recurring_text}

📅 {schedule["date"]}

⏰ {schedule["start_time"]} ~ {schedule["end_time"]}

{category_text}

우선순위: {priority_text}

상태: {status_text}

📝 메모
{memo}
"""

        self.detail_label.setText(
            detail
        )

    # =================================================
    # 일정 삭제
    # =================================================

    def delete_schedule(self):

        item = (
            self.schedule_list.currentItem()
        )

        if item is None:

            QMessageBox.information(
                self,
                "알림",
                "삭제할 일정을 선택하세요."
            )

            return

        item_data = item.data(
            Qt.UserRole
        )

        source = item_data[0]

        # -------------------------------------------------
        # 일반 일정
        # -------------------------------------------------

        if source == "schedule":

            schedule_id = item_data[1]

            schedule = (
                self.db.get_schedule(
                    schedule_id
                )
            )

            if schedule is None:
                return

            question = (
                f'"{schedule["title"]}" '
                "일정을 삭제하시겠습니까?"
            )

        # -------------------------------------------------
        # 반복 일정
        # -------------------------------------------------

        else:

            recurring_id = item_data[1]

            schedule = (
                self.db.get_recurring_schedule(
                    recurring_id
                )
            )

            if schedule is None:
                return

            question = (
                f'"{schedule["title"]}" '
                "반복 규칙 전체를 삭제하시겠습니까?"
            )

        answer = QMessageBox.question(
            self,
            "일정 삭제",
            question
        )

        if answer != QMessageBox.Yes:

            return

        # 일반 일정 삭제
        if source == "schedule":

            self.db.delete_schedule(
                schedule_id
            )

            refresh_date = (
                schedule["date"]
            )

        # 반복 일정 삭제
        else:

            self.db.delete_recurring_schedule(
                recurring_id
            )

            refresh_date = (
                self.current_date_string
            )

        self.update_calendar_marks()

        self.load_schedules_for_date(
            refresh_date
        )

    # =================================================
    # Calendar 일정 표시
    # =================================================

    def update_calendar_marks(self):

        year = self.calendar.yearShown()

        month = self.calendar.monthShown()

        dates = (
            self.db.get_schedule_dates_for_month(
                year,
                month
            )
        )

        # 현재 달의 표시 초기화
        for day in range(
            1,
            32
        ):

            date = QDate(
                year,
                month,
                day
            )

            if date.isValid():

                self.calendar.setDateTextFormat(
                    date,
                    QTextCharFormat()
                )

        # 일정이 있는 날짜의 스타일
        format_with_schedule = (
            QTextCharFormat()
        )

        format_with_schedule.setForeground(
            QColor("#8ab4f8")
        )

        format_with_schedule.setFontWeight(
            75
        )

        for date_string in dates:

            date = QDate.fromString(
                date_string,
                "yyyy-MM-dd"
            )

            if date.isValid():

                self.calendar.setDateTextFormat(
                    date,
                    format_with_schedule
                )

    # =================================================
    # 시간표
    # =================================================

    def get_day_name(self):

        return [
            "월",
            "화",
            "수",
            "목",
            "금",
            "토",
            "일"
        ][
            datetime.now().weekday()
        ]

    def update_timetable(self):

        self.timetable_table.setRowCount(
            0
        )

        timetable = (
            self.db.get_all_timetable()
        )

        now = datetime.now()

        current_day = self.get_day_name()

        current_class = None

        for item in timetable:

            row = (
                self.timetable_table.rowCount()
            )

            self.timetable_table.insertRow(
                row
            )

            status = ""

            # 현재 요일 확인
            if item["day"] == current_day:

                try:

                    start = datetime.strptime(
                        item["start_time"],
                        "%H:%M"
                    )

                    end = datetime.strptime(
                        item["end_time"],
                        "%H:%M"
                    )

                    start_dt = now.replace(
                        hour=start.hour,
                        minute=start.minute,
                        second=0,
                        microsecond=0
                    )

                    end_dt = now.replace(
                        hour=end.hour,
                        minute=end.minute,
                        second=0,
                        microsecond=0
                    )

                    if (
                        start_dt
                        <= now
                        < end_dt
                    ):

                        status = "▶ 진행 중"

                        current_class = item

                except ValueError:

                    pass

            values = [
                item["day"],
                (
                    f'{item["start_time"]} ~ '
                    f'{item["end_time"]}'
                ),
                item["title"],
                status,
                str(item["id"])
            ]

            for column, value in enumerate(
                values
            ):

                table_item = (
                    QTableWidgetItem(
                        value
                    )
                )

                self.timetable_table.setItem(
                    row,
                    column,
                    table_item
                )

            # 현재 수업 강조
            if status:

                for column in range(4):

                    table_item = (
                        self.timetable_table.item(
                            row,
                            column
                        )
                    )

                    table_item.setBackground(
                        QColor("#3c5a7a")
                    )

        # 현재 수업 표시
        if current_class:

            self.current_class_label.setText(
                f'▶ 현재 진행 중: '
                f'{current_class["title"]} '
                f'('
                f'{current_class["start_time"]}'
                f' ~ '
                f'{current_class["end_time"]}'
                f')'
            )

        else:

            self.current_class_label.setText(
                "현재 진행 중인 시간표가 없습니다."
            )

    # =================================================
    # 시간표 추가
    # =================================================

    def add_timetable(self):

        dialog = TimetableDialog(
            self
        )

        if dialog.exec() != QDialog.Accepted:

            return

        data = dialog.get_data()

        self.db.add_timetable(
            day=data["day"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            title=data["title"]
        )

        self.update_timetable()

    # =================================================
    # 시간표 수정
    # =================================================

    def edit_timetable(self):

        row = (
            self.timetable_table.currentRow()
        )

        if row < 0:

            QMessageBox.information(
                self,
                "알림",
                "수정할 시간표를 선택하세요."
            )

            return

        id_item = (
            self.timetable_table.item(
                row,
                4
            )
        )

        timetable_id = int(
            id_item.text()
        )

        timetable = None

        for item in self.db.get_all_timetable():

            if item["id"] == timetable_id:

                timetable = item

                break

        if timetable is None:

            return

        dialog = TimetableDialog(
            self,
            timetable=timetable
        )

        if dialog.exec() != QDialog.Accepted:

            return

        data = dialog.get_data()

        self.db.update_timetable(
            timetable_id=timetable_id,
            day=data["day"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            title=data["title"]
        )

        self.update_timetable()

    # =================================================
    # 시간표 삭제
    # =================================================

    def delete_timetable(self):

        row = (
            self.timetable_table.currentRow()
        )

        if row < 0:

            QMessageBox.information(
                self,
                "알림",
                "삭제할 시간표를 선택하세요."
            )

            return

        id_item = (
            self.timetable_table.item(
                row,
                4
            )
        )

        timetable_id = int(
            id_item.text()
        )

        timetable = None

        for item in self.db.get_all_timetable():

            if item["id"] == timetable_id:

                timetable = item

                break

        if timetable is None:

            return

        answer = QMessageBox.question(
            self,
            "시간표 삭제",
            f'"{timetable["title"]}"을 삭제하시겠습니까?'
        )

        if answer != QMessageBox.Yes:

            return

        self.db.delete_timetable(
            timetable_id
        )

        self.update_timetable()

    # =================================================
    # 시계
    # =================================================

    def update_clock(self):

        now = datetime.now()

        self.date_label.setText(
            now.strftime(
                "%Y년 %m월 %d일"
            )
        )

        self.clock_label.setText(
            now.strftime(
                "%H:%M:%S"
            )
        )

    # =================================================
    # 전체 갱신
    # =================================================

    def update_everything(self):

        self.update_clock()

        self.update_timetable()

    # =================================================
    # 위젯 이동
    # =================================================

    def mousePressEvent(
        self,
        event
    ):

        if event.button() == Qt.LeftButton:

            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            event.accept()

    def mouseMoveEvent(
        self,
        event
    ):

        if (
            event.buttons()
            & Qt.LeftButton
        ):

            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

            event.accept()

    # =================================================
    # 종료
    # =================================================

    def closeEvent(
        self,
        event
    ):

        self.db.close()

        event.accept()


# =====================================================
# 프로그램 실행
# =====================================================

def main():

    app = QApplication(
        sys.argv
    )

    window = DesktopPlanner()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":

    main()