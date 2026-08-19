물론입니다. 지금까지 만든 **PySide6 기반 Windows 바탕화면 일정·시간표 위젯 V1**을 기준으로, GitHub에 올려도 어색하지 않은 형태의 `README.md`로 작성하겠습니다.

아래 내용을 그대로 `README.md`에 복붙하면 됩니다.

````markdown
# 🖥️ Desktop Planner

Windows 바탕화면에서 일정과 시간표를 확인하고 관리할 수 있는  
**PySide6 기반 데스크톱 위젯 프로그램**입니다.

현재 날짜와 시간을 실시간으로 표시하고, 일정 및 시간표를 추가·삭제할 수 있습니다.  
입력한 데이터는 JSON 파일에 저장되므로 프로그램을 종료한 후 다시 실행해도 유지됩니다.

---

## 📌 프로젝트 목적

일정 관리와 시간표 확인을 위해 별도의 캘린더 프로그램이나 웹사이트를 열지 않고,

> **Windows 바탕화면에서 현재 일정과 시간표를 한눈에 확인하는 것**

을 목표로 제작한 개인용 데스크톱 위젯입니다.

또한 단순히 완성된 프로그램을 사용하는 것에 그치지 않고,  
Python과 GUI 프로그래밍의 구조를 학습하면서 실제 사용할 수 있는 프로그램을 만드는 것을 목적으로 합니다.

---

# ✨ 주요 기능

## 1. 현재 날짜 및 시간 표시

프로그램 상단에 현재 날짜와 시간을 표시합니다.

```text
2026년 08월 19일
11:51:32
````

시간은 1초마다 자동으로 갱신됩니다.

---

## 2. 일정 관리

일정을 추가하고 삭제할 수 있습니다.

일정에는 다음 정보를 저장합니다.

* 날짜
* 시간
* 일정 제목

예:

```text
2026-08-19
15:00
Python 공부
```

현재 V1에서는 **오늘 날짜에 해당하는 일정만 일정 탭에 표시**합니다.

---

## 3. 시간표 관리

요일별 시간표를 등록할 수 있습니다.

저장 정보:

* 요일
* 시간
* 과목 또는 활동명

예:

```text
월요일   09:00   자료구조
화요일   13:00   Python
수요일   15:00   딥러닝
```

시간표는 요일과 시간을 기준으로 자동 정렬됩니다.

---

## 4. 데이터 자동 저장

일정과 시간표는 JSON 파일에 저장됩니다.

```text
data/
├── schedules.json
├── timetable.json
└── settings.json
```

따라서 프로그램을 종료해도 입력한 데이터가 사라지지 않습니다.

---

## 5. 바탕화면 위젯 형태

일반적인 프로그램 창이 아니라 바탕화면 위젯처럼 사용할 수 있도록 구성했습니다.

현재 적용된 기능:

* 창 테두리 제거
* 항상 위에 표시
* 마우스로 창 이동 가능
* 닫기 버튼 제공

---

# 🛠️ 기술 스택

| 기술          | 용도               |
| ----------- | ---------------- |
| Python      | 프로그램 개발 언어       |
| PySide6     | GUI 개발           |
| Qt          | 데스크톱 UI 프레임워크    |
| JSON        | 일정 및 시간표 데이터 저장  |
| PyInstaller | Windows 실행 파일 생성 |

---

# 📂 프로젝트 구조

```text
DesktopPlanner/
│
├── main.py
├── data_manager.py
├── requirements.txt
│
└── data/
    ├── schedules.json
    ├── timetable.json
    └── settings.json
```

## 파일별 역할

### `main.py`

프로그램의 핵심 코드입니다.

담당 기능:

* 프로그램 실행
* PySide6 GUI 생성
* 현재 시간 표시
* 일정 UI
* 시간표 UI
* 일정 추가/삭제
* 시간표 추가/삭제
* 위젯 창 이동

주요 클래스:

```text
ScheduleDialog
TimetableDialog
DesktopPlanner
```

---

### `data_manager.py`

데이터 저장과 불러오기를 담당합니다.

```text
GUI
 ↓
DataManager
 ↓
