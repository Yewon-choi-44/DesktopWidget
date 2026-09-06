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

        if schedule:
            self.setWindowTitle("일정 수정")
        else:
            self.setWindowTitle("일정 추가")

        self.setFixedWidth(400)

        layout = QVBoxLayout(self)

        # ---------------------------------------------
        # 날짜
        # ---------------------------------------------

        layout.addWidget(QLabel("날짜"))

        self.date_edit = QDateEdit()

        self.date_edit.setCalendarPopup(True)

        if schedule:

            self.date_edit.setDate(
                QDate.fromString(
                    schedule["date"],
                    "yyyy-MM-dd"
                )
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

        # ---------------------------------------------
        # 시작 시간
        # ---------------------------------------------

        layout.addWidget(
            QLabel("시작 시간")
        )

        self.start_time_edit = QTimeEdit()

        self.start_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if schedule:

            self.start_time_edit.setTime(
                QTime.fromString(
                    schedule["start_time"],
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

        # ---------------------------------------------
        # 종료 시간
        # ---------------------------------------------

        layout.addWidget(
            QLabel("종료 시간")
        )

        self.end_time_edit = QTimeEdit()

        self.end_time_edit.setDisplayFormat(
            "HH:mm"
        )

        if schedule:

            self.end_time_edit.setTime(
                QTime.fromString(
                    schedule["end_time"],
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

        # ---------------------------------------------
        # 제목
        # ---------------------------------------------

        layout.addWidget(
            QLabel("일정")
        )

        self.title_edit = QLineEdit()

        self.title_edit.setPlaceholderText(
            "예: Python 공부"
        )

        if schedule:

            self.title_edit.setText(
                schedule["title"]
            )

        layout.addWidget(
            self.title_edit
        )

        # ---------------------------------------------
        # 카테고리
        # ---------------------------------------------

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

            index = self.category_combo.findData(
                schedule["category"]
            )

            if index >= 0:

                self.category_combo.setCurrentIndex(
                    index
                )

        layout.addWidget(
            self.category_combo
        )

        # ---------------------------------------------
        # 우선순위
        # ---------------------------------------------

        layout.addWidget(
            QLabel("우선순위")
        )

        self.priority_spin = QSpinBox()

        self.priority_spin.setRange(
            1,
            3
        )

        self.priority_spin.setValue(
            schedule["priority"]
            if schedule
            else 2
        )

        layout.addWidget(
            self.priority_spin
        )

        # ---------------------------------------------
        # 메모
        # ---------------------------------------------

        layout.addWidget(
            QLabel("메모")
        )

        self.memo_edit = QTextEdit()

        self.memo_edit.setPlaceholderText(
            "일정에 대한 메모를 입력하세요."
        )

        if schedule:

            self.memo_edit.setPlainText(
                schedule["memo"]
            )

        layout.addWidget(
            self.memo_edit
        )

        # ---------------------------------------------
        # 완료 여부
        # ---------------------------------------------

        self.completed_check = QCheckBox(
            "완료된 일정"
        )

        if schedule:

            self.completed_check.setChecked(
                bool(schedule["completed"])
            )

        layout.addWidget(
            self.completed_check
        )

        # ---------------------------------------------
        # 버튼
        # ---------------------------------------------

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

    def validate(self):

        title = self.title_edit.text().strip()

        if not title:

            QMessageBox.warning(
                self,
                "입력 오류",
                "일정 제목을 입력하세요."
            )

            return

        start = self.start_time_edit.time()
        end = self.end_time_edit.time()

        if end <= start:

            QMessageBox.warning(
                self,
                "시간 오류",
                "종료 시간은 시작 시간보다 늦어야 합니다."
            )

            return

        self.accept()

    def get_data(self):

        return {
            "title": self.title_edit.text().strip(),

            "date": self.date_edit.date().toString(
                "yyyy-MM-dd"
            ),

            "start_time": self.start_time_edit.time().toString(
                "HH:mm"
            ),

            "end_time": self.end_time_edit.time().toString(
                "HH:mm"
            ),

            "category": self.category_combo.currentData(),

            "priority": self.priority_spin.value(),

            "memo": self.memo_edit.toPlainText().strip(),

            "completed": int(
                self.completed_check.isChecked()
            ),
        }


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
            self.setWindowTitle("시간표 수정")
        else:
            self.setWindowTitle("시간표 추가")

        self.setFixedWidth(360)

        layout = QVBoxLayout(self)

        # ---------------------------------------------
        # 요일
        # ---------------------------------------------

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

            index = self.day_combo.findText(
                timetable["day"]
            )

            if index >= 0:

                self.day_combo.setCurrentIndex(
                    index
                )

        layout.addWidget(
            self.day_combo
        )

        # ---------------------------------------------
        # 시작 시간
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 종료 시간
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 과목 / 활동
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 버튼
        # ---------------------------------------------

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

    def validate(self):

        title = self.title_edit.text().strip()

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

    def get_data(self):

        return {
            "day": self.day_combo.currentText(),

            "start_time": self.start_time_edit.time().toString(
                "HH:mm"
            ),

            "end_time": self.end_time_edit.time().toString(
                "HH:mm"
            ),

            "title": self.title_edit.text().strip()
        }


# =====================================================
# 메인 위젯
# =====================================================

class DesktopPlanner(QWidget):

    def __init__(self):

        super().__init__()

        # ---------------------------------------------
        # 데이터베이스
        # ---------------------------------------------

        self.db = Database()

        # ---------------------------------------------
        # 기존 JSON 데이터 → SQLite
        # ---------------------------------------------

        self.migrate_json_data()

        # ---------------------------------------------
        # UI 생성
        # ---------------------------------------------

        self.create_ui()

        # ---------------------------------------------
        # 초기 상태
        # ---------------------------------------------

        self.select_today()

        self.update_calendar_marks()

        self.update_timetable()

        self.update_clock()

        # ---------------------------------------------
        # 1초마다 갱신
        # ---------------------------------------------

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_everything
        )

        self.timer.start(1000)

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

        # ---------------------------------------------
        # 일정 마이그레이션
        # ---------------------------------------------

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
                        memo=""
                    )

        # ---------------------------------------------
        # 시간표 마이그레이션
        # ---------------------------------------------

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
            750,
            700
        )

        self.resize(
            850,
            780
        )

        # 바탕화면 위젯 형태
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            15,
            15,
            15,
            15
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
        # 탭
        # =================================================

        self.tabs = QTabWidget()

        # =================================================
        # 일정 탭
        # =================================================

        self.schedule_tab = QWidget()

        schedule_layout = QHBoxLayout(
            self.schedule_tab
        )

        # ---------------------------------------------
        # Calendar
        # ---------------------------------------------

        self.calendar = QCalendarWidget()

        self.calendar.setGridVisible(
            True
        )

        self.calendar.clicked.connect(
            self.on_date_selected
        )

        schedule_layout.addWidget(
            self.calendar,
            1
        )

        # ---------------------------------------------
        # 오른쪽 일정 영역
        # ---------------------------------------------

        schedule_right = QVBoxLayout()

        # ---------------------------------------------
        # 검색
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 카테고리 필터
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 선택 날짜
        # ---------------------------------------------

        self.selected_date_label = QLabel()

        self.selected_date_label.setObjectName(
            "sectionTitle"
        )

        schedule_right.addWidget(
            self.selected_date_label
        )

        # ---------------------------------------------
        # 일정 목록
        # ---------------------------------------------

        self.schedule_list = QListWidget()

        self.schedule_list.itemDoubleClicked.connect(
            self.edit_schedule
        )

        self.schedule_list.itemClicked.connect(
            self.show_schedule_detail
        )

        schedule_right.addWidget(
            self.schedule_list
        )

        # ---------------------------------------------
        # 일정 상세 정보
        # ---------------------------------------------

        self.detail_label = QLabel()

        self.detail_label.setWordWrap(
            True
        )

        self.detail_label.setObjectName(
            "scheduleDetail"
        )

        self.detail_label.setMinimumHeight(
            150
        )

        self.detail_label.setText(
            "일정을 선택하면 상세 정보가 표시됩니다."
        )

        schedule_right.addWidget(
            self.detail_label
        )

        # ---------------------------------------------
        # 일정 버튼
        # ---------------------------------------------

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

        # ---------------------------------------------
        # 시간표 버튼
        # ---------------------------------------------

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

            # 완료 상태
            if schedule["completed"]:

                status = "☑"

            else:

                status = "☐"

            # 우선순위
            priority_text = {
                1: "낮음",
                2: "보통",
                3: "높음"
            }.get(
                schedule["priority"],
                "보통"
            )

            # 카테고리
            category_text = {
                "study": "📚",
                "work": "💼",
                "personal": "👤",
                "exercise": "🏃",
                "etc": "📌"
            }.get(
                schedule["category"],
                "📌"
            )

            text = (
                f"{status} "
                f"{schedule['start_time']} ~ "
                f"{schedule['end_time']}   "
                f"{category_text} "
                f"{schedule['title']}   "
                f"[{priority_text}]"
            )

            item = QListWidgetItem(
                text
            )

            # SQLite의 일정 ID를
            # QListWidgetItem 내부에 저장
            item.setData(
                Qt.UserRole,
                schedule["id"]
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

        # 새 일정 추가
        # 반환값은 SQLite가 생성한 일정 ID
        schedule_id = self.db.add_schedule(
            title=data["title"],
            date=data["date"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            category=data["category"],
            priority=data["priority"],
            memo=data["memo"]
        )

        # 사용자가 처음부터
        # "완료된 일정"을 체크한 경우
        if data["completed"]:

            self.db.set_schedule_completed(
                schedule_id,
                1
            )

        # 캘린더 갱신
        self.update_calendar_marks()

        # 새 일정이 추가된 날짜로 이동
        self.on_date_selected(
            QDate.fromString(
                data["date"],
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

        # 목록에 저장해둔 SQLite ID
        schedule_id = item.data(
            Qt.UserRole
        )

        schedule = self.db.get_schedule(
            schedule_id
        )

        if schedule is None:
            return

        dialog = ScheduleDialog(
            self,
            schedule=schedule
        )

        if dialog.exec() != QDialog.Accepted:

            return

        data = dialog.get_data()

        self.db.update_schedule(
            schedule_id=schedule_id,
            title=data["title"],
            date=data["date"],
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
                data["date"],
                "yyyy-MM-dd"
            )
        )

    # =================================================
    # 일정 완료 / 미완료
    # =================================================

    def toggle_schedule_completed(self):

        item = (
            self.schedule_list.currentItem()
        )

        if item is None:

            QMessageBox.information(
                self,
                "알림",
                "완료 상태를 변경할 일정을 선택하세요."
            )

            return

        schedule_id = item.data(
            Qt.UserRole
        )

        schedule = self.db.get_schedule(
            schedule_id
        )

        if schedule is None:
            return

        # 현재 상태가 1이면 0으로
        # 현재 상태가 0이면 1로
        new_status = (
            0
            if schedule["completed"]
            else 1
        )

        self.db.set_schedule_completed(
            schedule_id,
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

        schedule_id = item.data(
            Qt.UserRole
        )

        schedule = self.db.get_schedule(
            schedule_id
        )

        if schedule is None:
            return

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

        memo = schedule["memo"]

        if not memo:

            memo = "메모 없음"

        detail = f"""
<b>{schedule["title"]}</b>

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

        schedule_id = item.data(
            Qt.UserRole
        )

        schedule = self.db.get_schedule(
            schedule_id
        )

        if schedule is None:
            return

        answer = QMessageBox.question(
            self,
            "일정 삭제",
            f'"{schedule["title"]}" 일정을 삭제하시겠습니까?'
        )

        if answer != QMessageBox.Yes:

            return

        self.db.delete_schedule(
            schedule_id
        )

        self.update_calendar_marks()

        self.load_schedules_for_date(
            schedule["date"]
        )

    # =================================================
    # 캘린더 일정 표시
    # =================================================

    def update_calendar_marks(self):

        schedules = (
            self.db.get_all_schedules()
        )

        dates = set(
            item["date"]
            for item in schedules
        )

        # 현재 표시 중인 달의 날짜 서식 초기화
        for day in range(1, 32):

            date = QDate(
                self.calendar.yearShown(),
                self.calendar.monthShown(),
                day
            )

            if date.isValid():

                self.calendar.setDateTextFormat(
                    date,
                    QTextCharFormat()
                )

        # 일정이 있는 날짜 스타일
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

            # 현재 요일인지 확인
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

                    # 현재 시간이 수업 시간 안에 있는가?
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

                table_item = QTableWidgetItem(
                    value
                )

                self.timetable_table.setItem(
                    row,
                    column,
                    table_item
                )

            # 현재 진행 중인 시간표 강조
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

    def mousePressEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            event.accept()

    def mouseMoveEvent(self, event):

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
    # 프로그램 종료
    # =================================================

    def closeEvent(self, event):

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