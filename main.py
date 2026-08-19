import sys
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QDate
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
)

from data_manager import DataManager


# =====================================================
# 일정 추가 창
# =====================================================

class ScheduleDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("일정 추가")
        self.setFixedWidth(350)

        layout = QVBoxLayout(self)

        # 날짜
        layout.addWidget(QLabel("날짜"))

        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())

        layout.addWidget(self.date_edit)

        # 시간
        layout.addWidget(QLabel("시간"))

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm")

        layout.addWidget(self.time_edit)

        # 일정 제목
        layout.addWidget(QLabel("일정"))

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("예: AI 프로젝트 회의")

        layout.addWidget(self.title_edit)

        # 버튼
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def get_data(self):

        return {
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "time": self.time_edit.time().toString("HH:mm"),
            "title": self.title_edit.text().strip()
        }


# =====================================================
# 시간표 추가 창
# =====================================================

class TimetableDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("시간표 추가")
        self.setFixedWidth(350)

        layout = QVBoxLayout(self)

        # 요일
        layout.addWidget(QLabel("요일"))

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

        layout.addWidget(self.day_combo)

        # 시간
        layout.addWidget(QLabel("시간"))

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm")

        layout.addWidget(self.time_edit)

        # 과목
        layout.addWidget(QLabel("과목 / 활동"))

        self.title_edit = QLineEdit()

        self.title_edit.setPlaceholderText(
            "예: 딥러닝 공부"
        )

        layout.addWidget(self.title_edit)

        # 버튼
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def get_data(self):

        return {
            "day": self.day_combo.currentText(),
            "time": self.time_edit.time().toString("HH:mm"),
            "title": self.title_edit.text().strip()
        }


# =====================================================
# 메인 위젯
# =====================================================