JSON
```

GUI 코드가 직접 파일을 읽고 쓰지 않도록 데이터 관리 기능을 별도의 클래스로 분리했습니다.

주요 기능:

```python
load_schedules()
save_schedules()

load_timetable()
save_timetable()

load_settings()
save_settings()
```

---

### `requirements.txt`

프로젝트 실행에 필요한 Python 패키지를 기록합니다.

현재:

```text
PySide6
```

---

### `data/`

사용자의 일정과 시간표가 저장되는 디렉터리입니다.

```text
data/
├── schedules.json
├── timetable.json
└── settings.json
```

---

# 💻 실행 환경

현재 프로젝트는 다음 환경을 기준으로 개발합니다.

* OS: Windows
* Python: 3.x
* GUI: PySide6

Python 버전은 프로젝트 개발 환경에 맞춰 별도로 고정하는 것을 권장합니다.

---

# 🚀 설치 방법

## 1. 저장소 다운로드

GitHub에서 프로젝트를 다운로드합니다.

또는 Git을 사용하는 경우:

```bash
git clone <repository-url>
```

프로젝트 폴더로 이동합니다.

```bash
cd DesktopPlanner
```

---

## 2. 가상환경 생성

Python 가상환경을 생성합니다.

```bash
python -m venv .venv
```

가상환경을 활성화합니다.

```bash
.venv\Scripts\activate
```

정상적으로 활성화되면 터미널에 다음과 같이 표시됩니다.

```text
(.venv)
```

---

## 3. 필요한 패키지 설치

```bash
pip install -r requirements.txt
```

PySide6가 정상적으로 설치되었는지 확인합니다.

```bash
python -c "import PySide6; print(PySide6.__version__)"
```

버전이 출력되면 정상적으로 설치된 것입니다.

---

# ▶️ 프로그램 실행

프로젝트 폴더에서 다음 명령어를 실행합니다.

```bash
python main.py
```

정상적으로 실행되면 Windows 바탕화면에 Desktop Planner 위젯이 나타납니다.

---

# 🖼️ 프로그램 구성

현재 V1의 기본 구조는 다음과 같습니다.

```text
┌──────────────────────────────┐
│ 2026년 08월 19일             │
│ 11:51:32                     │
│                              │
│ ┌────────┬──────────┐        │
│ │ 📅 일정 │ 📚 시간표 │        │
│ └────────┴──────────┘        │
│                              │
│  오늘 일정                    │
│                              │
│  10:00   프로젝트 회의        │
│  15:00   Python 공부          │
│                              │
│ ┌──────────┐ ┌──────┐        │
│ │ 일정 추가 │ │ 삭제 │        │
│ └──────────┘ └──────┘        │
│                              │
│                            ✕ │
└──────────────────────────────┘
```

---

# 💾 데이터 저장 구조

일정은 다음과 같은 형태로 저장됩니다.

```json
[
    {
        "date": "2026-08-19",
        "time": "15:00",
        "title": "Python 공부"
    }
]
```

시간표는 다음과 같이 저장됩니다.

```json
[
    {
        "day": "월",
        "time": "09:00",
        "title": "자료구조"
    }
]
```

---

# 🧠 프로그램 구조

현재 프로그램은 크게 두 부분으로 분리되어 있습니다.

```text
┌─────────────────────┐
│      PySide6 UI     │
│                     │
│  일정 / 시간표 / 시계 │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│    DataManager      │
│                     │
│ 데이터 저장 / 불러오기 │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│        JSON         │
│                     │
│ schedules.json      │
│ timetable.json      │
│ settings.json       │
└─────────────────────┘
```

이러한 구조를 사용한 이유는 **UI와 데이터 저장 기능을 분리하기 위해서**입니다.

예를 들어 현재는:

```text
DataManager
    ↓
JSON
```

을 사용하지만 향후에는:

```text
DataManager
    ↓
SQLite
```

또는

```text
DataManager
    ↓
