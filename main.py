import sys
from datetime import datetime

from PySide6.QtCore import (
    Qt,
    QTimer,
    QDate,
    QTime,
)
from PySide6.QtGui import QTextCharFormat, QColor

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
)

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

        self.setFixedWidth(360)

        layout = QVBoxLayout(self)

        # ---------------------------------------------
        # 날짜
        # ---------------------------------------------

        layout.addWidget(
            QLabel("날짜")
        )

        self.date_edit = QDateEdit()

        self.date_edit.setCalendarPopup(True)

        if schedule:

            date = QDate.fromString(
                schedule["date"],
                "yyyy-MM-dd"
            )

            self.date_edit.setDate(date)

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

            time = QTime.fromString(
                schedule["time"],
                "HH:mm"
            )

            self.start_time_edit.setTime(
                time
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

            time = QTime.fromString(
                schedule.get(
                    "end_time",
                    schedule["time"]
                ),
                "HH:mm"
            )

            self.end_time_edit.setTime(
                time
            )

        else:

            start = QTime.currentTime()

            end = start.addSecs(3600)

            self.end_time_edit.setTime(
                end
            )

        layout.addWidget(
            self.end_time_edit
        )

        # ---------------------------------------------
        # 일정 제목
        # ---------------------------------------------

        layout.addWidget(
            QLabel("일정")
        )

        self.title_edit = QLineEdit()

        self.title_edit.setPlaceholderText(
            "예: AI 프로젝트 회의"
        )

        if schedule:

            self.title_edit.setText(
                schedule["title"]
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
            "date": self.date_edit.date().toString(
                "yyyy-MM-dd"
            ),

            "time": self.start_time_edit.time().toString(
                "HH:mm"
            ),

            "end_time": self.end_time_edit.time().toString(
                "HH:mm"
            ),

            "title": self.title_edit.text().strip()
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
                    timetable["time"],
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
                    timetable.get(
                        "end_time",
                        timetable["time"]
                    ),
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
        # 과목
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
            "day": self.day_combo.currentText(),

            "time": self.start_time_edit.time().toString(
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
        # 데이터
        # ---------------------------------------------

        self.data_manager = DataManager()

        self.schedules = (
            self.data_manager.load_schedules()
        )

        self.timetable = (
            self.data_manager.load_timetable()
        )

        # ---------------------------------------------
        # 기본 창 설정
        # ---------------------------------------------

        self.setWindowTitle(
            "Desktop Planner"
        )

        self.setMinimumSize(
            700,
            650
        )

        self.resize(
            800,
            750
        )

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        # ---------------------------------------------
        # UI
        # ---------------------------------------------

        self.create_ui()

        # ---------------------------------------------
        # 초기 데이터
        # ---------------------------------------------

        self.select_today()

        self.update_calendar_marks()

        self.update_clock()

        self.update_timetable()

        # ---------------------------------------------
        # 타이머
        # ---------------------------------------------

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_everything
        )

        self.timer.start(
            1000
        )

    # =================================================
    # UI 생성
    # =================================================

    def create_ui(self):

        main_layout = QVBoxLayout(self)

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
        # 메인 탭
        # =================================================

        self.tabs = QTabWidget()

        # ---------------------------------------------
        # 일정 탭
        # ---------------------------------------------

        self.schedule_tab = QWidget()

        schedule_layout = QHBoxLayout(
            self.schedule_tab
        )

        # 달력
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

        # 일정 영역
        schedule_right = QVBoxLayout()

        self.selected_date_label = QLabel()

        self.selected_date_label.setObjectName(
            "sectionTitle"
        )

        schedule_right.addWidget(
            self.selected_date_label
        )

        self.schedule_list = QListWidget()

        self.schedule_list.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        schedule_right.addWidget(
            self.schedule_list
        )

        # 일정 버튼
        schedule_buttons = QHBoxLayout()

        add_button = QPushButton(
            "＋ 일정 추가"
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

        delete_button = QPushButton(
            "삭제"
        )

        delete_button.clicked.connect(
            self.delete_schedule
        )

        schedule_buttons.addWidget(
            add_button
        )

        schedule_buttons.addWidget(
            edit_button
        )

        schedule_buttons.addWidget(
            delete_button
        )

        schedule_right.addLayout(
            schedule_buttons
        )

        schedule_layout.addLayout(
            schedule_right,
            1
        )

        self.tabs.addTab(
            self.schedule_tab,
            "📅 일정"
        )

        # ---------------------------------------------
        # 시간표 탭
        # ---------------------------------------------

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
            4
        )

        self.timetable_table.setHorizontalHeaderLabels([
            "요일",
            "시간",
            "과목 / 활동",
            "상태"
        ])

        self.timetable_table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.timetable_table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        header = self.timetable_table.horizontalHeader()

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

        timetable_buttons = QHBoxLayout()

        add_timetable_button = QPushButton(
            "＋ 시간표 추가"
        )

        add_timetable_button.clicked.connect(
            self.add_timetable
        )

        edit_timetable_button = QPushButton(
            "수정"
        )

        edit_timetable_button.clicked.connect(
            self.edit_timetable
        )

        delete_timetable_button = QPushButton(
            "삭제"
        )

        delete_timetable_button.clicked.connect(
            self.delete_timetable
        )

        timetable_buttons.addWidget(
            add_timetable_button
        )

        timetable_buttons.addWidget(
            edit_timetable_button
        )

        timetable_buttons.addWidget(
            delete_timetable_button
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
        # 스타일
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
            QComboBox {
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
        """)

    # =================================================
    # 날짜
    # =================================================

    def select_today(self):

        today = QDate.currentDate()

        self.calendar.setSelectedDate(
            today
        )

        self.on_date_selected(
            today
        )

    def on_date_selected(self, date):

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

    def get_schedules_for_date(
        self,
        date_string
    ):

        schedules = [
            item
            for item in self.schedules
            if item["date"] == date_string
        ]

        return sorted(
            schedules,
            key=lambda x: x["time"]
        )

    def load_schedules_for_date(
        self,
        date_string
    ):

        self.schedule_list.clear()

        schedules = self.get_schedules_for_date(
            date_string
        )

        for schedule in schedules:

            text = (
                f'{schedule["time"]}'
                f' ~ '
                f'{schedule.get("end_time", "")}'
                f'    '
                f'{schedule["title"]}'
            )

            self.schedule_list.addItem(
                text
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

        self.schedules.append(
            data
        )

        self.data_manager.save_schedules(
            self.schedules
        )

        self.update_calendar_marks()

        self.on_date_selected(
            self.selected_date
        )

    # =================================================
    # 일정 수정
    # =================================================

    def edit_schedule(self):

        row = self.schedule_list.currentRow()

        if row < 0:

            QMessageBox.information(
                self,
                "알림",
                "수정할 일정을 선택하세요."
            )

            return

        date_string = (
            self.selected_date.toString(
                "yyyy-MM-dd"
            )
        )

        schedules = self.get_schedules_for_date(
            date_string
        )

        if row >= len(schedules):
            return

        target = schedules[row]

        dialog = ScheduleDialog(
            self,
            schedule=target
        )

        if dialog.exec() != QDialog.Accepted:
            return

        new_data = dialog.get_data()

        index = self.schedules.index(
            target
        )

        self.schedules[index] = new_data

        self.data_manager.save_schedules(
            self.schedules
        )

        self.update_calendar_marks()

        self.on_date_selected(
            self.selected_date
        )

    # =================================================
    # 일정 삭제
    # =================================================

    def delete_schedule(self):

        row = self.schedule_list.currentRow()

        if row < 0:

            QMessageBox.information(
                self,
                "알림",
                "삭제할 일정을 선택하세요."
            )

            return

        date_string = (
            self.selected_date.toString(
                "yyyy-MM-dd"
            )
        )

        schedules = self.get_schedules_for_date(
            date_string
        )

        if row >= len(schedules):
            return

        target = schedules[row]

        answer = QMessageBox.question(
            self,
            "일정 삭제",
            f'"{target["title"]}" 일정을 삭제하시겠습니까?'
        )

        if answer != QMessageBox.Yes:
            return

        self.schedules.remove(
            target
        )

        self.data_manager.save_schedules(
            self.schedules
        )

        self.update_calendar_marks()

        self.on_date_selected(
            self.selected_date
        )

    # =================================================
    # 캘린더 일정 표시
    # =================================================

    def update_calendar_marks(self):

        # 기본 날짜 서식
        default_format = QTextCharFormat()

        self.calendar.setDateTextFormat(
            QDate(),
            default_format
        )

        # 일정이 존재하는 날짜
        dates = set(
            item["date"]
            for item in self.schedules
        )

        format_with_schedule = QTextCharFormat()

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

        weekday = datetime.now().weekday()

        return [
            "월",
            "화",
            "수",
            "목",
            "금",
            "토",
            "일"
        ][weekday]

    def update_timetable(self):

        self.timetable_table.setRowCount(
            0
        )

        day_order = {
            "월": 0,
            "화": 1,
            "수": 2,
            "목": 3,
            "금": 4,
            "토": 5,
            "일": 6
        }

        sorted_items = sorted(
            self.timetable,
            key=lambda x: (
                day_order.get(
                    x["day"],
                    99
                ),
                x["time"]
            )
        )

        now = datetime.now()

        current_day = self.get_day_name()

        current_class = None

        for item in sorted_items:

            row = (
                self.timetable_table.rowCount()
            )

            self.timetable_table.insertRow(
                row
            )

            start = item["time"]

            end = item.get(
                "end_time",
                "23:59"
            )

            time_text = (
                f"{start} ~ {end}"
            )

            status = ""

            # 현재 수업인지 확인
            if item["day"] == current_day:

                try:

                    start_dt = datetime.strptime(
                        start,
                        "%H:%M"
                    )

                    end_dt = datetime.strptime(
                        end,
                        "%H:%M"
                    )

                    start_dt = now.replace(
                        hour=start_dt.hour,
                        minute=start_dt.minute,
                        second=0,
                        microsecond=0
                    )

                    end_dt = now.replace(
                        hour=end_dt.hour,
                        minute=end_dt.minute,
                        second=0,
                        microsecond=0
                    )

                    if start_dt <= now < end_dt:

                        status = "▶ 진행 중"

                        current_class = item

                except ValueError:

                    pass

            values = [
                item["day"],
                time_text,
                item["title"],
                status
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
                f'({current_class["time"]}'
                f' ~ '
                f'{current_class.get("end_time", "")})'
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

        self.timetable.append(
            data
        )

        self.data_manager.save_timetable(
            self.timetable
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

        sorted_items = self.get_sorted_timetable()

        if row >= len(sorted_items):
            return

        target = sorted_items[row]

        dialog = TimetableDialog(
            self,
            timetable=target
        )

        if dialog.exec() != QDialog.Accepted:
            return

        new_data = dialog.get_data()

        index = self.timetable.index(
            target
        )

        self.timetable[index] = new_data

        self.data_manager.save_timetable(
            self.timetable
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

        sorted_items = self.get_sorted_timetable()

        if row >= len(sorted_items):
            return

        target = sorted_items[row]

        answer = QMessageBox.question(
            self,
            "시간표 삭제",
            f'"{target["title"]}"을 삭제하시겠습니까?'
        )

        if answer != QMessageBox.Yes:
            return

        self.timetable.remove(
            target
        )

        self.data_manager.save_timetable(
            self.timetable
        )

        self.update_timetable()

    # =================================================
    # 시간표 정렬
    # =================================================

    def get_sorted_timetable(self):

        day_order = {
            "월": 0,
            "화": 1,
            "수": 2,
            "목": 3,
            "금": 4,
            "토": 5,
            "일": 6
        }

        return sorted(
            self.timetable,
            key=lambda x: (
                day_order.get(
                    x["day"],
                    99
                ),
                x["time"]
            )
        )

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
    # 1초마다 갱신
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


# =====================================================
# 프로그램 시작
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