class DesktopPlanner(QWidget):

    def __init__(self):

        super().__init__()

        self.data_manager = DataManager()

        self.schedules = self.data_manager.load_schedules()
        self.timetable = self.data_manager.load_timetable()

        self.setWindowTitle("Desktop Planner")

        self.setMinimumSize(380, 550)

        # 바탕화면 위젯처럼 보이게 설정
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        self.create_ui()

        self.load_today_schedules()
        self.load_timetable()

        self.start_clock()

    # =================================================
    # UI 생성
    # =================================================

    def create_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            15, 15, 15, 15
        )

        # ---------------------------------------------
        # 상단
        # ---------------------------------------------

        self.date_label = QLabel()

        self.date_label.setObjectName("dateLabel")

        main_layout.addWidget(
            self.date_label
        )

        self.clock_label = QLabel()

        self.clock_label.setObjectName("clockLabel")

        main_layout.addWidget(
            self.clock_label
        )

        # ---------------------------------------------
        # 탭
        # ---------------------------------------------

        self.tabs = QTabWidget()

        # 일정 탭
        self.schedule_tab = QWidget()

        schedule_layout = QVBoxLayout(
            self.schedule_tab
        )

        self.schedule_list = QListWidget()

        schedule_layout.addWidget(
            self.schedule_list
        )

        schedule_buttons = QHBoxLayout()

        add_schedule_button = QPushButton(
            "일정 추가"
        )

        add_schedule_button.clicked.connect(
            self.add_schedule
        )

        delete_schedule_button = QPushButton(
            "삭제"
        )

        delete_schedule_button.clicked.connect(
            self.delete_schedule
        )

        schedule_buttons.addWidget(
            add_schedule_button
        )

        schedule_buttons.addWidget(
            delete_schedule_button
        )

        schedule_layout.addLayout(
            schedule_buttons
        )

        # 시간표 탭
        self.timetable_tab = QWidget()

        timetable_layout = QVBoxLayout(
            self.timetable_tab
        )

        self.timetable_list = QListWidget()

        timetable_layout.addWidget(
            self.timetable_list
        )

        timetable_buttons = QHBoxLayout()

        add_timetable_button = QPushButton(
            "시간표 추가"
        )

        add_timetable_button.clicked.connect(
            self.add_timetable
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
            delete_timetable_button
        )

        timetable_layout.addLayout(
            timetable_buttons
        )

        self.tabs.addTab(
            self.schedule_tab,
            "📅 일정"
        )

        self.tabs.addTab(
            self.timetable_tab,
            "📚 시간표"
        )

        main_layout.addWidget(
            self.tabs
        )

        # ---------------------------------------------
        # 닫기 버튼
        # ---------------------------------------------

        close_button = QPushButton("✕")

        close_button.setFixedWidth(30)

        close_button.clicked.connect(
            self.close
        )

        close_layout = QHBoxLayout()

        close_layout.addStretch()

        close_layout.addWidget(
            close_button
        )

        main_layout.addLayout(
            close_layout
        )

        # ---------------------------------------------
        # 스타일
        # ---------------------------------------------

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
                font-size: 32px;
                font-weight: bold;
            }

            QTabWidget::pane {
                border: none;
            }

            QTabBar::tab {
                padding: 8px 15px;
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
                border: 1px solid #5f6368;
                border-radius: 5px;
                padding: 6px;
            }
        """)

    # =================================================
    # 시계
    # =================================================

    def start_clock(self):

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update_clock
        )

        self.timer.start(1000)

        self.update_clock()

    def update_clock(self):

        now = datetime.now()

        self.date_label.setText(
            now.strftime("%Y년 %m월 %d일")
        )

        self.clock_label.setText(
            now.strftime("%H:%M:%S")
        )

    # =================================================
    # 일정
    # =================================================

    def load_today_schedules(self):

        self.schedule_list.clear()

        today = datetime.now().strftime(
            "%Y-%m-%d"
        )

        today_schedules = [
            item
            for item in self.schedules
            if item["date"] == today
        ]

        today_schedules.sort(
            key=lambda x: x["time"]
        )

        for schedule in today_schedules:

            text = (
                f'{schedule["time"]}   '
                f'{schedule["title"]}'
            )

            item = QListWidgetItem(text)

            self.schedule_list.addItem(item)

    def add_schedule(self):

        dialog = ScheduleDialog(self)

        if dialog.exec() != QDialog.Accepted:
            return

        data = dialog.get_data()

        if not data["title"]:

            QMessageBox.warning(
                self,
                "입력 오류",
                "일정 제목을 입력하세요."
            )

            return

        self.schedules.append(data)

        self.data_manager.save_schedules(
            self.schedules
        )

        self.load_today_schedules()

    def delete_schedule(self):

        row = self.schedule_list.currentRow()

        if row < 0:
            return

        today = datetime.now().strftime(
            "%Y-%m-%d"
        )

        today_schedules = [
            item
            for item in self.schedules
            if item["date"] == today
        ]

        today_schedules.sort(
            key=lambda x: x["time"]
        )

        target = today_schedules[row]

        self.schedules.remove(target)

        self.data_manager.save_schedules(
            self.schedules
        )

        self.load_today_schedules()

    # =================================================
    # 시간표
    # =================================================

    def load_timetable(self):

        self.timetable_list.clear()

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
                day_order[x["day"]],
                x["time"]
            )
        )

        for item in sorted_items:

            text = (
                f'{item["day"]}요일  '
                f'{item["time"]}   '
                f'{item["title"]}'
            )

            self.timetable_list.addItem(
                text
            )

    def add_timetable(self):

        dialog = TimetableDialog(self)

        if dialog.exec() != QDialog.Accepted:
            return

        data = dialog.get_data()

        if not data["title"]:

            QMessageBox.warning(
                self,
                "입력 오류",
                "과목 또는 활동명을 입력하세요."
            )

            return

        self.timetable.append(data)

        self.data_manager.save_timetable(
            self.timetable
        )

        self.load_timetable()

    def delete_timetable(self):

        row = self.timetable_list.currentRow()

        if row < 0:
            return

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
                day_order[x["day"]],
                x["time"]
            )
        )

        target = sorted_items[row]

        self.timetable.remove(target)

        self.data_manager.save_timetable(
            self.timetable
        )

        self.load_timetable()

    # =================================================
    # 창 이동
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

    app = QApplication(sys.argv)

    window = DesktopPlanner()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()