Google Calendar API
```

와 같은 방식으로 저장 시스템을 확장할 수 있습니다.

---

# 📦 Windows 실행 파일 만들기

Python이 설치되지 않은 Windows에서도 실행할 수 있는 `.exe` 파일을 만들려면 PyInstaller를 사용할 수 있습니다.

## 1. PyInstaller 설치

```bash
pip install pyinstaller
```

## 2. 실행 파일 생성

```bash
python -m PyInstaller --windowed --name DesktopPlanner main.py
```

빌드가 완료되면 `dist` 디렉터리가 생성됩니다.

```text
DesktopPlanner/
│
├── build/
│
├── dist/
│   └── DesktopPlanner/
│       └── DesktopPlanner.exe
│
└── ...
```

`DesktopPlanner.exe`를 실행하면 프로그램을 시작할 수 있습니다.

---

# ⚠️ 현재 버전의 제한사항

현재 버전은 **V1**이므로 일부 기능은 아직 구현되지 않았습니다.

### 일정

* [x] 일정 추가
* [x] 일정 삭제
* [x] 날짜 저장
* [x] 시간 저장
* [x] JSON 저장
* [ ] 월간 달력
* [ ] 날짜 선택 후 일정 조회
* [ ] 일정 수정
* [ ] 반복 일정
* [ ] 일정 알림

### 시간표

* [x] 요일 등록
* [x] 시간 등록
* [x] 과목/활동 등록
* [x] 삭제
* [x] 자동 정렬
* [ ] 주간 시간표 UI
* [ ] 시간표 수정
* [ ] 현재 수업 강조

### 위젯

* [x] 항상 위에 표시
* [x] 창 이동
* [x] 창 테두리 제거
* [x] 현재 시간 표시
* [ ] 창 크기 저장
* [ ] 창 위치 저장
* [ ] 투명도 조절
* [ ] Windows 시작 시 자동 실행

### 연동

* [ ] Google Calendar
* [ ] Microsoft Outlook Calendar
* [ ] 클라우드 동기화

---

# 🗺️ 개발 로드맵

## V1 — 기본 위젯

현재 구현 단계입니다.

```text
바탕화면 위젯
    │
    ├── 현재 시간
    ├── 일정
    ├── 시간표
    └── JSON 저장
```

---

## V2 — 캘린더 추가

월간 캘린더를 추가합니다.

```text
             2026년 8월
     월 화 수 목 금 토 일
                 1  2
     3  4  5  6  7  8  9
    10 11 12 13 14 15 16
    17 18 19 20 21 22 23
    24 25 26 27 28 29 30
    31
```

날짜를 선택하면 해당 날짜의 일정을 표시합니다.

---

## V3 — 스마트 시간표

현재 시간과 시간표를 비교하여 현재 일정을 표시합니다.

예:

```text
현재 시간
   ↓
14:35
   ↓
시간표 검색
   ↓
14:00 ~ 16:00
   ↓
딥러닝
```

위젯에는 다음과 같이 표시할 수 있습니다.

```text
📚 현재 일정

딥러닝
14:00 ~ 16:00

다음 일정까지
25분
```

---

## V4 — 알림

일정 시작 전에 Windows 알림을 제공합니다.

```text
15:00 Python 공부

        ↓

14:50

🔔 알림

Python 공부가
10분 후 시작됩니다.
```

---

## V5 — 데이터베이스

JSON의 한계를 보완하기 위해 SQLite로 변경합니다.

```text
현재

Python
 ↓
JSON


향후

Python
 ↓
DataManager
 ↓
SQLite
```

일정이 많아지고 검색·수정·반복 일정 등의 기능이 추가되면 데이터베이스 구조가 더 적합합니다.

---

## V6 — 캘린더 서비스 연동

Google Calendar 또는 Microsoft Outlook 등의 외부 캘린더와 연동합니다.

```text
             Desktop Planner
                    │
        ┌───────────┴───────────┐
        ↓                       ↓
   로컬 일정                 외부 일정
        │                       │
        ↓                       ↓
      SQLite             Calendar API
        │                       │
        └───────────┬───────────┘
                    ↓
                통합 일정
```

---

# 🔧 향후 개선 예정 구조

최종적으로는 다음과 같은 구조를 목표로 합니다.

```text
DesktopPlanner
│
├── app/
│   ├── main.py
│   │
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── calendar_widget.py
│   │   ├── schedule_widget.py
│   │   └── timetable_widget.py
│   │
│   ├── models/
│   │   ├── schedule.py
│   │   └── timetable.py
│   │
│   ├── services/
│   │   ├── schedule_service.py
│   │   ├── notification_service.py
│   │   └── calendar_service.py
│   │
│   └── database/
│       └── database_manager.py
│
├── data/
│
├── assets/
│
├── tests/
│
├── requirements.txt
└── README.md
```

현재 V1에서는 프로젝트를 지나치게 복잡하게 만들지 않기 위해 `main.py`와 `data_manager.py` 중심으로 단순화했습니다.

기능이 증가하면 위와 같이 **UI / 데이터 모델 / 서비스 / 데이터베이스를 분리하는 방향**으로 리팩터링할 예정입니다.

---

# 📚 학습한 개념

이 프로젝트를 통해 다음 Python 및 소프트웨어 개발 개념을 학습할 수 있습니다.

### Python

* 클래스
* 객체
* 생성자 `__init__`
* 메서드
* 리스트
* 딕셔너리
* JSON
* 파일 입출력
* 예외 처리
* `pathlib`
* `datetime`

### GUI

* PySide6
* QWidget
* QLabel
* QPushButton
* QDialog
* QLineEdit
* QListWidget
* QComboBox
* QTimer
* Layout
* Signal / Slot

### 소프트웨어 구조

* UI와 데이터 계층 분리
* 데이터 관리 클래스
* 파일 기반 데이터 저장
* 프로젝트 디렉터리 구조
* 가상환경
* 패키지 관리
* 실행 파일 패키징

---

# 📖 참고 자료

## Qt for Python / PySide6

PySide6 공식 문서:

[https://doc.qt.io/qtforpython-6/](https://doc.qt.io/qtforpython-6/)

PySide6 시작하기:

[https://doc.qt.io/qtforpython-6.10/gettingstarted.html](https://doc.qt.io/qtforpython-6.10/gettingstarted.html)

PySide6 공식 API 문서:

[https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/index.html](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/index.html)

---

## Python

Python 공식 문서:

[https://docs.python.org/3/](https://docs.python.org/3/)

Python `json` 모듈:

[https://docs.python.org/3/library/json.html](https://docs.python.org/3/library/json.html)

Python `pathlib`:

[https://docs.python.org/3/library/pathlib.html](https://docs.python.org/3/library/pathlib.html)

Python `datetime`:

[https://docs.python.org/3/library/datetime.html](https://docs.python.org/3/library/datetime.html)

---

## PyInstaller

PyInstaller 공식 문서:

[https://pyinstaller.org/en/latest/](https://pyinstaller.org/en/latest/)

PyInstaller 사용법:

[https://pyinstaller.org/en/stable/usage.html](https://pyinstaller.org/en/stable/usage.html)

---

# 📄 License

현재 개인 학습 및 프로젝트 개발 목적으로 사용합니다.

라이선스는 추후 프로젝트 공개 범위에 따라 결정합니다.

---

# 👤 Author

개인 학습 및 프로젝트 개발

---

# 📌 Project Status

현재 **V1 개발 단계**입니다.

```text
[현재]

PySide6
   ↓
Windows Desktop Widget
   ↓
일정 + 시간표 + 시계
   ↓
JSON 저장

[향후]

Calendar
   ↓
Notification
   ↓
SQLite
   ↓
Google Calendar / Outlook
   ↓
Windows Startup
```

최종 목표는 단순한 일정 입력 프로그램이 아니라,

> **Windows 바탕화면에서 일정·시간표·알림을 통합적으로 확인할 수 있는 개인용 생산성 위젯**

으로 발전시키는 것입니다.

````

### README에서 특히 중요한 부분

현재 프로젝트는 아직 **V1**이므로 README에서 구현되지 않은 기능을 마치 구현된 것처럼 적지 않았습니다. `V2~V6`는 명확하게 **로드맵**으로 구분했습니다.

또한 현재 코드의 실제 구조인

```text
main.py
    ↓
DataManager
    ↓
JSON
````

를 README에 명시했습니다. 이것은 향후 SQLite나 Google Calendar API로 확장할 때 설계 근거가 되기 때문에 단순한 사용 설명보다 중요한 부분입니다.

**참고:** 위 README의 공식 문서 URL은 그대로 GitHub에 넣어도 됩니다.
