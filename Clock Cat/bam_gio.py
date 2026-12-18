import contextlib
import functools
import json
import os
import sys
import time
import tkinter as tk
import threading
from array import array
import math, struct, tempfile, wave
from tkinter import simpledialog
import ctypes
from tkinter import ttk, filedialog, font as tkfont
from datetime import date as dt_date, datetime, timedelta, timezone

from PIL import Image, ImageTk, ImageEnhance, ImageDraw, ImageFilter, ImageChops  # pip install pillow

BASE_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "time_tracker_data.json")
CUSTOM_FILE = os.path.join(BASE_DIR, "time_tracker_custom.json")
MIN_FONT_SIZE, MAX_FONT_SIZE = 8, 13
THEMES = [t.split() for t in (
    "#6366F1 #EC4899", "#F97316 #8B5CF6", "#10B981 #3B82F6",
    "#F59E0B #DB2777", "#22D3EE #C084FC", "#84CC16 #0EA5E9",
    "#FB7185 #A78BFA", "#1D4ED8 #0F766E", "#FDE047 #F472B6",
    "#94A3B8 #475569")]
LANGS = {"en": "English", "vi": "Tiếng Việt", "zh": "中文"}
TEXTS = {v: (e, z) for v, e, z in (r.split("|") for r in """Ghim|Pin|置顶
Đã ghim|Pinned|已置顶
Tích lũy thời gian|Accumulate Time|时间累计
Đổ bóng|Drop shadow|阴影
Số vòng|Laps|圈数
Hệ thống|System|系统
Múi giờ|Time zone|时区
Tìm thành phố|Search city|搜索城市
Không có kết quả|No results|无结果
Hủy|Cancel|取消
Đồng hồ bấm giờ|Stopwatch|秒表
Lịch sử ngày|Day history|当日记录
Báo thức|Alarm|闹钟
Lịch sử tích lũy|Accumulation History|累计记录
Hôm nay|Today|今天
Bắt đầu|Start|开始
Dừng|Stop|停止
Vòng|Lap|计次
Chọn một ngày ở bên trái|Pick a day on the left|请在左侧选择日期
tổng|total|总计
Lần|No.|次
Thời lượng|Duration|时长
Giờ|Hour|时
Phút|Minute|分
Bật báo thức|Set alarm|开启闹钟
Dừng báo thức|Stop alarm|关闭闹钟
Đang reo|Ringing|响铃中
Đã reo|Rang|已响
Âm lượng|Volume|音量
Chưa có dữ liệu|No data yet|暂无数据
lần|times|次
Tùy Chỉnh Giao Diện|Customize|界面设置
Font chữ:|Font:|字体:
Size chữ|Font size|字号
Phóng to nền|Background zoom|背景缩放
Sáng/Tối nền|Background brightness|背景亮度
Trong suốt khung (1 = trong hoàn toàn)|Panel transparency (1 = clear)|面板透明度
Màu giao diện|Color theme|主题颜色
Chọn ảnh|Choose image|选择图片
Xóa ảnh|Remove image|删除图片
Mặc định|Default|默认
Lưu & Đóng|Save & close|保存并关闭
Ghi chú ngày|Note for|备注
Xóa ngày|Delete day|删除日期
Có|Yes|是
Không|No|否
Độ đậm bóng|Shadow strength|阴影浓度
Bạn có chắc muốn xóa ngày này? Dữ liệu sẽ mất hẳn và không thể hoàn tác.|Are you sure you want to delete this day? The data will be lost permanently and cannot be undone.|确定要删除这一天吗？数据将永久丢失，无法恢复。
Điểm danh|Check-in|打卡
Đã điểm danh|Checked in|已打卡
Streak|Streak|连续天数
Giao diện|Appearance|界面
Âm thanh|Sound|声音
Âm báo thức|Alarm sound|闹钟铃声
Nghe thử|Preview|试听
Chỉ hỗ trợ file .mp3|Only .mp3 files|仅支持 .mp3 文件
Windows chưa phát được định dạng này|Windows can't play this format|Windows 无法播放此格式
Kiểu iPhone|iPhone style|iPhone 风格
Kiểu Samsung|Samsung style|三星风格
Kiểu Xiaomi|Xiaomi style|小米风格
Kiểu Oppo / Vivo|Oppo / Vivo style|Oppo / Vivo 风格
ngày liên tiếp|days in a row|天连续
Cách dùng|How to use|使用方法
Dùng để đo thời gian bạn học trong ngày.|Use this to track how long you study each day.|用来记录你每天的学习时间。
Bấm START khi bắt đầu học, bấm STOP khi nghỉ hoặc xong.|Press START when you begin studying and STOP when you take a break or finish.|开始学习时按 START，休息或结束时按 STOP。
Mỗi lần START rồi STOP là một lượt, được ghi vào Lịch sử ngày.|Each START and STOP pair is one session and is saved in Day history.|每次 START 到 STOP 为一个时段，会记录在“当日记录”中。
Các lượt trong ngày cộng dồn thành tổng thời gian đã học hôm nay.|Sessions in a day add up to your total study time for that day.|一天内所有时段累加为当天的学习总时长。
Xem lại từng ngày ở Lịch sử tích lũy bên trái. Học liên tiếp nhiều ngày sẽ có streak.|Review each day in Accumulation History on the left. Studying on consecutive days builds a streak.|在左侧“累计记录”中查看每一天，连续学习会累积连续天数。
Đóng app khi đang bấm giờ thì thời gian được tự lưu.|If you close the app while timing, the time is saved automatically.|计时时关闭应用，时间会自动保存。
Thống kê|Statistics|统计
Thời gian học 30 ngày gần nhất|Study time, last 30 days|最近 30 天学习时间
ngày|days|天
Streak cao hơn điểm danh: bạn có học nhưng quên điểm danh.|Streak is higher than check-ins: you studied but forgot to check in.|学习连续天数高于打卡：你学习了但忘记打卡。
Điểm danh cao hơn streak: bạn có vào lớp nhưng chưa học bài.|Check-ins are higher than streak: you showed up but did not study.|打卡高于学习连续天数：你到了课堂但没有学习。
Điểm danh và streak bằng nhau: bạn vào lớp và học đều.|Check-ins and streak are equal: you show up and study consistently.|打卡与连续学习相同：你按时到课并认真学习。
Điểm danh mỗi ngày cho biết bạn đã có mặt trong lớp.|Checking in every day shows you were present in class.|每天打卡表示你到了课堂。
Streak là chuỗi ngày bạn có học bài.|Streak is the number of consecutive days you studied.|连续学习天数是你连续学习的天数。
Streak cao hơn điểm danh nghĩa là bạn có học nhưng quên điểm danh. Điểm danh cao hơn streak thì giống như vào lớp mà không học.|A streak higher than check-ins means you studied but forgot to check in. Check-ins higher than streak means you went to class but did not study.|连续学习天数高于打卡，说明你学习了但忘记打卡；打卡高于连续学习天数，就像到了课堂却没有学习。
Bỏ lỡ một ngày điểm danh thì chuỗi điểm danh bắt đầu lại từ đầu.|Miss a day of check-in and the check-in chain starts over.|漏掉一天打卡，打卡连续天数将重新开始。
Tập trung (phút)|Focus (min)|专注（分钟）
Nghỉ (phút)|Break (min)|休息（分钟）
Tập trung|Focus|专注
Nghỉ|Break|休息
Bật Pomodoro|Start Pomodoro|开始番茄钟
Dừng Pomodoro|Stop Pomodoro|停止番茄钟
Hoàn thành hôm nay|Completed today|今日完成
Vòng lặp|Loops|循环
Lịch sử hôm nay|Today's history|今日记录
Xem lại từng ngày ở Lịch sử tích lũy bên trái.|Review each day in Accumulation History on the left.|在左侧“累计记录”中查看每一天。
Học liên tiếp nhiều ngày sẽ có streak.|Studying on consecutive days builds a streak.|连续学习多天会累积连续天数。
Lưu|Save|保存
Đếm ngược|Countdown|倒计时
Bật Đếm ngược|Start countdown|开始倒计时
Dừng Đếm ngược|Stop countdown|停止倒计时
Giây|Second|秒
Tích lũy|Accumulate|累计
Bấm giờ|Stopwatch|秒表""".split("\n"))}
TEXTS.update({"Âm đếm ngược": ("Countdown sound", "倒计时铃声"),
              "Âm Pomodoro: vào tập trung": ("Pomodoro focus sound", "番茄钟专注铃声"),
              "Âm Pomodoro: vào nghỉ": ("Pomodoro break sound", "番茄钟休息铃声"),
              "Kết thúc": ("End", "结束"), "Reo": ("Rang", "响铃")})
TEXTS["Trạng thái"] = ("Status", "状态")
WEEKDAYS = {"en": "Mon Tue Wed Thu Fri Sat Sun".split(), "zh": "周一 周二 周三 周四 周五 周六 周日".split()}
GAP, RADIUS = 20, 16
PAD = 20  # lề trong dùng chung
BAR_H = 52
FOOT_H = 150  # chiều cao khung ngang phía dưới (điểm danh, streak)
POMO_H = 210  # chiều cao cụm Pomodoro trong cửa sổ phóng to
HIST_DAYS = 30  # các lịch sử (báo thức, bấm giờ, pomodoro, cooldown) chỉ giữ 30 ngày gần nhất
EXTRA_FILE = os.path.join(BASE_DIR, "time_tracker_extra.json")
CHECKIN_FILE = os.path.join(BASE_DIR, "time_tracker_checkin.json")
THU = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")
WINDOWS = sys.platform == "win32"

# Nội dung bảng hướng dẫn của dấu ? cạnh "Tích lũy thời gian"
TIPS = ("Dùng để đo thời gian bạn học trong ngày.",
        "Bấm START khi bắt đầu học, bấm STOP khi nghỉ hoặc xong.",
        "Mỗi lần START rồi STOP là một lượt, được ghi vào Lịch sử ngày.",
        "Các lượt trong ngày cộng dồn thành tổng thời gian đã học hôm nay.",
        "Xem lại từng ngày ở Lịch sử tích lũy bên trái.")
TIPS2 = ("Học liên tiếp nhiều ngày sẽ có streak.",
        "Điểm danh mỗi ngày cho biết bạn đã có mặt trong lớp.",
        "Streak là chuỗi ngày bạn có học bài.",
        "Streak cao hơn điểm danh nghĩa là bạn có học nhưng quên điểm danh. Điểm danh cao hơn streak thì giống như vào lớp mà không học.",
        "Bỏ lỡ một ngày điểm danh thì chuỗi điểm danh bắt đầu lại từ đầu.",
        "Đóng app khi đang bấm giờ thì thời gian được tự lưu.")

# Chỉnh bóng đổ tại đây
SHADOW_BLUR = 9      # độ nhòe
SHADOW_SPREAD = 5    # độ dày viền bóng

# Chỉnh menu xổ xuống (múi giờ, ngôn ngữ) tại đây
MENU_ROWS = 8        # số dòng hiển thị cùng lúc
MENU_ALPHA = 250     # độ đặc của nền menu (0-255), càng nhỏ càng mờ
MENU_OPEN_MS = 230   # thời gian menu xổ xuống (ms)
MENU_CLOSE_MS = 150  # thời gian menu thu lại (ms)
MENU_SLIDE = 10      # menu trượt xuống bấy nhiêu px khi mở
ANIM_MS = 8          # nhịp khung hình của hiệu ứng (ms). 16 ≈ 60fps, 8 ≈ tối đa ~120fps

# Chỉnh hiệu ứng sóng của thanh âm lượng (Wake Slider) tại đây
WAKE_N = 36          # số điểm dọc thanh dùng để mô phỏng sóng
WAKE_W, WAKE_PAD = 44, 10   # bề rộng ảnh sóng và phần đệm trên/dưới thanh (px)
WAKE_KICK = 2000.0   # độ mạnh của sóng: xung đẩy ngang tỉ lệ với quãng núm vừa di chuyển
WAKE_JUMP = 0.3      # một lần núm nhảy xa hơn mức này (bấm thẳng vào thanh) vẫn chỉ tính bấy nhiêu
WAKE_MAX = 9.0       # sóng lệch ngang tối đa (px)
WAKE_C2 = 9000.0     # tốc độ lan sóng (càng lớn lan càng nhanh)
WAKE_K = 90.0        # lực kéo thanh về thẳng
WAKE_DAMP = 10.0     # độ tắt dần (càng lớn sóng tắt càng nhanh)
VOL_KEYS = {"volume": "volume", "pvolume": "pomo_volume", "cvolume": "cd_volume"}  # tên thanh -> khóa cài đặt

DEFAULTS = {"font_family": "Segoe UI", "font_size": 12, "bg_image_path": "",
            "bg_scale": 1.30, "bg_brightness": 0.60, "frame_opacity": 0.35, "theme": len(THEMES) - 1,
            "lang": "vi", "volume": 0.8, "shadow": False, "shadow_strength": 0.80, "zone": "",
            "alarm_sound": "default", "custom_sounds": [], "pomo_focus": 25, "pomo_break": 5, "pomo_rounds": 4, "pomo_volume": 0.8,
            "cd_h": 0, "cd_m": 5, "cd_s": 0, "cd_volume": 0.8,
            "cd_alarm_sound": "default", "pomo_focus_sound": "default", "pomo_break_sound": "default"}


class RECT(ctypes.Structure):
    _fields_ = [(n, ctypes.c_long) for n in ("left", "top", "right", "bottom")]


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_ulong), ("rcMonitor", RECT), ("rcWork", RECT), ("dwFlags", ctypes.c_ulong)]


def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except ValueError:  # file hỏng: giữ lại một bản để còn cứu được, tránh bị ghi đè mất
        try:
            os.replace(path, f"{path}.hong-{int(time.time())}")
        except OSError:
            pass
        return {}
    except OSError:
        return {}


def write_json(path, data, indent=4):
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def smooth(points, steps=10):
    """Đường cong mượt (Catmull-Rom) đi kín qua các điểm; lặp một điểm hai lần để tạo mũi nhọn."""
    n, out = len(points), []
    for i in range(n):
        p0, p1, p2, p3 = (points[(i + k) % n] for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t
                                    + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


# Hình ngọn lửa trên lưới 72x72: viền ngoài có hai ngọn, và một giọt lửa nhỏ ở giữa
FLAME = [(36, 66), (49, 64), (58, 54), (58, 42), (53, 32), (47, 24), (46, 13), (44, 3), (44, 3),
         (37, 12), (33, 20), (31, 28), (31, 28), (25, 25), (20, 13), (20, 13),
         (15, 27), (13, 40), (15, 53), (23, 62)]
FLAME_IN = [(37, 36), (37, 36), (43, 45), (43, 53), (37, 58), (31, 53), (31, 45)]


def fmt(seconds):
    s = int(seconds)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


# Danh sách thành phố: "độ lệch chuẩn (giờ) rồi các khóa múi giờ". Tên hiển thị lấy từ phần cuối của khóa.
# Có cài tzdata (pip install tzdata) thì dùng giờ thật kể cả giờ mùa hè, không thì dùng độ lệch cố định ở đây.
ZONE_TABLE = """
-11 Pacific/Midway Pacific/Pago_Pago Pacific/Niue
-10 Pacific/Honolulu Pacific/Tahiti Pacific/Rarotonga America/Adak
-9.5 Pacific/Marquesas
-9 America/Anchorage America/Juneau Pacific/Gambier
-8 America/Los_Angeles America/Vancouver America/Tijuana Pacific/Pitcairn
-7 America/Denver America/Phoenix America/Edmonton America/Boise America/Whitehorse America/Hermosillo America/Mazatlan
-6 America/Chicago America/Mexico_City America/Monterrey America/Chihuahua America/Winnipeg America/Regina America/Guatemala America/Costa_Rica America/El_Salvador America/Tegucigalpa America/Managua America/Belize Pacific/Galapagos Pacific/Easter
-5 America/New_York America/Toronto America/Detroit America/Indiana/Indianapolis America/Bogota America/Lima America/Panama America/Jamaica America/Havana America/Guayaquil America/Cancun America/Nassau America/Port-au-Prince America/Cayman America/Rio_Branco America/Iqaluit
-4 America/Halifax America/Caracas America/La_Paz America/Santiago America/Puerto_Rico America/Santo_Domingo America/Manaus America/Guyana America/Port_of_Spain America/Barbados America/Martinique America/Cuiaba America/Campo_Grande America/Porto_Velho America/Curacao America/Aruba Atlantic/Bermuda
-3.5 America/St_Johns
-3 America/Sao_Paulo America/Argentina/Buenos_Aires America/Argentina/Cordoba America/Montevideo America/Asuncion America/Bahia America/Fortaleza America/Recife America/Belem America/Paramaribo America/Cayenne America/Punta_Arenas America/Miquelon Atlantic/Stanley
-2 America/Noronha America/Nuuk Atlantic/South_Georgia
-1 Atlantic/Azores Atlantic/Cape_Verde America/Scoresbysund
0 Etc/UTC Europe/London Europe/Dublin Europe/Lisbon Atlantic/Reykjavik Atlantic/Canary Atlantic/Madeira Atlantic/Faroe Africa/Abidjan Africa/Accra Africa/Dakar Africa/Monrovia Africa/Bamako Africa/Conakry Africa/Freetown Africa/Ouagadougou Africa/Lome Africa/Banjul Africa/Nouakchott Africa/Bissau
1 Europe/Paris Europe/Berlin Europe/Madrid Europe/Rome Europe/Amsterdam Europe/Brussels Europe/Vienna Europe/Zurich Europe/Stockholm Europe/Oslo Europe/Copenhagen Europe/Prague Europe/Warsaw Europe/Budapest Europe/Belgrade Europe/Zagreb Europe/Sarajevo Europe/Bratislava Europe/Ljubljana Europe/Luxembourg Europe/Monaco Europe/Malta Europe/Andorra Europe/Vaduz Europe/Tirane Europe/Skopje Europe/Podgorica Europe/Gibraltar Europe/San_Marino Europe/Vatican Africa/Lagos Africa/Algiers Africa/Tunis Africa/Casablanca Africa/Luanda Africa/Kinshasa Africa/Douala Africa/Libreville Africa/Ndjamena Africa/Niamey Africa/Bangui Africa/Brazzaville Africa/Malabo Africa/Porto-Novo
2 Europe/Athens Europe/Helsinki Europe/Kyiv Europe/Bucharest Europe/Sofia Europe/Riga Europe/Tallinn Europe/Vilnius Europe/Chisinau Europe/Kaliningrad Africa/Cairo Africa/Johannesburg Africa/Harare Africa/Maputo Africa/Lusaka Africa/Windhoek Africa/Khartoum Africa/Kigali Africa/Lubumbashi Africa/Gaborone Africa/Tripoli Africa/Blantyre Africa/Bujumbura Africa/Juba Africa/Maseru Africa/Mbabane Asia/Jerusalem Asia/Beirut Asia/Nicosia Asia/Gaza
3 Europe/Istanbul Europe/Minsk Europe/Moscow Europe/Simferopol Europe/Volgograd Asia/Riyadh Asia/Baghdad Asia/Kuwait Asia/Qatar Asia/Bahrain Asia/Aden Asia/Amman Asia/Damascus Africa/Nairobi Africa/Addis_Ababa Africa/Dar_es_Salaam Africa/Kampala Africa/Mogadishu Africa/Djibouti Africa/Asmara Indian/Antananarivo Indian/Comoro Indian/Mayotte
3.5 Asia/Tehran
4 Asia/Dubai Asia/Muscat Asia/Baku Asia/Tbilisi Asia/Yerevan Europe/Samara Europe/Ulyanovsk Indian/Mauritius Indian/Reunion Indian/Mahe
4.5 Asia/Kabul
5 Asia/Karachi Asia/Tashkent Asia/Samarkand Asia/Dushanbe Asia/Ashgabat Asia/Yekaterinburg Asia/Aqtau Asia/Aqtobe Asia/Almaty Indian/Maldives Indian/Kerguelen
5.5 Asia/Kolkata Asia/Colombo
5.75 Asia/Kathmandu
6 Asia/Dhaka Asia/Thimphu Asia/Bishkek Asia/Omsk Asia/Urumqi Indian/Chagos
6.5 Asia/Yangon Indian/Cocos
7 Asia/Ho_Chi_Minh Asia/Bangkok Asia/Jakarta Asia/Phnom_Penh Asia/Vientiane Asia/Novosibirsk Asia/Krasnoyarsk Asia/Hovd Asia/Pontianak Indian/Christmas
8 Asia/Shanghai Asia/Hong_Kong Asia/Macau Asia/Taipei Asia/Singapore Asia/Kuala_Lumpur Asia/Manila Asia/Makassar Asia/Brunei Asia/Kuching Asia/Irkutsk Asia/Ulaanbaatar Australia/Perth
8.75 Australia/Eucla
9 Asia/Tokyo Asia/Seoul Asia/Pyongyang Asia/Jayapura Asia/Dili Asia/Yakutsk Asia/Chita Pacific/Palau
9.5 Australia/Darwin Australia/Adelaide
10 Australia/Brisbane Australia/Sydney Australia/Melbourne Australia/Hobart Pacific/Guam Pacific/Port_Moresby Pacific/Saipan Pacific/Chuuk Asia/Vladivostok
10.5 Australia/Lord_Howe
11 Pacific/Noumea Pacific/Guadalcanal Pacific/Efate Pacific/Norfolk Pacific/Bougainville Pacific/Pohnpei Pacific/Kosrae Asia/Magadan Asia/Sakhalin Asia/Srednekolymsk
12 Pacific/Auckland Pacific/Fiji Pacific/Tarawa Pacific/Majuro Pacific/Nauru Pacific/Funafuti Pacific/Wake Pacific/Wallis Asia/Kamchatka Asia/Anadyr
12.75 Pacific/Chatham
13 Pacific/Tongatapu Pacific/Apia Pacific/Fakaofo Pacific/Kanton
14 Pacific/Kiritimati
"""
CITIES = {k: float(line.split()[0]) for line in ZONE_TABLE.strip().splitlines() for k in line.split()[1:]}


# Từ khóa phụ để tìm kiếm (quốc gia, tên gọi khác). Gõ không dấu cũng được.
ALIASES = {
    "Asia/Ho_Chi_Minh": "vietnam viet nam hanoi ha noi saigon sai gon hcm hcmc ho chi minh da nang",
    "Asia/Bangkok": "thailand thai lan", "Asia/Phnom_Penh": "cambodia campuchia", "Asia/Vientiane": "laos lao",
    "Asia/Jakarta": "indonesia", "Asia/Singapore": "singapore", "Asia/Kuala_Lumpur": "malaysia",
    "Asia/Manila": "philippines", "Asia/Shanghai": "china trung quoc beijing bac kinh",
    "Asia/Hong_Kong": "hong kong", "Asia/Taipei": "taiwan dai loan", "Asia/Tokyo": "japan nhat ban",
    "Asia/Seoul": "korea han quoc", "Asia/Kolkata": "india an do delhi mumbai", "Asia/Dubai": "uae",
    "Europe/London": "uk england anh", "Europe/Paris": "france phap", "Europe/Berlin": "germany duc",
    "Europe/Moscow": "russia nga", "America/New_York": "usa us my", "America/Los_Angeles": "usa us my california",
    "America/Chicago": "usa us my", "America/Denver": "usa us my", "Australia/Sydney": "australia uc",
}


def plain(text):
    """Chữ thường, bỏ dấu tiếng Việt để tìm kiếm dễ hơn."""
    import unicodedata
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def build_zones():
    try:
        from zoneinfo import ZoneInfo
    except ImportError:
        ZoneInfo = None
    zones = {}
    for key, hours in CITIES.items():
        tz = None
        if ZoneInfo:
            try:
                tz = ZoneInfo(key)
            except Exception:  # máy chưa có tzdata hoặc tên mới hơn bản tzdata đang cài
                tz = None
        zones[key] = tz or timezone(timedelta(hours=hours), key.split("/")[-1])
    return zones


SYSTEM = "Hệ thống"  # tên múi giờ đang theo đồng hồ của máy
ZONE = None  # None = giờ của máy
ZONES = build_zones()


def clock_now():
    return datetime.now(ZONE)


def zone_label(key):
    t = clock_now()
    off = (t if ZONE else t.astimezone()).strftime("%z")
    utc = f"UTC{off[:3]}:{off[3:]}"
    if key not in ZONES:
        return f"{SYSTEM} {utc}"
    city = key.split("/")[-1].replace("_", " ")
    return f"{'Universal' if city == 'UTC' else city} {utc}"


def today():
    return clock_now().strftime("%d/%m/%Y")


def date_of(key):
    """Khóa dữ liệu có dạng 'dd/mm/yyyy|múi giờ' (bản cũ chỉ có ngày)."""
    return key.split("|")[0]


@functools.lru_cache(maxsize=4096)
def parse_date(key):
    try:
        d, m, y = (int(v) for v in date_of(key).split("/"))
        return dt_date(y, m, d)
    except ValueError:
        return None


class TimeTrackerApp:
    def __init__(self, root):
        self.root = root
        if WINDOWS:
            ctypes.windll.winmm.timeBeginPeriod(1)  # after() chạy đúng nhịp thay vì làm tròn lên ~15.6ms
        root.title("Phần Mềm Bấm Giờ Tích Lũy")
        root.geometry(self.center_geometry(1440, 900))
        root.minsize(1380, 760)

        saved = read_json(CUSTOM_FILE)
        self.config = {**DEFAULTS, **saved}
        if saved.get("ver") != 2:  # đưa size chữ về 12 một lần cho file cài đặt cũ
            self.config.update(font_size=12, ver=2)
        self.config["font_size"] = max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, int(self.config["font_size"])))
        for key in ("cd_alarm_sound", "pomo_focus_sound", "pomo_break_sound"):
            if key not in saved:  # lần đầu: giữ nguyên âm đang dùng
                self.config[key] = self.config["alarm_sound"]
        if not 0 <= self.config["theme"] < len(THEMES):
            self.config["theme"] = DEFAULTS["theme"]
        self._menu, self.menu_ghost, self.menu_amt, self.menu_job = None, None, 0.0, None  # trạng thái hiệu ứng menu
        self.menu_from, self.menu_to, self.menu_t0, self.menu_call = 0.0, 0.0, 0.0, None
        self.wake, self.wake_photo, self.wake_job, self.wake_last = {}, {}, None, 0.0  # trạng thái sóng thanh âm lượng
        self.menu, self.menu_query, self.zone_rows, self.menu_box = None, "", [], (0, 0, 0, 0)
        self.confirm = None  # khóa của ngày đang chờ xác nhận xóa
        self.focus, self.focus_box = None, (0, 0, 0, 0)  # cửa sổ lớn của một tính năng
        self.focus_fullscreen = False
        self.focus_pos = None
        self.focus_saved_geometry = None
        self.pip, self.pomo_snd = None, None
        self.lap_count = 0
        global ZONE
        ZONE = ZONES.get(self.config["zone"])
        self.data = read_json(DATA_FILE)
        self.checkins = {v for v in read_json(CHECKIN_FILE).get("days", []) if isinstance(v, str)}  # ngày điểm danh (yyyy-mm-dd)
        self.seen_day = datetime.now().date()
        self.streak_pos, self.streak_now = {}, 0
        self.is_running = self.is_pinned = False
        self.start_timestamp = 0
        self.start_time_str = ""
        self.selected_date = None
        self.scroll = {"box": 0, "hist": 0, "sw": 0, "alarm": 0, "zone": 0, "pomo": 0, "cd": 0}
        extra = read_json(EXTRA_FILE)
        self.rung, self.laps = (extra.get(k, []) for k in ("rung", "laps"))
        self.sw_start, self.bars = None, {}
        self.alarm = extra.get("alarm")  # {"target": mốc reo, "total": số giây chờ}
        if self.alarm and time.time() > self.alarm["target"] + 60:
            self.alarm = None
        self.ringing, self.ring_end = None, 0
        self.pomo = extra.get("pomo")  # {"phase": "focus"/"break", "target": mốc kết thúc, "total": số giây}
        if self.pomo and time.time() > self.pomo["target"] + 3600:
            self.pomo = None
        self.pomo_done = extra.get("pomo_done") or {"d": "", "n": 0}
        self.pf = tk.StringVar(value=f"{int(self.config.get('pomo_focus', 25)):02d}")
        self.pb = tk.StringVar(value=f"{int(self.config.get('pomo_break', 5)):02d}")
        rounds = int(self.config.get("pomo_rounds", 4))
        self.pr = tk.StringVar(value="∞" if rounds == 0 else f"{rounds:02d}")
        self.pf.lo = self.pb.lo = 1  # tập trung và nghỉ thấp nhất là 1
        self.pr.lo, self.pr.inf = 0, True  # vòng lặp: 0 hiển thị là ∞, rồi 1...99
        self.pomo_log = extra.get("pomo_log") or []
        self.alarm_log = extra.get("alarm_log") or []
        self.pomo_runs = extra.get("pomo_runs") or []
        # Cooldown: đếm ngược theo giờ / phút / giây
        self.cd = extra.get("cd")  # {"target": mốc kết thúc, "total": số giây}
        if self.cd and time.time() > self.cd["target"] + 3600:
            self.cd = None
        self.cd_log = extra.get("cd_log") or []
        self.cd_ringing, self.cd_ring_end = None, 0
        self.ch = tk.StringVar(value=f"{int(self.config.get('cd_h', 0)):02d}")
        self.cm = tk.StringVar(value=f"{int(self.config.get('cd_m', 5)):02d}")
        self.cs = tk.StringVar(value=f"{int(self.config.get('cd_s', 0)):02d}")
        self.prune_history()
        self.vol_override = None
        now = clock_now()
        self.hh, self.mm = tk.StringVar(value=f"{now.hour:02d}"), tk.StringVar(value=f"{now.minute:02d}")
        self.hits, self.areas, self.note_windows, self.tiles = [], {}, {}, []
        self.custom_win = self.job = self.raw_bg = self.photo = None

        self.canvas = tk.Canvas(root, bg="#283040", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.schedule())
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_motion)
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.bind(ev, self.on_wheel)

        self.hover, self.drag, self.normal_geo, self.glass_cache = None, None, None, {}
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        if WINDOWS:
            self.make_borderless()
        root.bind("<Key>", self.on_key)
        self.selected_date = self.current_key() if self.current_key() in self.data else None
        self.load_bg()
        self.tick()

    def center_geometry(self, w, h):
        """Kích thước + vị trí để cửa sổ nằm giữa vùng làm việc của màn hình chính (đã trừ taskbar)."""
        sw, sh, ox, oy = self.root.winfo_screenwidth(), self.root.winfo_screenheight(), 0, 0
        if WINDOWS:
            r = (ctypes.c_long * 4)()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, r, 0)  # 48 = SPI_GETWORKAREA
            ox, oy, sw, sh = r[0], r[1], r[2] - r[0], r[3] - r[1]
        w, h = min(w, sw), min(h, sh)  # màn hình nhỏ hơn cửa sổ thì thu lại cho vừa
        return f"{w}x{h}+{ox + (sw - w) // 2}+{oy + (sh - h) // 2}"

    # ---------- Lịch sử chỉ giữ 30 ngày gần nhất ----------
    def prune_history(self):
        """Bỏ các mục lịch sử cũ hơn HIST_DAYS ngày. Trong ngày thì không giới hạn số lần."""
        today_d = clock_now().date()
        cut = today_d - timedelta(days=HIST_DAYS - 1)

        def lap_day(item):
            try:
                return dt_date.fromisoformat(item[2])
            except (IndexError, ValueError, TypeError):
                # Dữ liệu stopwatch cũ có ngày dạng dd/mm ở nhãn.
                try:
                    d, m = (int(v) for v in item[1].split(" ")[-1].split("/"))
                    day = dt_date(today_d.year, m, d)
                    return day if day <= today_d else dt_date(today_d.year - 1, m, d)
                except (IndexError, ValueError, AttributeError, TypeError):
                    return None

        def rung_day(text):
            try:
                return datetime.strptime(text[-10:], "%d/%m/%Y").date()
            except (ValueError, TypeError):
                return None

        # Lọc theo NGÀY, không giới hạn số lượt phát sinh trong cùng một ngày.
        self.laps[:] = [i for i in self.laps if lap_day(i) is not None and cut <= lap_day(i) <= today_d]
        self.rung[:] = [v for v in self.rung if rung_day(v) is not None and cut <= rung_day(v) <= today_d]
        iso, end_iso = cut.isoformat(), today_d.isoformat()
        self.pomo_log[:] = [e for e in self.pomo_log
                            if isinstance(e, dict) and iso <= str(e.get("d", "")) <= end_iso]
        self.cd_log[:] = [e for e in self.cd_log
                          if isinstance(e, dict) and iso <= str(e.get("d", "")) <= end_iso]
        self.alarm_log[:] = [e for e in self.alarm_log if e.get("ring") in self.rung]
        self.pomo_runs[:] = [e for e in self.pomo_runs if iso <= str(e.get("d", "")) <= end_iso]

    # ---------- Cửa sổ bo tròn (Windows) ----------
    def make_borderless(self):
        self.root.overrideredirect(True)
        self.root.update_idletasks()
        u = ctypes.windll.user32
        self.hwnd = u.GetParent(self.root.winfo_id())
        ex = u.GetWindowLongW(self.hwnd, -20)
        u.SetWindowLongW(self.hwnd, -20, (ex & ~0x80) | 0x40000)  # hiện lại trên taskbar
        self.root.withdraw()
        self.root.after(10, self.root.deiconify)

    def round_window(self, w, h):
        r = 0 if self.normal_geo or self.focus_fullscreen else RADIUS * 2
        rgn = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, w + 1, h + 1, r, r)
        ctypes.windll.user32.SetWindowRgn(self.hwnd, rgn, True)

    def minimize(self):
        ctypes.windll.user32.ShowWindow(self.hwnd, 6)

    def work_area(self, full=False, hwnd=None):
        """Vùng làm việc (đã trừ taskbar) của màn hình đang chứa cửa sổ, không phải màn hình chính."""
        u = ctypes.windll.user32
        u.MonitorFromWindow.restype = ctypes.c_void_p
        u.MonitorFromWindow.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        u.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.POINTER(MONITORINFO)]
        monitor = u.MonitorFromWindow(hwnd or self.hwnd, 2)  # 2 = MONITOR_DEFAULTTONEAREST
        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(MONITORINFO)
        u.GetMonitorInfoW(monitor, ctypes.byref(info))
        r = info.rcMonitor if full else info.rcWork
        return r.left, r.top, r.right - r.left, r.bottom - r.top

    def maximize(self):
        if self.normal_geo:
            geo, self.normal_geo = self.normal_geo, None
        else:
            self.normal_geo = self.root.geometry()
            x, y, w, h = self.work_area()
            geo = f"{w}x{h}+{x}+{y}"
        self.root.geometry(geo)
        self.schedule()

    def on_release(self, e):
        if self.drag and self.drag[0] == "focus_move":
            self.drag = None
            return self.refresh()  # cập nhật lại vùng bấm sau khi thả
        if self.drag and self.drag[:2] == ("bar", "pvolume"):
            self.save_key("pomo_volume")
        if self.drag and self.drag[:2] == ("bar", "cvolume"):
            self.save_key("cd_volume")
        if self.drag and self.drag[:2] == ("bar", "volume"):
            self.save_key("volume")
        self.drag = None

    # ---------- Menu xổ xuống: ngôn ngữ, múi giờ ----------
    @property
    def menu(self):
        return self._menu

    @menu.setter
    def menu(self, value):
        """Mọi chỗ trong app chỉ cần gán self.menu như cũ; hiệu ứng mở và đóng tự chạy ở đây."""
        old = self._menu
        if value == old:
            return
        self._menu = value
        if value:  # mở (hoặc mở lại khi menu đang thu về thì tiếp tục từ vị trí hiện tại)
            if not (old is None and self.menu_ghost == value):
                self.menu_amt = 0.0
            self.menu_ghost = None
            self.menu_animate(1.0)
        elif self.confirm or not self.photo:  # đang có khung phủ lên: đóng ngay, không hiệu ứng
            self.menu_ghost, self.menu_amt = None, 0.0
            if self.menu_job:
                self.root.after_cancel(self.menu_job)
                self.menu_job = None
        else:  # đóng: menu vẫn được vẽ thêm một lúc để thu lại
            self.menu_ghost = old
            self.menu_animate(0.0)

    def mix(self, base, color, t):
        """Pha màu `color` vào màu nền `base` theo tỉ lệ t (0 = hoàn toàn nền, 1 = hoàn toàn `color`)."""
        return "#%02x%02x%02x" % tuple(round(p + (q - p) * t) for p, q in zip(self.rgb(base), self.rgb(color)))

    @staticmethod
    def menu_slice(panel, width, height, reveal, cap=14):
        """Lấy phần trên của nền menu + phần đáy bo tròn, nên menu thấp hay cao đều có góc bo đẹp."""
        if reveal <= 2 * cap:
            return panel.crop((0, 0, width, reveal))
        part = Image.new("RGBA", (width, reveal), (0, 0, 0, 0))
        part.paste(panel.crop((0, 0, width, reveal - cap)), (0, 0))
        part.paste(panel.crop((0, height - cap, width, height)), (0, reveal - cap))
        return part

    def menu_animate(self, target):
        self.menu_from, self.menu_to, self.menu_t0 = self.menu_amt, target, None  # None: tính giờ từ khung đầu tiên
        if not self.menu_job:
            self.menu_job = self.root.after(ANIM_MS, self.menu_step)

    def menu_step(self):
        self.menu_job = None
        if self.menu_t0 is None:  # khung đầu: vẽ trước rồi mới bấm giờ, để lần dựng ảnh đầu không ăn mất đoạn đầu hiệu ứng
            self.menu_amt = self.menu_from
            self.menu_redraw()
            self.menu_t0 = time.time()
            self.menu_job = self.root.after(ANIM_MS, self.menu_step)
            return
        began = time.time()
        full = (MENU_OPEN_MS if self.menu_to else MENU_CLOSE_MS) / 1000
        p = min(1.0, (began - self.menu_t0) / (full * (abs(self.menu_to - self.menu_from) or 1)))
        ease = 1 - (1 - p) ** 4 if self.menu_to else p * p * (3 - 2 * p)  # mở: nhanh rồi chậm dần; đóng: êm hai đầu
        self.menu_amt = self.menu_from + (self.menu_to - self.menu_from) * ease
        if p < 1:
            self.menu_redraw()
            wait = max(1, ANIM_MS - int((time.time() - began) * 1000))  # trừ thời gian vẽ để giữ đúng nhịp
            self.menu_job = self.root.after(wait, self.menu_step)
        elif self.menu_to:  # mở xong: vẽ lại đủ để có thanh cuộn và vùng bấm
            self.menu_amt = 1.0
            self.refresh()
        else:  # đóng xong
            self.menu_amt, self.menu_ghost = 0.0, None
            self.canvas.delete("menu")

    def menu_redraw(self):
        """Mỗi khung hình chỉ vẽ lại riêng lớp menu cho nhẹ; có khung xác nhận phủ lên thì vẽ lại cả giao diện."""
        if self.menu_call is None or self.confirm:
            return self.draw()
        self.canvas.delete("menu")
        self.menu_call()

    def toggle_lang(self):
        self.menu = None if self.menu == "lang" else "lang"
        self.refresh()

    def set_lang(self, code):
        self.config["lang"], self.menu = code, None
        self.save_key("lang")
        if self.custom_win and self.custom_win.winfo_exists():
            self.cancel_custom()
        self.refresh()

    def current_key(self):
        """Mỗi cặp (ngày, múi giờ) là một mục riêng, đổi múi giờ cùng ngày sẽ tạo mục mới thay vì ghi đè."""
        date = today()
        label = zone_label(self.config["zone"])
        if self.data.get(date, {}).get("tz") in (label, label.removeprefix(SYSTEM + " ")):
            return date  # dữ liệu cũ (chỉ có ngày) cùng múi giờ thì dùng tiếp
        zone = self.config["zone"] or label.removeprefix(SYSTEM + " ")  # hệ thống: phân biệt theo độ lệch UTC
        return f"{date}|{zone}"

    def is_system(self, info):
        """Mục của múi giờ hệ thống (kể cả dữ liệu cũ chỉ ghi UTC hoặc không ghi gì)."""
        tz = info.get("tz") or ""
        return not tz or tz.startswith(SYSTEM) or tz.startswith("UTC")

    def tz_text(self, info):
        tz = info.get("tz") or "UTC+07:00"
        if tz.startswith(SYSTEM):
            return self.tr(SYSTEM) + tz[len(SYSTEM):]
        return f"{self.tr(SYSTEM)} {tz}" if tz.startswith("UTC") else tz

    def ask_delete(self, key):
        """Mở khung xác nhận xóa. Không áp dụng cho mục của múi giờ hệ thống."""
        info = self.data.get(key)
        if info and not self.is_system(info):
            self.confirm, self.menu = key, None
            self.root.focus_force()  # để phím Esc hoạt động
            self.refresh()

    def close_confirm(self):
        self.confirm, self.hover = None, None
        self.refresh()

    def do_delete(self):
        """Xóa hẳn một ngày, không hoàn tác được."""
        key = self.confirm
        if key in self.data:
            del self.data[key]
            note = self.note_windows.pop(key, None)
            if note and note.winfo_exists():
                note.destroy()
            if self.selected_date == key:
                self.selected_date = None
            self.save_data()
        self.close_confirm()

    def draw_confirm(self):
        """Khung hỏi Có/Không cùng kiểu với phần mềm: nền tối mờ, nền khung đặc, nút kính."""
        c = self.canvas
        info = self.data.get(self.confirm)
        if not info:
            self.confirm = None
            return
        self.hits, self.bars, self.areas, self.tiles = [], {}, {}, []
        W, H = self.photo.width(), self.photo.height()
        if ("dim", W, H) not in self.glass_cache:
            self.glass_cache[("dim", W, H)] = ImageTk.PhotoImage(Image.new("RGBA", (W, H), (0, 0, 0, 150)))
        c.create_image(0, 0, image=self.glass_cache[("dim", W, H)], anchor="nw", tags="fg")

        f = self.fnt_obj(self.font())
        line = f.metrics("linespace")
        pw, pad = 420, 28
        inner = pw - pad * 2
        msg = self.tr("Bạn có chắc muốn xóa ngày này? Dữ liệu sẽ mất hẳn và không thể hoàn tác.")
        sep = " " if " " in msg else ""  # tiếng Trung không có dấu cách: ngắt theo từng chữ
        lines, cur = 1, ""
        for tok in (msg.split(" ") if sep else list(msg)):
            trial = cur + sep + tok if cur else tok
            if cur and f.measure(trial) > inner:
                lines, cur = lines + 1, tok
            else:
                cur = trial
        msg_h = lines * line + 6
        ph = pad + line + 6 + line + 20 + msg_h + 30 + (line + 12) + pad
        x, y = (W - pw) // 2, max(BAR_H + 10, (H - ph) // 2)
        key = ("confirm", pw, ph)
        if key not in self.glass_cache:
            k = 3
            im = Image.new("RGBA", (pw * k, ph * k), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle((0, 0, pw * k - 1, ph * k - 1), 18 * k, fill=(15, 23, 42, 240),
                                                 outline=(255, 255, 255, 55), width=k)
            self.glass_cache[key] = ImageTk.PhotoImage(im.resize((pw, ph), Image.Resampling.LANCZOS))
        c.create_image(x, y, image=self.glass_cache[key], anchor="nw", tags="fg")

        cx, ty = x + pw / 2, y + pad
        self.text(cx, ty + line / 2, f"{self.tr('Xóa ngày')} {date_of(self.confirm)}", "#F87171", 2, True)
        self.text(cx, ty + line * 1.5 + 6, self.tz_text(info), "#CBD5E1", -1)
        my = ty + line * 2 + 20
        self.text(cx, my, msg, "#FFFFFF", anchor="n", wrap=inner, justify="center")
        self.pair(cx, my + msg_h + 30 + (line + 12) / 2,
                  (self.tr("Không"), "#E5E7EB", self.close_confirm), (self.tr("Có"), "#F87171", self.do_delete))
        self.menu_box = (x, y, x + pw, y + ph)

    def compute_streak(self):
        """Chuỗi ngày có ghi thời gian, chỉ tính các mục của múi giờ hệ thống.
        Trả về (số thứ tự của từng ngày trong chuỗi của nó, độ dài chuỗi hiện tại)."""
        days = {parse_date(k) for k, info in self.data.items() if self.is_system(info)} - {None}
        pos, prev = {}, None
        for day in sorted(days):
            pos[day] = pos[prev] + 1 if prev and (day - prev).days == 1 else 1
            prev = day
        now = datetime.now().date()
        # hôm nay chưa ghi gì thì chuỗi vẫn còn nếu hôm qua có ghi
        return pos, pos.get(now) or pos.get(now - timedelta(days=1), 0)

    def checkin_streak(self):
        """Trả về (số ngày điểm danh liên tiếp, hôm nay đã điểm danh chưa). Tính theo ngày của máy."""
        days = set()
        for iso in self.checkins:
            try:
                days.add(dt_date.fromisoformat(iso))
            except ValueError:
                pass
        now = datetime.now().date()
        day, count = (now if now in days else now - timedelta(days=1)), 0
        while day in days:
            count, day = count + 1, day - timedelta(days=1)
        return count, now in days

    def check_in(self):
        self.checkins.add(datetime.now().date().isoformat())
        try:
            write_json(CHECKIN_FILE, {"days": sorted(self.checkins)})
        except OSError:
            pass
        self.refresh()

    # ---------- Hiệu ứng khung Thống kê: nhịp kiểu anime trên 24 khung/giây ----------
    fx_cache, fx_job = {}, None
    # Mỗi số là một hình được giữ bao nhiêu khung (1 khung = 1/24 giây). Số lớn = chậm lại.
    FX_HOLDS = {"flame": (4, 3, 2, 2, 4, 3, 2, 2), "check": (1, 2, 2, 3, 3, 4, 4, 5, 20)}

    @staticmethod
    def flame_images(color):
        shape = [(0, 0), (.55, .03), (.90, .18), (.93, .38), (.70, .56), (.66, .70), (.72, .84), (.72, .84),
                 (.34, .68), (.12, .54), (.02, .66), (.04, .86), (-.26, 1.12), (-.26, 1.12), (-.38, .88),
                 (-.66, .66), (-.92, .42), (-.90, .18), (-.55, .03)]
        sways = (-1, -.85, -.3, .55, 1, .85, .3, -.55)          # chậm ở hai đầu, vụt nhanh ở giữa
        stretches = (.93, .97, 1.07, 1.09, .93, .97, 1.07, 1.09)  # nén lại rồi vươn lên
        out = []
        for sway, st in zip(sways, stretches):
            pts = [(80 + 49 / st * (x + 0.36 * y ** 1.8 * sway), 152 - 124 * st * y) for x, y in shape]
            im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
            ImageDraw.Draw(im).polygon(smooth(pts), fill=color)
            out.append(im.resize((32, 32), Image.Resampling.LANCZOS))
        return out

    @staticmethod
    def check_images(color, rings):
        k, out = 8, []
        c = 24 * k
        pops = (.84, 1.16, 1.08, .97, 1, 1, 1, 1, 1)  # dấu tích nảy lên rồi đứng lại
        for i, pop in enumerate(pops):
            im = Image.new("RGBA", (48 * k, 48 * k), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for delay in (0, 0.22) if rings else ():
                t = (i + 1) / 8 * (1 + delay) - delay
                if 0 < t < 0.99:
                    p = 1 - (1 - t) ** 3  # bung nhanh rồi chậm dần
                    r = (11 + 11 * p) * k
                    d.ellipse((c - r, c - r, c + r, c + r), width=k,
                              outline=(52, 211, 153, int(230 * (1 - t) ** 0.8 * (0.6 if delay else 1))))
            s = k * (pop if rings else 1)
            r = 10 * s
            d.ellipse((c - r, c - r, c + r, c + r), outline=color, width=int(2 * s))
            d.line([(c - 5 * s, c), (c - 1.6 * s, c + 3.5 * s), (c + 5 * s, c - 3.5 * s)],
                   fill=color, width=int(2.2 * s), joint="curve")
            out.append(im.resize((48, 48), Image.Resampling.LANCZOS))
        return out

    def fx_index(self, name):
        holds = self.FX_HOLDS[name]
        tick = int(time.time() * 24) % sum(holds)
        for i, hold in enumerate(holds):
            tick -= hold
            if tick < 0:
                return i

    def live_fx(self, x, y, name):
        if name == "flame":
            lit = self.streak_now > 0
            color = "#F54E2D" if lit else "#94A3B8"
        else:
            lit = self.checkin_streak()[1]
            color = "#34D399" if lit else "#94A3B8"
        key = (name, lit)
        if key not in self.fx_cache:
            images = self.flame_images(color) if name == "flame" else self.check_images(color, lit)
            self.fx_cache[key] = [ImageTk.PhotoImage(im) for im in images]
        frames = self.fx_cache[key]
        self.canvas.create_image(x, y - 2 if name == "flame" else y,
                                 image=frames[self.fx_index(name) if lit else -1],
                                 tags=("fg", "fx_" + name if lit else "still"))
        if self.fx_job is None:
            self.fx_job = self.root.after(40, self.animate_fx)

    def animate_fx(self):
        for name in ("flame", "check"):
            frames = self.fx_cache.get((name, True))
            if frames:
                self.canvas.itemconfig("fx_" + name, image=frames[self.fx_index(name)])
        self.fx_job = self.root.after(40, self.animate_fx)

    def number_icon(self, cx, cy, value, icon, color, size=24):
        """Một con số lớn kèm icon bên phải, cả cụm canh giữa tại cx."""
        text, gap = str(value), 10
        width = self.fnt_obj(self.font(12, True)).measure(text)
        left = cx - (width + gap + size) / 2
        self.text(left, cy, text, "#FFFFFF", 12, True, "w")
        if icon in ("flame", "check"):
            return self.live_fx(left + width + gap + size / 2, cy, icon)
        self.icon(left + width + gap + size / 2, cy, icon, color, size)

    def local_utc(self):
        off = datetime.now().astimezone().strftime("%z")
        return f"UTC{off[:3]}:{off[3:]}"

    def build_zone_rows(self):
        """Mỗi dòng: (số phút lệch, thành phố, khóa, chữ UTC). Nhớ 10 phút để mở menu không bị khựng."""
        if getattr(self, "zone_cache", None) and time.time() - self.zone_cache_t < 600:
            return self.zone_cache
        now = datetime.now(timezone.utc)
        rows = []
        for key, tz in ZONES.items():
            mins = int(now.astimezone(tz).utcoffset().total_seconds() // 60)
            sign = "+" if mins >= 0 else "-"
            rows.append((mins, "Ho Chi Minh (Việt Nam)" if key == "Asia/Ho_Chi_Minh" else key.split("/")[-1].replace("_", " "), key,
                         f"UTC{sign}{abs(mins) // 60:02d}:{abs(mins) % 60:02d}"))
        self.zone_cache, self.zone_cache_t = sorted(rows), time.time()
        return self.zone_cache

    def zone_items(self):
        q = plain(self.menu_query.strip())
        items = [(city, utc, key) for _, city, key, utc in self.zone_rows
                 if not q or q in plain(f"{city} {key.replace('_', ' ')} {ALIASES.get(key, '')} {utc}")]
        if not q:
            items.insert(0, (self.tr(SYSTEM), self.local_utc(), ""))
        return items

    def pick_zone(self):
        if self.menu == "zone":
            self.menu = None
        else:
            self.menu, self.menu_query = "zone", ""
            self.zone_rows = self.build_zone_rows()
            items = self.zone_items()
            now_at = next((i for i, item in enumerate(items) if item[2] == self.config["zone"]), 0)
            self.scroll["zone"] = max(0, now_at - MENU_ROWS // 2)  # cuộn sẵn tới múi giờ đang dùng
            self.root.focus_force()  # để gõ chữ tìm thành phố
        self.refresh()

    def set_zone(self, key):
        global ZONE
        self.config["zone"] = key
        ZONE = ZONES.get(key)
        self.save_key("zone")
        self.menu = None
        self.refresh()

    def draw_menu(self, x, width, items, current, pick, name, search=None):
        """Menu xổ xuống: nền mờ lớn dần từ trên xuống, từng dòng hiện lên khi mép menu lướt qua."""
        c = self.canvas
        opening = bool(self.menu)  # False = đang thu lại: giao diện bên dưới vẫn bấm được
        if opening:
            self.hits, self.bars, self.areas, self.tiles = [], {}, {}, []
        amt = max(0.0, min(1.0, self.menu_amt))
        settled = opening and amt >= 0.999  # chỉ khi mở xong mới có vùng bấm và thanh cuộn
        line = self.line_h()
        row, pad = line + 10, 8
        head = row + 6 if search is not None else 0
        shown = max(1, min(MENU_ROWS, len(items)))
        height = pad * 2 + head + shown * row
        x = max(8, min(x, self.top[2] - width - 8))
        y = BAR_H + 6
        if opening:
            self.menu_box = (x, y, x + width, y + height)
        reveal = max(2, round(height * amt))  # chiều cao đang hiện ra
        y0 = y - round((1 - amt) * MENU_SLIDE)  # trượt nhẹ xuống khi mở
        pkey = ("menu", width, height)
        if pkey not in self.glass_cache:  # dựng nền đầy đủ đúng một lần (vẽ phóng 3 lần rồi thu nhỏ cho mịn)
            k = 3
            im = Image.new("RGBA", (width * k, height * k), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle((0, 0, width * k - 1, height * k - 1), 14 * k,
                                                 fill=(15, 23, 42, MENU_ALPHA), outline=(255, 255, 255, 50), width=k)
            self.glass_cache[pkey] = im.reduce(k)
        if reveal >= height:
            fkey = ("menufull", width, height)
            if fkey not in self.glass_cache:
                self.glass_cache[fkey] = ImageTk.PhotoImage(self.glass_cache[pkey])
            self.menu_img = self.glass_cache[fkey]
        else:  # đang xổ: mỗi khung chỉ cắt lát từ nền đã dựng sẵn, rất nhẹ
            self.menu_img = ImageTk.PhotoImage(self.menu_slice(self.glass_cache[pkey], width, height, reveal))
        c.create_image(x, y0, image=self.menu_img, anchor="nw", tags=("fg", "menu"))

        def fade(rel, color):
            """Màu của một dòng: chưa nằm gọn trong menu thì None, rồi sáng dần từ màu nền khi menu lớn thêm."""
            if amt >= 0.999:
                return color
            f = (reveal - rel - row * 0.9) / (row * 0.6)
            return self.mix("#0F172A", color, min(1.0, f)) if f > 0 else None

        if search is not None:
            col = fade(pad, "#FFFFFF" if search else "#94A3B8")
            if col:
                self.text(x + 18, y0 + pad + row / 2, search + "|" if search else self.tr("Tìm thành phố"),
                          col, anchor="w", tag="menu")
            if reveal >= pad + head:
                c.create_line(x + 14, y0 + pad + head - 3, x + width - 14, y0 + pad + head - 3, fill="#475569",
                              tags=("fg", "menu"))
        top = y0 + pad + head
        over = len(items) > shown
        if settled and over:
            items = self.scrolled(name, items, x + width - 10, top, top + shown * row, row, "menu")
        else:
            pos = max(0, min(self.scroll.get(name, 0), len(items) - shown))
            items = items[pos:pos + shown]
        if not items:
            col = fade(pad + head, "#CBD5E1")
            if col:
                self.text(x + width / 2, top + row / 2, self.tr("Không có kết quả"), col, -1, tag="menu")
        inner = x + width - (24 if over else 10)
        for i, (label, right, value) in enumerate(items):
            rel = pad + head + i * row
            ry = top + i * row
            box = (x + 8, ry, inner, ry + row - 2)
            on = value == current
            col = fade(rel, "#7DD3FC" if on else "#FFFFFF")
            if col is None:  # các dòng phía dưới chưa được mép menu lướt tới
                break
            if settled and self.hover == box:
                hk = ("hot", round(box[2] - box[0]), round(box[3] - box[1]))
                if hk not in self.glass_cache:
                    k = 3
                    im = Image.new("RGBA", (hk[1] * k, hk[2] * k), (0, 0, 0, 0))
                    ImageDraw.Draw(im).rounded_rectangle((0, 0, hk[1] * k - 1, hk[2] * k - 1), 8 * k,
                                                         fill=(255, 255, 255, 40))
                    self.glass_cache[hk] = ImageTk.PhotoImage(im.resize(hk[1:], Image.Resampling.LANCZOS))
                c.create_image(box[0], box[1], image=self.glass_cache[hk], anchor="nw", tags=("fg", "menu"))
            mid = ry + row / 2 - 1
            self.text(box[0] + 10, mid, label, col, bold=on, anchor="w", tag="menu")
            if right:
                self.text(inner - 8, mid, right, fade(rel, "#7DD3FC" if on else "#CBD5E1"), -2, anchor="e", tag="menu")
            if settled:
                self.hits.append((box, lambda v=value: pick(v)))

    def save_key(self, key):
        """Chỉ ghi đúng một mục, không kéo theo các thay đổi chưa bấm Lưu."""
        try:
            write_json(CUSTOM_FILE, {**read_json(CUSTOM_FILE), key: self.config[key], "ver": 2})
        except OSError:
            pass

    def on_drag(self, e):
        if not self.drag:
            return
        mode, x, y, a, b = self.drag
        if mode in ("pipmove", "pipsize"):
            dx, dy = e.x_root - x, e.y_root - y
            geo = f"+{a + dx}+{b + dy}" if mode == "pipmove" else f"{max(760, a + dx)}x{max(460, b + dy)}"
            return self.pip["win"].geometry(geo)
        if mode == "restore":  # đang phóng to mà kéo thanh trên: thu về cỡ cũ rồi di chuyển
            if abs(e.x_root - x) + abs(e.y_root - y) < 6:  # bấm nhẹ thì chưa thu nhỏ
                return
            size = self.normal_geo.split("+")[0].split("-")[0]  # chỉ lấy "RộngxCao", bỏ phần vị trí
            width = int(size.split("x")[0])
            left = e.x_root - round(width * a / max(1, self.root.winfo_width()))  # giữ con trỏ đúng tỷ lệ ngang
            top = e.y_root - b
            self.normal_geo = None
            self.root.geometry(f"{size}+{left}+{top}")
            self.drag = ("move", e.x_root, e.y_root, left, top)
            return self.schedule()
        if mode == "focus_move":
            dx, dy = e.x_root - x, e.y_root - y
            x1, y1, x2, y2 = self.focus_box
            nx = max(0, min(self.photo.width() - (x2 - x1), a + dx))
            ny = max(0, min(self.photo.height() - (y2 - y1), b + dy))
            self.canvas.move("pip", nx - x1, ny - y1)  # chỉ dời, không vẽ lại
            self.focus_box = (nx, ny, nx + x2 - x1, ny + y2 - y1)
            self.focus_pos = (nx, ny)
            return
        if mode == "bar":  # x=tên, y=đỉnh, a=đáy, b=số mục bị ẩn
            frac = max(0, min(1, (e.y - y) / (a - y)))
            if x in VOL_KEYS:
                self.config[VOL_KEYS[x]] = vol = round(1 - frac, 2)
                self.wake_push(x, vol)  # kéo núm thì thanh gợn sóng ngang
                return  # wake_tick tự vẽ lại thanh, khỏi refresh() cả giao diện
            else:
                self.scroll[x] = round(frac * b)
            return self.refresh()
        dx, dy = e.x_root - x, e.y_root - y
        if mode == "move":
            self.root.geometry(f"+{a + dx}+{b + dy}")
        else:
            self.root.geometry(f"{max(1380, a + dx)}x{max(760, b + dy)}")

    # ---------- Nền, khung trong suốt, bóng đổ ----------
    def load_bg(self):
        try:
            self.raw_bg = Image.open(self.config["bg_image_path"]).convert("RGB")
        except (OSError, ValueError):
            self.raw_bg = None

    def schedule(self):
        if self.job:
            self.root.after_cancel(self.job)
        self.job = self.root.after(30, self.render)

    def render(self):
        self.job = None
        w, h = max(1380, self.canvas.winfo_width()), max(760, self.canvas.winfo_height())
        if self.raw_bg:
            # phóng đều hai chiều cho phủ kín cửa sổ, phần dư được cắt ở mép
            sc = max(w / self.raw_bg.width, h / self.raw_bg.height) * max(1.0, self.config["bg_scale"])
            size = (max(w, round(self.raw_bg.width * sc)), max(h, round(self.raw_bg.height * sc)))
            pic = self.raw_bg.resize(size, Image.Resampling.BICUBIC)
            left, upper = (size[0] - w) // 2, (size[1] - h) // 2
            img = ImageEnhance.Brightness(pic.crop((left, upper, left + w, upper + h))).enhance(self.config["bg_brightness"])
        else:
            dim = ["#%02x%02x%02x" % tuple(v // 2 for v in self.rgb(c)) for c in THEMES[self.config["theme"]]]
            img = self.gradient(dim, (w, h))
        img = img.convert("RGBA")

        top_y = BAR_H + GAP
        bottom_y = h - GAP
        side = max(200, self.config["font_size"] * 18)
        stats_w = 160  # cột Thống kê riêng, dạng chữ nhật đứng ở mép phải
        x1 = GAP + side
        main_w = w - 3 * GAP - side - stats_w
        col = int(main_w * 0.46)  # giảm số này nếu muốn cột trái hẹp hơn
        col2 = main_w - GAP - col
        x2 = x1 + col + GAP
        x3 = x2 + col2 + GAP

        full = bottom_y - top_y
        hs = max(1, (full - 2 * GAP) // 3)
        h1 = max(200, hs - 28)  # hàng trên thấp hơn để không thừa lề dưới
        hs2 = (full - h1 - 2 * GAP) // 2
        y2 = top_y + h1 + GAP
        y3 = y2 + hs2 + GAP

        # Ba hàng đồng nhất: Pomodoro có cùng kích thước với Stopwatch/Báo thức/Đếm ngược.
        # Thống kê nằm trong một khung riêng kéo dài ở mép phải.
        # 0 Tích lũy, 1 Bấm giờ, 2 Lịch sử ngày, 3 Báo thức, 4 Lịch sử tích lũy,
        # 5 Thống kê, 6 Đếm ngược, 7 Pomodoro.
        self.rects = [(x1, top_y, col, h1), (x2, top_y, col2, h1),
                      (x1, y2, col, hs2), (x2, y2, col2, hs2),
                      (GAP, top_y, side, full), (x3, top_y, stats_w, full),
                      (x2, y3, col2, max(1, bottom_y - y3)),
                      (x1, y3, col, max(1, bottom_y - y3))]
        self.top = (0, 0, w, BAR_H)
        panels = [(GAP, top_y, x1 + col, bottom_y),
                  (x2, top_y, x2 + col2, bottom_y),
                  (x3, top_y, x3 + stats_w, bottom_y)]

        shadow, inside = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
        g = SHADOW_SPREAD
        for panel in panels:
            ImageDraw.Draw(shadow).rounded_rectangle(
                (panel[0] - g, panel[1] - g, panel[2] + g, panel[3] + g), RADIUS + g, fill=int(255 * self.config["shadow_strength"]))
            ImageDraw.Draw(inside).rounded_rectangle(panel, RADIUS, fill=255)
        shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        shade.putalpha(ImageChops.subtract(shadow.filter(ImageFilter.GaussianBlur(SHADOW_BLUR)), inside))
        if self.config["shadow"]:
            img = Image.alpha_composite(img, shade)

        ImageDraw.Draw(inside).rectangle((0, 0, w, BAR_H), fill=255)  # thanh trên: đáy thẳng
        frost = ImageEnhance.Color(img.filter(ImageFilter.GaussianBlur(7))).enhance(1.5)
        img.paste(ImageEnhance.Brightness(frost).enhance(1.1), (0, 0), inside)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for panel in panels:
            d.rounded_rectangle(panel, RADIUS, fill=(15, 23, 42, int(200 * (1 - self.config["frame_opacity"]))))
        img = Image.alpha_composite(img, layer)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for panel in panels:
            d.rounded_rectangle(panel, RADIUS, fill=(255, 255, 255, 22))
        bar = self.gradient(THEMES[self.config["theme"]], (w, BAR_H)).convert("RGBA")
        bar.putalpha(48)
        layer.paste(bar, (0, 0))
        line = (255, 255, 255, 55)  # vạch ngăn mỏng, ngắn, không chạm mép
        d.line((x1, top_y + 28, x1, bottom_y - 28), fill=line)
        d.line((x1 + 28, y2, x1 + col - 28, y2), fill=line)
        d.line((x1 + 28, y3, x1 + col - 28, y3), fill=line)
        d.line((x2 + 28, y2, x2 + col2 - 28, y2), fill=line)
        d.line((x2 + 28, y3, x2 + col2 - 28, y3), fill=line)
        img = Image.alpha_composite(img, layer)
        layer = self.sheen(inside, 70, 42, top_y)
        layer.alpha_composite(self.sheen(inside, BAR_H // 2, 50).crop((0, 0, w, BAR_H)))
        self.bg_img = Image.alpha_composite(img, layer)
        self.photo = ImageTk.PhotoImage(self.bg_img)
        self.glass_cache.clear()
        if WINDOWS:
            self.round_window(w, h)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self.draw()

    # ---------- Chữ và nút (vẽ thẳng lên canvas nên không có nền) ----------
    def font(self, delta=0, bold=False):
        size = max(MIN_FONT_SIZE, self.config["font_size"] + delta)
        return (self.config["font_family"], size, "bold" if bold else "normal")

    lh_cache = {}
    font_objects, arc_seen = {}, {}
    hover_job, skip_focus = None, False

    def fnt_obj(self, spec):
        if spec not in self.font_objects:
            self.font_objects[spec] = tkfont.Font(font=spec)
        return self.font_objects[spec]

    def hover_redraw(self):
        """Rê chuột ở cửa sổ chính thì không cần vẽ lại cửa sổ PiP."""
        self.hover_job, self.skip_focus = None, True
        try:
            self.refresh()
        finally:
            self.skip_focus = False

    def line_h(self):
        key = (self.config["font_family"], self.config["font_size"])
        if key not in self.lh_cache:
            self.lh_cache[key] = self.fnt_obj(self.font()).metrics("linespace")
        return self.lh_cache[key]

    def text(self, x, y, value, color="#FFFFFF", delta=0, bold=False, anchor="center", tag="t", wrap=0, justify="left"):
        f = self.font(delta, bold)
        for off, fill in ((1, "#000000"), (0, color)):
            self.canvas.create_text(x + off, y + off, text=value, fill=fill, font=f, anchor=anchor, tags=("fg", tag),
                                    width=wrap, justify=justify)

    def gradient(self, colors, size):
        ramp = Image.linear_gradient("L").rotate(90).resize(size)
        a, b = (Image.new("RGB", size, self.rgb(c)) for c in colors)
        return Image.composite(b, a, ramp)

    def sheen(self, mask, height, alpha, top=0):
        """Vệt sáng mờ dần từ mép trên, gói trong hình của mask."""
        fade = Image.new("L", mask.size, 0)
        ramp = Image.linear_gradient("L").point(lambda v: (255 - v) * alpha // 255)
        fade.paste(ramp.resize((mask.width, height)), (0, top))
        white = Image.new("RGBA", mask.size, (255, 255, 255, 0))
        white.putalpha(ImageChops.multiply(fade, mask))
        return white

    def icon(self, x, y, name, color="#FFFFFF", size=18):
        key = ("icon", name, color, size)
        if key not in self.glass_cache:
            im = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            o = dict(fill=color, width=5)
            ring = dict(outline=color, width=5)
            if name == "lang":
                d.ellipse((10, 10, 62, 62), **ring)
                d.ellipse((24, 10, 48, 62), **ring)
                d.line((10, 36, 62, 36), **o)
            elif name == "pin":
                d.ellipse((22, 8, 50, 36), **ring)
                d.line((36, 36, 36, 64), **o)
            elif name == "custom":
                for py, px in ((24, 46), (48, 26)):
                    d.line((10, py, 62, py), **o)
                    d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=color)
            elif name == "note":
                d.rounded_rectangle((16, 8, 56, 64), 7, **ring)
                for py in (28, 44):
                    d.line((26, py, 46, py), **o)
            elif name == "only":  # mũi tên quẹo phải: đi lên rồi rẽ sang phải
                d.line([(14, 62), (14, 20), (48, 20)], fill=color, width=8, joint="curve")
                d.polygon([(43, 5), (66, 20), (43, 35)], fill=color)
            elif name == "trash":
                d.line((12, 20, 60, 20), **o)
                d.line([(28, 20), (28, 9), (44, 9), (44, 20)], joint="curve", **o)
                d.line([(18, 26), (54, 26), (50, 63), (22, 63), (18, 26)], joint="curve", **o)
                for px in (30, 42):
                    d.line((px, 35, px, 54), **o)
            elif name == "flame":
                sw = 6 if size >= 20 else 8  # icon nhỏ thì nét dày hơn cho còn rõ
                pts = smooth(FLAME)
                d.line(pts + pts[:2], fill=color, width=sw, joint="curve")
                d.polygon(smooth(FLAME_IN, 8), fill=color)
            elif name == "check":
                sw = 6 if size >= 20 else 8
                d.ellipse((6, 6, 66, 66), outline=color, width=sw)
                d.line([(21, 37), (31, 47), (51, 25)], fill=color, width=sw, joint="curve")
                for px, py in ((21, 37), (51, 25)):  # đầu nét tròn
                    d.ellipse((px - sw / 2, py - sw / 2, px + sw / 2, py + sw / 2), fill=color)
            elif name == "chart":
                for bx, top in ((10, 38), (29, 20), (48, 8)):
                    d.rounded_rectangle((bx, top, bx + 14, 64), 3, fill=color)
            else:  # loa
                d.line([(10, 28), (22, 28), (36, 14), (36, 58), (22, 44), (10, 44), (10, 28)], joint="curve", **o)
                d.arc((28, 20, 56, 52), -50, 50, **o)
                d.arc((28, 8, 68, 64), -50, 50, **o)
            photo = self.glass_cache[key] = ImageTk.PhotoImage(im.resize((size, size), Image.Resampling.LANCZOS))
            photo.sharp = lambda z, im=im, size=size: im.resize((round(size * z),) * 2, Image.Resampling.LANCZOS)
        self.canvas.create_image(x, y, image=self.glass_cache[key], tags="fg")

    def accent(self):
        """Màu chữ tiêu đề: lấy từ màu chủ đề đang chọn trong Custom, pha sáng dần cho đủ rõ trên nền tối."""
        theme = self.config["theme"]
        cache = self.__dict__.setdefault("accent_cache", {})
        if theme not in cache:
            base, t = THEMES[theme][0], 0.25
            while True:
                color = self.mix(base, "#FFFFFF", t)
                r, g, b = self.rgb(color)
                if (0.299 * r + 0.587 * g + 0.114 * b) / 255 >= 0.72 or t >= 0.9:
                    break
                t += 0.05
            cache[theme] = color
        return cache[theme]

    def rgb(self, value):
        return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))

    def tr(self, vi):
        lang = self.config["lang"]
        return vi if lang == "vi" else TEXTS[vi][0 if lang == "en" else 1]

    def pair(self, cx, y, left, right, gap=28):
        """Hai nút cách nhau đều 28px, canh giữa quanh cx."""
        f = self.fnt_obj(self.font(0, True))
        a, b = f.measure(left[0]) + 28, f.measure(right[0]) + 28
        start = cx - (a + b + gap) / 2
        self.button(start + a / 2, y, *left)
        self.button(start + a + gap + b / 2, y, *right)

    def glass_image(self, width, height, color, hover, zoom=1.0):
        size = (max(1, round(width * zoom)), max(1, round(height * zoom)))
        k = 3  # vẽ to rồi thu nhỏ để mép bo mịn
        w, h = size[0] * k, size[1] * k
        cols = ["#6B7280"] * 2 if color == "#6B7280" else THEMES[self.config["theme"]]
        im = self.gradient(cols, (w, h)).convert("RGBA")
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), min(round(RADIUS * k * zoom), h // 2),
                                               fill=135 if hover else 65)
        im.putalpha(mask)
        im = Image.alpha_composite(im, self.sheen(mask, h // 2, 150 if hover else 100))
        return im.resize(size, Image.Resampling.LANCZOS)

    def glass(self, box, color, hover, tag="fg"):
        x1, y1, x2, y2 = (round(v) for v in box)
        key = (x2 - x1, y2 - y1, color, hover)
        if key not in self.glass_cache:
            photo = self.glass_cache[key] = ImageTk.PhotoImage(self.glass_image(*key))
            photo.sharp = lambda z, a=key: self.glass_image(*a, z)
        self.canvas.create_image(x1, y1, image=self.glass_cache[key], anchor="nw", tags=tag)

    def button(self, x, y, label, color, command, anchor="center", icon=None):
        f = self.fnt_obj(self.font(0, True))
        extra = (24 if label else 18) if icon else 0
        bw, bh = f.measure(label) + extra + 28, f.metrics("linespace") + 12
        if anchor == "e":
            x -= bw / 2
        box = (x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2)
        hover = bool(command) and self.hover == box
        lift = 2 if hover else 0  # nút nổi lên khi rê chuột
        self.glass((box[0], box[1] - lift, box[2], box[3] - lift), color, hover)
        if icon:
            self.icon(box[0] + 23 if label else x, y - lift, icon, "#FFFFFF" if hover else color)
        self.text(x + extra / 2, y - lift, label, "#FFFFFF" if hover else color, bold=True)
        if command:
            self.hits.append((box, command))
        return bw

    def pen(self, rect, name):
        """Nút bút chì ở góc phải trên của mỗi mục: mở cửa sổ lớn chỉ có đúng tính năng đó."""
        x, y, w, h = rect
        self.button(x + w - PAD, y + PAD + 6, "", "#E5E7EB", lambda: self.open_focus(name), "e", "only")

    def scrolled(self, name, items, x, y1, y2, row, tag="fg"):
        """Vẽ thanh trượt, trả về các mục đang hiển thị."""
        visible = max(1, int((y2 - y1) // row))
        over = max(0, len(items) - visible)
        pos = self.scroll[name] = max(0, min(self.scroll[name], over))
        self.areas[name] = (x, y1, y2)
        trim = (y2 - y1) * 0.2
        y1, y2 = y1 + trim, y2 - trim  # thanh trượt ngắn lại
        span = y2 - y1 - 8
        size = max(24, span * min(1, visible / max(1, len(items))))
        top = y1 + 4 + (span - size) * (pos / over if over else 0)
        self.pill(x, y1 + 4, y2 - 4, 35, tag)
        self.pill(x, top, top + size, 140, tag)
        self.bars[name] = (x, y1, y2, over)
        return items[pos:pos + visible]

    @staticmethod
    def pill_image(height, alpha, zoom=1.0):
        size = (max(1, round(4 * zoom)), max(1, round(height * zoom)))
        im = Image.new("RGBA", (size[0] * 3, size[1] * 3), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.width // 2,
                                             fill=(203, 213, 225, alpha))
        return im.resize(size, Image.Resampling.LANCZOS)

    def pill(self, x, y1, y2, alpha, tag="fg"):
        key = ("pill", round(y2 - y1), alpha)
        if key not in self.glass_cache:
            photo = self.glass_cache[key] = ImageTk.PhotoImage(self.pill_image(key[1], alpha))
            photo.sharp = lambda z, h=key[1], a=alpha: self.pill_image(h, a, z)
        self.canvas.create_image(x - 2, y1, image=self.glass_cache[key], anchor="nw", tags=tag)

    # ---------- Vòng tròn khử răng cưa ----------
    @staticmethod
    def ring_image(radius, width, color, extent=360, zoom=1.0):
        side, k = max(4, round((2 * radius + width) * zoom)), 3
        im = Image.new("RGBA", (side * k, side * k), (0, 0, 0, 0))
        box, line = (0, 0, side * k - 1, side * k - 1), max(1, round(width * zoom * k))
        d = ImageDraw.Draw(im)
        if extent >= 360:
            d.ellipse(box, outline=color, width=line)
        else:
            d.arc(box, -90 - extent, -90, fill=color, width=line)
        return im.reduce(k)

    def smooth_ring(self, x, y, radius, width, color, tag=None):
        radius = round(radius)
        key = ("ring", radius, width, color)
        if key not in self.glass_cache:
            photo = self.glass_cache[key] = ImageTk.PhotoImage(self.ring_image(radius, width, color))
            photo.sharp = lambda z, a=(radius, width, color): self.ring_image(*a, 360, z)
        tags = ("fg", tag, f"ring:{radius}:{width}:{color}") if tag else "fg"
        self.canvas.create_image(x, y, image=self.glass_cache[key], tags=tags)

    def set_arc(self, tag, extent):
        """Chỉ dựng lại cung khi nó đổi ít nhất 1 độ."""
        degrees = max(1, round(extent))
        zoom = self.pip.get("zoom", 1.0) if self.pip and self.canvas is self.pip["canvas"] else 1.0
        for item in self.canvas.find_withtag(tag):
            key, want = (str(self.canvas), tag), (item, degrees, zoom)
            if self.arc_seen.get(key, (None,))[0] == want:
                continue
            info = next(t for t in self.canvas.gettags(item) if t.startswith("ring:"))
            _, radius, width, color = info.split(":")
            photo = ImageTk.PhotoImage(self.ring_image(int(radius), int(width), color, degrees, zoom))
            self.arc_seen[key] = (want, photo)
            self.canvas.itemconfig(item, image=photo)

    def draw(self):
        if not self.photo:
            return
        c = self.canvas
        c.delete("fg")
        self.hits, self.areas, self.bars, self.tiles = [], {}, {}, []
        self.streak_pos, self.streak_now = self.compute_streak()

        x, y, w, h = self.top
        mid = BAR_H / 2
        self.text(20, mid, "", delta=5, bold=True, anchor="w", tag="clock")
        offset = self.fnt_obj(self.font(5, True)).measure("00:00:00") + 34
        self.text(offset, mid, "", delta=2, anchor="w", tag="day")
        t = clock_now()
        day = f"{WEEKDAYS.get(self.config['lang'], THU)[t.weekday()]}, {t:%d/%m/%Y}"
        zx = offset + self.fnt_obj(self.font(2)).measure(day) + 14
        c.create_line(zx, mid - 9, zx, mid + 9, fill="#CBD5E1", tags="fg")
        name = zone_label(self.config["zone"]) if ZONE else self.tr(SYSTEM)
        area = (zx + 8, 10, zx + 20 + self.fnt_obj(self.font()).measure(name + " ▾"), BAR_H - 10)
        self.text(zx + 12, mid, name + " ▾", "#7DD3FC" if self.hover == area else "#FFFFFF", anchor="w")
        self.hits.append((area, self.pick_zone))
        right = w - 10
        if WINDOWS:
            for kind, cmd in (("close", self.on_closing), ("max", self.maximize), ("min", self.minimize)):
                box = (right - 36, 8, right, BAR_H - 8)
                color = "#FFFFFF" if self.hover != box else "#F87171" if kind == "close" else "#7DD3FC"
                ix, k = right - 18, 6
                if kind == "min":
                    c.create_line(ix - k, mid, ix + k, mid, fill=color, width=2, tags="fg")
                elif kind == "max":
                    c.create_rectangle(ix - k, mid - k, ix + k, mid + k, outline=color, width=2, tags="fg")
                else:
                    for dy in (-k, k):
                        c.create_line(ix - k, mid - dy, ix + k, mid + dy, fill=color, width=2, tags="fg")
                self.hits.append((box, cmd))
                right -= 38
        right -= 8
        bw = self.button(right, mid, "Custom", "#E5E7EB", self.open_custom, "e", "custom")
        pw = self.button(right - 8 - bw, mid, self.tr("Đã ghim" if self.is_pinned else "Ghim"),
                    "#FBBF24" if self.is_pinned else "#E5E7EB", self.toggle_pin, "e", "pin")
        lang_x = right - 16 - bw - pw
        lw = self.button(lang_x, mid, f"{LANGS[self.config['lang']]} ▾", "#E5E7EB", self.toggle_lang, "e", "lang")

        self.sec_acc(self.rects[0])
        self.sec_sw(self.rects[1])
        self.draw_logs(self.rects[2])
        self.sec_alarm(self.rects[3])
        self.draw_days(self.rects[4])
        self.sec_pomo(self.rects[7])
        self.sec_cd(self.rects[6])

        # Khung Thống kê riêng ở mép phải: Điểm danh phía trên, Streak phía dưới.
        x, y, w, h = self.rects[5]
        self.text(x + 12, y + 26, self.tr("Thống kê"), self.accent(), -1, True, "w")
        self.button(x + w - 8, y + 26, "", self.accent(), self.open_stats, "e", "chart")
        count, done = self.checkin_streak()
        midx = x + w / 2
        for ly in (y + 50, y + 154, y + 238):
            c.create_line(x + 14, ly, x + w - 14, ly, fill="#64748B", tags="fg")
        self.number_icon(midx, y + 80, count, "check", "#34D399" if done else "#94A3B8")
        self.button(midx, y + 122, self.tr("Đã điểm danh" if done else "Điểm danh"),
                    "#6B7280" if done else "#34D399", None if done else self.check_in)
        self.number_icon(midx, y + 184, self.streak_now, "flame", "#FB923C" if self.streak_now else "#94A3B8", 32)
        self.text(midx, y + 214, self.tr("Streak"), "#CBD5E1", -1, True)
        self.text(midx, (y + 238 + y + h) / 2, "Coming soon", "#94A3B8", -1)
        sx2 = x + 12 + self.fnt_obj(self.font(-1, True)).measure(self.tr("Thống kê")) + 12
        sy2 = y + 26
        sbox = (sx2 - 9, sy2 - 9, sx2 + 9, sy2 + 9)
        lit2 = self.hover == sbox
        self.smooth_ring(sx2, sy2, 9, 2, "#FFFFFF" if lit2 else self.accent())
        self.text(sx2, sy2, "?", "#FFFFFF" if lit2 else self.accent(), -2, True)
        self.hits.append((sbox, lambda: None))
        if lit2 and not self.menu and not self.confirm:
            self.help_tip(sx2, sy2, TIPS2)

        # Dấu ? hướng dẫn: rê chuột vào để xem cách dùng
        x, y, w, h = self.rects[0]
        title = self.tr("Tích lũy thời gian")
        hx, hy = x + PAD + self.fnt_obj(self.font(0, True)).measure(title) + 18, y + PAD + 6
        hbox = (hx - 12, hy - 12, hx + 12, hy + 12)
        lit = self.hover == hbox
        self.smooth_ring(hx, hy, 9, 2, "#FFFFFF" if lit else self.accent())
        self.text(hx, hy, "?", "#FFFFFF" if lit else self.accent(), -2, True)
        self.hits.append((hbox, lambda: None))
        if lit and not self.menu and not self.confirm and not self.focus:
            f = self.fnt_obj(self.font(-1))
            tw, pad = 340, 16
            tips = [("" if i == 0 else "• ") + self.tr(k) for i, k in enumerate(TIPS)]
            heights = [self.wrap_lines(t, f, tw - pad * 2) * f.metrics("linespace") + 6 for t in tips]
            head_h = self.fnt_obj(self.font(0, True)).metrics("linespace") + 8
            th = pad * 2 + head_h + sum(heights)
            tx, ty = max(8, min(hx - 10, self.top[2] - tw - 10)), hy + 20
            key = ("tip", tw, th)
            if key not in self.glass_cache:
                k = 3
                im = Image.new("RGBA", (tw * k, th * k), (0, 0, 0, 0))
                ImageDraw.Draw(im).rounded_rectangle((0, 0, tw * k - 1, th * k - 1), 14 * k, fill=(15, 23, 42, 245),
                                                     outline=(255, 255, 255, 55), width=k)
                self.glass_cache[key] = ImageTk.PhotoImage(im.resize((tw, th), Image.Resampling.LANCZOS))
            c.create_image(tx, ty, image=self.glass_cache[key], anchor="nw", tags="fg")
            self.text(tx + pad, ty + pad, self.tr("Cách dùng"), self.accent(), 0, True, "nw")
            yy = ty + pad + head_h
            for t, hh in zip(tips, heights):
                self.text(tx + pad, yy, t, "#E5E7EB", -1, anchor="nw", wrap=tw - pad * 2)
                yy += hh
        self.menu_call = None
        shown = self.menu or self.menu_ghost  # menu đang đóng vẫn được vẽ cho tới khi thu lại xong
        if shown == "lang":
            width = max(140, max(self.fnt_obj(self.font()).measure(n) for n in LANGS.values()) + 56)
            self.menu_call = lambda: self.draw_menu(lang_x - width, width, [(n, "", code) for code, n in LANGS.items()],
                                                    self.config["lang"], self.set_lang, "lang")
        elif shown == "zone":
            self.menu_call = lambda: self.draw_menu(zx, self.config["font_size"] * 20 + 60, self.zone_items(),
                                                    self.config["zone"], self.set_zone, "zone", self.menu_query)
        if self.menu_call:
            self.menu_call()
        if self.focus and not self.skip_focus:
            self.draw_focus()
        if self.confirm:
            self.draw_confirm()
        self.update_labels()

    # ---------- Từng mục (vẽ vào một khung rect, dùng chung cho màn hình chính và cửa sổ lớn) ----------
    def columns(self, rect, big=False, volume=True):
        """(mép trái cột lịch sử, mép trái vùng điều khiển, mép phải, tâm)."""
        x, y, w, h = rect
        hx = x + w - (int(w * 0.30) if big else max(180, int(w * 0.34)))
        left, right = x + PAD + (40 if volume else 0), hx - 24
        return hx, left, right, (left + right) / 2

    def middle(self, rect):
        x, y, w, h = rect
        return (y + 44 + y + h - 52) / 2

    def title(self, rect, label, name):
        self.text(rect[0] + PAD, rect[1] + 26, label, self.accent(), 0, True, "w")
        self.pen(rect, name)

    # ---------- Wake Slider: kéo núm âm lượng thì thanh gợn sóng ngang như vệt nước sau thuyền ----------
    def wake_state(self, name, vol):
        st = self.wake.get(name)
        if st is None:
            st = self.wake[name] = {"u": [0.0] * WAKE_N, "v": [0.0] * WAKE_N, "vol": vol, "geo": None, "busy": False}
        return st

    def wake_push(self, name, vol):
        """Gọi mỗi lần núm di chuyển: quãng vừa kéo thành xung đẩy ngang ở chỗ núm, sóng tự lan ra hai đầu thanh.
        Tính theo quãng chứ không theo vận tốc, nên máy vẽ chậm hay nhanh thì sóng vẫn mạnh như nhau."""
        st = self.wake_state(name, vol)
        move = max(-WAKE_JUMP, min(WAKE_JUMP, vol - st["vol"]))  # dương là kéo lên
        st["vol"] = vol
        if move == 0:
            return
        pos = (1 - vol) * (WAKE_N - 1)  # vị trí núm trên thanh (0 là đỉnh)
        for i in range(1, WAKE_N - 1):  # hai đầu thanh cố định nên không nhận xung
            st["v"][i] += move * WAKE_KICK * math.exp(-((i - pos) ** 2) / 8.0)
        st["busy"] = True
        self.wake_start()

    def wake_start(self):
        if not self.wake_job:
            self.wake_last = time.time()
            self.wake_job = self.root.after(ANIM_MS, self.wake_tick)

    def wake_step(self, dt):
        """Phương trình sóng 1 chiều có lực giữ thẳng và ma sát; hai đầu thanh cố định. Trả về True nếu còn sóng."""
        moving = False
        n = max(1, math.ceil(dt / 0.004))
        h = dt / n  # chia nhỏ bước thời gian để mô phỏng luôn ổn định
        for st in self.wake.values():
            u, v = st["u"], st["v"]
            for _ in range(n):
                acc = [0.0] * WAKE_N
                for i in range(1, WAKE_N - 1):
                    acc[i] = WAKE_C2 * (u[i - 1] - 2 * u[i] + u[i + 1]) - WAKE_K * u[i] - WAKE_DAMP * v[i]
                for i in range(1, WAKE_N - 1):
                    v[i] += acc[i] * h
                    u[i] = WAKE_MAX * math.tanh((u[i] + v[i] * h) / WAKE_MAX)  # chạm trần thì cong mềm, không bị cắt phẳng
            st["busy"] = max(map(abs, u)) > 0.03 or max(map(abs, v)) > 0.5
            if not st["busy"]:  # sóng đã tắt hẳn: đưa thanh về thẳng tuyệt đối
                st["u"], st["v"] = [0.0] * WAKE_N, [0.0] * WAKE_N
            moving = moving or st["busy"]
        return moving

    def wake_paint(self, name):
        """Chỉ cập nhật thanh âm lượng (ảnh + số %) ở mọi cửa sổ đang hiện nó, không vẽ lại cả giao diện."""
        st = self.wake.get(name)
        if not st or not st["geo"]:
            return
        photo = self.wake_photo[name] = self.wake_render(name)
        for cv in [self.canvas] + ([self.pip["canvas"]] if self.pip else []):
            image = photo
            if self.pip and cv is self.pip["canvas"] and self.pip.get("zoom", 1.0) != 1.0:
                image = self.pip.setdefault("wake_zoom", {})[name] = self.sharpen(photo, self.pip["zoom"])
            cv.itemconfig(f"wake_{name}", image=image)
            cv.itemconfig(f"wakepct_{name}", text=f"{round(st['vol'] * 100)}%")

    def wake_tick(self):
        self.wake_job = None
        now = time.time()
        dt, self.wake_last = min(0.05, now - self.wake_last), now
        was = {name: st["busy"] for name, st in self.wake.items()}
        moving = self.wake_step(dt)
        for name, st in self.wake.items():
            if st["geo"] and (st["busy"] or was[name]):  # đang gợn, hoặc vừa tắt: vẽ khung cuối cho thẳng
                self.wake_paint(name)
        if moving:
            self.wake_job = self.root.after(ANIM_MS, self.wake_tick)

    def wake_image(self, st, zoom=1.0):
        """Vẽ thanh sóng và núm ở đúng cỡ cần hiện."""
        v1, v2 = st["geo"]
        vol, u, vel = st["vol"], st["u"], st["v"]
        span, cx = v2 - v1, WAKE_W / 2
        S = 3
        k = S * zoom
        im = Image.new("RGBA", (round(WAKE_W * zoom) * S, round((span + WAKE_PAD * 2) * zoom) * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        pts = [((cx + u[i]) * k, (WAKE_PAD + span * i / (WAKE_N - 1)) * k) for i in range(WAKE_N)]
        at = (1 - vol) * (WAKE_N - 1)
        lo = min(WAKE_N - 2, int(at))
        frac = at - lo
        thumb = ((cx + u[lo] * (1 - frac) + u[lo + 1] * frac) * k, (WAKE_PAD + span * (1 - vol)) * k)
        lift = abs(vel[lo] * (1 - frac) + vel[lo + 1] * frac)
        w = round(4 * k)
        for part, alpha in (([p for i, p in enumerate(pts) if i < at] + [thumb], 40),
                            ([thumb] + [p for i, p in enumerate(pts) if i > at], 170)):
            if len(part) < 2:
                continue
            fill = (203, 213, 225, alpha)
            d.line(part, fill=fill, width=w, joint="curve")
            for px, py in (part[0], part[-1]):
                d.ellipse((px - w / 2, py - w / 2, px + w / 2, py + w / 2), fill=fill)
        glow = min(1.0, lift / 40)
        if glow > 0.02:
            r = (6 + 4 * glow) * k
            d.ellipse((thumb[0] - r, thumb[1] - r, thumb[0] + r, thumb[1] + r), fill=(248, 250, 252, int(70 * glow)))
        r = 6 * k
        d.ellipse((thumb[0] - r, thumb[1] - r, thumb[0] + r, thumb[1] + r), fill=(248, 250, 252, 255))
        return im.reduce(S)

    def wake_render(self, name):
        st = self.wake[name]
        key = ("wake0", round(st["geo"][1] - st["geo"][0]), round(st["vol"] * 100))
        if not st["busy"] and key in self.glass_cache:  # thanh đang thẳng thì dùng lại
            return self.glass_cache[key]
        photo = ImageTk.PhotoImage(self.wake_image(st))
        snap = {**st, "u": list(st["u"]), "v": list(st["v"])}
        photo.sharp = lambda z: self.wake_image(snap, z)
        if not st["busy"]:
            self.glass_cache[key] = photo
        return photo

    def vbar(self, name, x, mid, vol):
        v1, v2 = mid - 28, mid + 44
        st = self.wake_state(name, vol)
        st["vol"], st["geo"] = vol, (v1, v2)
        self.wake_photo[name] = self.wake_render(name)
        self.canvas.create_image(x - WAKE_W / 2, v1 - WAKE_PAD, image=self.wake_photo[name], anchor="nw",
                                 tags=("fg", f"wake_{name}"))
        self.text(x, v1 - 19, f"{round(vol * 100)}%", delta=-3, tag=f"wakepct_{name}")
        self.icon(x, v2 + 18, "volume")
        self.bars[name] = (x, v1, v2, 0)

    def spinners(self, rect, big, specs):
        """Các ô chỉnh số tự co theo bề rộng nên không đè lên nhau."""
        hx, left, right, cx = self.columns(rect, big)
        mid = self.middle(rect) + 6
        step = min(110 if big else 84, (right - left) / len(specs))
        half = min(30, step / 2 - 3)
        for i, (var, hi, name) in enumerate(specs):
            tx = cx + (i - (len(specs) - 1) / 2) * step
            tile = (tx - half, mid - 19, tx + half, mid + 19)
            self.glass(tile, "#CBD5E1", self.hover == tile)
            self.text(tx, mid, var.get(), delta=6, bold=True)
            self.text(tx, mid - 52, self.tr(name), "#CBD5E1", -3)
            self.hits.append((tile, lambda: None))
            self.tiles.append((tile, var, hi))
            for label, move, by in (("+", 1, mid - 31), ("−", -1, mid + 31)):
                area = (tx - 16, by - 10, tx + 16, by + 10)
                self.text(tx, by, label, "#FBBF24" if self.hover == area else "#FFFFFF", 3, True)
                self.hits.append((area, lambda v=var, n=move, m=hi: self.bump(v, n, m)))

    def draw_ring(self, rect, big, color, arc_tag, text_tag, sub=None):
        """Một kích thước vòng chung cho Báo thức, Pomodoro, Đếm ngược."""
        x, y, w, h = rect
        hx, left, right, cx = self.columns(rect, big)
        r = max(40, min(w * 0.2, (h - 108) / 2, (right - left) / 2))
        cy = y + 46 + r
        box = (cx - r, cy - r, cx + r, cy + r)
        self.smooth_ring(cx, cy, r, 8, "#475569")
        self.smooth_ring(cx, cy, r, 8, color, arc_tag)
        self.text(cx, cy - (8 if sub else 0), "", delta=9 if big else 2, bold=True, tag=text_tag)
        if sub:
            self.text(cx, cy + (26 if big else 15), sub, color, 0 if big else -3, True)

    def history(self, name, rect, big, rows):
        """Lịch sử 2 dòng mỗi mục; khung nhỏ luôn đủ chỗ cho 4 mục."""
        x, y, w, h = rect
        hx = self.columns(rect, big)[0]
        l1 = self.fnt_obj(self.font(-1, True)).metrics("linespace")
        l2 = self.fnt_obj(self.font(-3)).metrics("linespace")
        y1 = y + 48
        row = l1 + l2 + 12 if big else min(l1 + l2 + 12, (h - 56) // 4)
        y2 = y + h - 8 if big else y1 + 4 * row
        if not rows:
            self.text(hx, y1 + 10, self.tr("Chưa có dữ liệu"), "#94A3B8", -1, anchor="w")
        pad = max(0, (row - l1 - l2) / 2)
        for i, (top_text, sub_text, sep) in enumerate(self.scrolled(name, rows, x + w - PAD + 4, y1, y2, row)):
            top = y1 + i * row
            if sep and self.scroll[name] + i > 0:
                self.canvas.create_line(hx, top, x + w - PAD - 8, top, fill="#94A3B8", tags="fg")
            self.text(hx, top + pad + l1 / 2, top_text, delta=-1, bold=True, anchor="w")
            self.text(hx, top + pad + l1 + l2 / 2, sub_text, "#CBD5E1", -3, anchor="w")

    def sec_acc(self, rect, big=False):
        x, y, w, h = rect
        if not big:
            self.title(rect, self.tr("Tích lũy thời gian"), "acc")
        grow, mid, on = 12 if big else 0, self.middle(rect), self.is_running
        self.text(x + w / 2, mid - 14, "", delta=7 + grow, bold=True, tag="session")
        self.text(x + w / 2, mid + 22 + grow * 2, "", "#E5E7EB", -1, tag="total")
        self.pair(x + w / 2, y + h - 36,
                  ("▶ START", "#6B7280" if on else "#34D399", None if on else self.start_timer),
                  ("⏹ STOP", "#F87171" if on else "#6B7280", self.stop_timer if on else None))

    def lap_numbers(self):
        """[(mục, số vòng, có phải lần bấm Dừng)], mới nhất trước."""
        out, n = [], 0
        for item in reversed(self.laps):
            n += 1
            stop = item[1].startswith("Dừng")
            out.append((item, n, stop))
            if stop:
                n = 0
        return out[::-1]

    def sec_sw(self, rect, big=False):
        x, y, w, h = rect
        if not big:
            self.title(rect, self.tr("Đồng hồ bấm giờ"), "sw")
        grow, mid = 12 if big else 0, self.middle(rect)
        cx = self.columns(rect, big, False)[3]
        self.text(cx, mid - 14, "", delta=7 + grow, bold=True, tag="sw")
        self.text(cx, mid + 22 + grow * 2, f"{self.tr('Số vòng')}: {self.lap_count}", "#CBD5E1", -1)
        on = self.sw_start is not None
        self.pair(cx, y + h - 36,
                  ("⏹ " + self.tr("Dừng") if on else "▶ " + self.tr("Bắt đầu"),
                   "#F87171" if on else "#34D399", self.sw_toggle),
                  ("⚑ " + self.tr("Vòng"), self.accent() if on else "#6B7280", self.sw_lap if on else None), 12)
        rows = []
        for item, n, stop in self.lap_numbers():
            rest = item[1].partition(", ")[2]
            try:
                rest = f"{rest.split(' ')[0]} {dt_date.fromisoformat(item[2]):%d/%m/%Y}"
            except (IndexError, ValueError):
                pass
            rows.append((item[0], f"{self.tr('Vòng')} {n}, {rest}", stop))
        self.history("sw", rect, big, rows)

    def draw_logs(self, rect):
        """Lịch sử của ngày đang chọn."""
        x, y, w, h = rect
        line = self.line_h()
        self.text(x + PAD, y + PAD + 6, self.tr("Lịch sử ngày"), self.accent(), 0, True, "w")
        info = self.data.get(self.selected_date)
        if not info:
            self.text(x + w / 2, y + h / 2, self.tr("Chọn một ngày ở bên trái"), delta=0)
        else:
            cols = [x + (w - 24) * q for q in (0.1, 0.32, 0.57, 0.84)]
            head = y + 60
            for cx, name in zip(cols, ("Lần", "Start", "Stop", "Thời lượng")):
                self.text(cx, head, self.tr(name) if name in TEXTS else name, self.accent(), bold=True)
            row, first = line + 8, head + line / 2 + 6
            logs = list(enumerate(info["logs"], 1))
            for i, (n, log) in enumerate(self.scrolled("hist", logs, x + w - PAD, first, y + h - PAD, row)):
                for cx, v in zip(cols, (n, log["start"], log["stop"], fmt(log["duration"]))):
                    self.text(cx, first + i * row + row / 2, v)

    def sec_alarm(self, rect, big=False):
        x, y, w, h = rect
        if not big:
            self.title(rect, self.tr("Báo thức"), "alarm")
        cx = self.columns(rect, big)[3]
        self.vbar("volume", x + PAD + 14, self.middle(rect), self.config["volume"])
        if not self.alarm and not self.ringing:
            self.spinners(rect, big, ((self.hh, 23, "Giờ"), (self.mm, 59, "Phút")))
            self.button(cx, y + h - 36, "⏰ " + self.tr("Bật báo thức"), "#34D399", self.alarm_on)
        else:
            self.draw_ring(rect, big, "#FBBF24", "arc", "left")
            self.button(cx, y + h - 36, "⏹ " + self.tr("Dừng báo thức"), "#F87171", self.alarm_stop)
        rows = []
        for item in self.rung:
            clock, _, day = item.partition(" ")
            rows.append((clock, f"{self.tr('Đã reo')} {day}", False))
        self.history("alarm", rect, big, rows)

    def pomo_days(self):
        """Tổng thời gian tập trung theo từng ngày (30 ngày gần nhất): [(yyyy-mm-dd, số phút)], ngày mới nhất trước."""
        total = {}
        for e in self.pomo_log:
            if e.get("k") == "focus":
                total[e["d"]] = total.get(e["d"], 0) + e.get("m", 0)
        return sorted(total.items(), reverse=True)

    def sec_pomo(self, rect, big=False):
        x, y, w, h = rect
        if not big:
            self.title(rect, "Pomodoro", "pomo")
        cx = self.columns(rect, big)[3]
        self.vbar("pvolume", x + PAD + 14, self.middle(rect), self.config.get("pomo_volume", 0.8))
        if not self.pomo:
            self.spinners(rect, big, ((self.pf, 99, "Tập trung"), (self.pb, 99, "Nghỉ"), (self.pr, 99, "Vòng lặp")))
            self.button(cx, y + h - 36, "▶ " + self.tr("Bật Pomodoro"), "#34D399", self.pomo_start)
        else:
            focus = self.pomo["phase"] == "focus"
            total, now = self.pomo.get("rounds", 0), self.pomo.get("round", 1)
            sub = f"{self.tr('Tập trung' if focus else 'Nghỉ')} · {now}" + (f"/{total}" if total else "")
            self.draw_ring(rect, big, "#F87171" if focus else "#34D399", "parc", "pleft", sub)
            self.button(cx, y + h - 36, "⏹ " + self.tr("Dừng Pomodoro"), "#F87171", self.pomo_stop)
        rows = [(fmt(m * 60), dt_date.fromisoformat(d).strftime("%d/%m/%Y"), False) for d, m in self.pomo_days()]
        self.history("pomo", rect, big, rows)

    def sec_cd(self, rect, big=False):
        x, y, w, h = rect
        if not big:
            self.title(rect, self.tr("Đếm ngược"), "cd")
        cx = self.columns(rect, big)[3]
        self.vbar("cvolume", x + PAD + 14, self.middle(rect), self.config.get("cd_volume", 0.8))
        if not self.cd and not self.cd_ringing:
            self.spinners(rect, big, ((self.ch, 23, "Giờ"), (self.cm, 59, "Phút"), (self.cs, 59, "Giây")))
            self.button(cx, y + h - 36, "▶ " + self.tr("Bật Đếm ngược"), "#34D399", self.cd_start)
        else:
            self.draw_ring(rect, big, "#7DD3FC", "carc", "cleft")
            self.button(cx, y + h - 36, "⏹ " + self.tr("Dừng Đếm ngược"), "#F87171", self.cd_stop)
        rows = [(fmt(e["s"]), f"{e['t']} {dt_date.fromisoformat(e['d']):%d/%m/%Y}", False) for e in self.cd_log[::-1]]
        self.history("cd", rect, big, rows)

    def sorted_dates(self):
        return sorted(self.data, key=lambda d: (parse_date(d) or dt_date.min, self.data[d].get("last", 0)),
                      reverse=True)

    def draw_days(self, rect):
        """Thanh dọc các ngày (Lịch sử tích lũy)."""
        x, y, w, h = rect
        c = self.canvas
        line = self.line_h()
        self.text(x + PAD, y + PAD + 6, self.tr("Lịch sử tích lũy"), self.accent(), 0, True, "w")
        dates = self.sorted_dates()
        big = self.fnt_obj(self.font(3, True)).metrics("linespace")
        row = line * 3 + big + 18
        bold = self.fnt_obj(self.font(0, True))
        if not dates:
            self.text(x + w / 2, y + h / 2, self.tr("Chưa có dữ liệu"), delta=-1)
        for i, d in enumerate(self.scrolled("box", dates, x + w - PAD, y + 44, y + h - PAD, row)):
            top = y + 44 + i * row
            box = (x + PAD, top, x + w - PAD - 12, top + row - 6)
            active = d == self.selected_date or self.hover == box
            if i:
                c.create_line(x + PAD + 8, top - 4, x + w - PAD - 44, top - 4, fill="#94A3B8", tags="fg")
            info = self.data[d]
            left_x = x + PAD + 4
            self.text(left_x, top + line / 2 + 3, date_of(d), "#7DD3FC" if active else "#FFFFFF", bold=True, anchor="w")
            if self.is_system(info) and self.streak_pos.get(parse_date(d), 0) >= 2:  # từ ngày thứ 2 của chuỗi
                self.icon(left_x + bold.measure(date_of(d)) + 12, top + line / 2 + 3, "flame", "#FB923C", 14)
            self.text(left_x, top + line * 1.5 + 3, fmt(info["total_seconds"]), "#BFDBFE", 0, True, "w")
            self.text(left_x, top + line * 2 + big / 2 + 5, f"{len(info['logs'])} {self.tr('lần')}", "#FDE68A", 3, True, "w")
            self.text(left_x, top + line * 2.5 + big + 5, self.tz_text(info), "#CBD5E1", -2, anchor="w")
            cy = top + (row - 6) / 2
            nw = self.button(box[2], cy, "", "#FDE68A" if info.get("note") else "#E5E7EB",
                             lambda d=d: self.open_note(d), "e", "note")
            if not self.is_system(info):  # ngày của múi giờ hệ thống thì không cho xóa
                self.button(box[2] - nw - 6, cy, "", "#F87171", lambda d=d: self.ask_delete(d), "e", "trash")
            self.hits.append((box, lambda d=d: self.select(d)))

    # ---------- Cửa sổ lớn của một tính năng (nút bút chì) ----------
    def open_focus(self, name):
        self.close_focus()
        self.focus, self.menu = name, None
        if name == "acc" and self.selected_date not in self.data:
            dates = self.sorted_dates()
            self.selected_date = dates[0] if dates else None
        win = tk.Toplevel(self.root)
        win.title(self.pip_title())
        w, h = 1000, 780 if name == "acc" else 560
        x = self.root.winfo_x() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{x}+{y}")
        win.overrideredirect(True)  # bỏ thanh tiêu đề của Windows
        win.attributes("-topmost", self.is_pinned)  # chỉ ghim khi bạn bấm Ghim
        cv = tk.Canvas(win, bg="#111A2E", highlightthickness=0)
        cv.pack(fill="both", expand=True)
        self.pip = {"win": win, "canvas": cv, "hits": [], "bars": {}, "areas": {}, "tiles": [],
                    "hover": None, "glass_cache": {}, "full": False, "geo": None, "hwnd": None, "style": None}
        cv.bind("<Configure>", lambda e: self.round_pip() or self.draw_focus() or self.update_labels())
        cv.bind("<Button-1>", self.pip_click)
        cv.bind("<Motion>", self.pip_motion)
        cv.bind("<B1-Motion>", self.pip_drag)
        cv.bind("<ButtonRelease-1>", self.on_release)
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            cv.bind(ev, self.pip_wheel)
        win.bind("<Key>", self.pip_key)
        win.update_idletasks()
        if WINDOWS:  # vẫn hiện trên taskbar để không bị lạc sau cửa sổ khác
            u = ctypes.windll.user32
            hwnd = self.pip["hwnd"] = u.GetParent(win.winfo_id())
            u.SetWindowLongW(hwnd, -20, (u.GetWindowLongW(hwnd, -20) & ~0x80) | 0x40000)
            win.withdraw()
            win.deiconify()
        win.focus_force()
        self.refresh()

    def pip_title(self):
        key = {"acc": "Tích lũy thời gian", "sw": "Đồng hồ bấm giờ", "alarm": "Báo thức", "cd": "Đếm ngược"}.get(self.focus)
        return self.tr(key) if key else "Pomodoro"

    def close_focus(self):
        if self.pip:
            self.pip["win"].destroy()
        self.pip, self.focus = None, None
        self.refresh()

    def toggle_focus_fullscreen(self):
        p = self.pip
        win = p["win"]
        p["full"] = not p["full"]
        if not p["full"]:
            geo = p["geo"]
        else:
            p["geo"] = win.geometry()
            if WINDOWS:
                x, y, w, h = self.work_area(True, p["hwnd"])
            else:
                x, y, w, h = 0, 0, win.winfo_screenwidth(), win.winfo_screenheight()
            geo = f"{w}x{h}+{x}+{y}"
        win.geometry(geo)
        win.update_idletasks()
        self.round_pip()
        win.focus_force()

    def round_pip(self):
        if not (WINDOWS and self.pip and self.pip["hwnd"]):
            return
        win = self.pip["win"]
        r = 0 if self.pip["full"] else RADIUS * 2
        rgn = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, win.winfo_width() + 1, win.winfo_height() + 1, r, r)
        ctypes.windll.user32.SetWindowRgn(self.pip["hwnd"], rgn, True)

    def pip_background(self, w, h):
        """Cùng ảnh nền, độ sáng, độ trong suốt và màu chủ đề như cửa sổ chính."""
        colors = THEMES[self.config["theme"]]
        if self.raw_bg:
            sc = max(w / self.raw_bg.width, h / self.raw_bg.height) * max(1.0, self.config["bg_scale"])
            size = (max(w, round(self.raw_bg.width * sc)), max(h, round(self.raw_bg.height * sc)))
            left, up = (size[0] - w) // 2, (size[1] - h) // 2
            img = self.raw_bg.resize(size, Image.Resampling.BICUBIC).crop((left, up, left + w, up + h))
            img = ImageEnhance.Brightness(img).enhance(self.config["bg_brightness"])
        else:
            img = self.gradient(["#%02x%02x%02x" % tuple(v // 2 for v in self.rgb(c)) for c in colors], (w, h))
        img = ImageEnhance.Color(img.filter(ImageFilter.GaussianBlur(7))).enhance(1.5)
        img = ImageEnhance.Brightness(img).enhance(1.1).convert("RGBA")
        dark = (15, 23, 42, int(200 * (1 - self.config["frame_opacity"])))
        for fill in (dark, (255, 255, 255, 22)):
            img = Image.alpha_composite(img, Image.new("RGBA", (w, h), fill))
        bar = self.gradient(colors, (w, 46)).convert("RGBA")
        bar.putalpha(48)
        img.alpha_composite(bar, (0, 0))
        img.alpha_composite(self.sheen(Image.new("L", (w, h), 255), 70, 42))
        return ImageTk.PhotoImage(img)

    @contextlib.contextmanager
    def on_pip(self):
        """Tạm cho các hàm vẽ sẵn có vẽ sang cửa sổ PiP."""
        names = ("canvas", "hits", "bars", "areas", "tiles", "hover", "glass_cache")
        saved = {n: getattr(self, n) for n in names}
        for n in names:
            setattr(self, n, self.pip[n])
        try:
            yield
        finally:
            for n in names:
                self.pip[n] = getattr(self, n)
                setattr(self, n, saved[n])

    # ---------- Phóng to toàn bộ nội dung PiP khi full screen ----------
    def zoom_photo(self, photo, zoom):
        im = ImageTk.getimage(photo)
        size = (max(1, round(im.width * zoom)), max(1, round(im.height * zoom)))
        return ImageTk.PhotoImage(im.resize(size, Image.Resampling.LANCZOS))

    def sharpen(self, photo, zoom):
        """Vẽ lại ở cỡ lớn; chỉ kéo giãn khi ảnh không có cách vẽ lại."""
        make = getattr(photo, "sharp", None)
        return ImageTk.PhotoImage(make(zoom)) if make else self.zoom_photo(photo, zoom)

    def zoom_canvas(self, c, zoom):
        photos = {str(p): p for p in [*self.glass_cache.values(), *self.wake_photo.values()]}
        keep = self.pip["keep"] = []
        for item in c.find_all():
            tags, kind = c.gettags(item), c.type(item)
            if "bg" in tags:
                continue
            c.scale(item, 0, 0, zoom, zoom)
            if kind == "text":
                family, size, *style = c.tk.splitlist(c.itemcget(item, "font"))
                c.itemconfig(item, font=(family, round(int(size) * zoom), *style),
                             width=float(c.itemcget(item, "width")) * zoom)
            elif kind == "image":
                name = str(c.itemcget(item, "image"))
                if name not in photos:
                    continue
                wave_item = any(t.startswith("wake_") for t in tags)
                key = ("zoom", name, zoom)
                big = None if wave_item else self.glass_cache.get(key)
                if big is None:
                    big = self.sharpen(photos[name], zoom)
                    if not wave_item:
                        self.glass_cache[key] = big
                keep.append(big)
                c.itemconfig(item, image=big)
            else:
                c.itemconfig(item, width=float(c.itemcget(item, "width")) * zoom)

    def pip_logical(self, e):
        """Đổi tọa độ chuột về tọa độ trước khi phóng to."""
        zoom = self.pip.get("zoom", 1.0)
        e.x, e.y = e.x / zoom, e.y / zoom

    def pip_drag(self, e):
        self.pip_logical(e)
        self.on_drag(e)

    def draw_focus(self):
        if not self.pip:
            return
        style = tuple(self.config[k] for k in ("theme", "bg_image_path", "bg_scale", "bg_brightness",
                                               "frame_opacity", "font_family", "font_size"))
        with self.on_pip():
            c = self.canvas
            w, h = max(760, c.winfo_width()), max(460, c.winfo_height())
            c.delete("all")
            if self.pip["style"] != style:  # đổi giao diện thì vẽ lại nút theo màu mới
                self.pip["style"] = style
                self.glass_cache.clear()
            key = ("bg", w, h)
            if key not in self.glass_cache:
                for old in [k for k in self.glass_cache if k[0] == "bg"]:
                    del self.glass_cache[old]
                self.glass_cache[key] = self.pip_background(w, h)
            c.create_image(0, 0, image=self.glass_cache[key], anchor="nw", tags="bg")
            zoom = 1.0
            if self.pip["full"]:
                zoom = max(1.0, min(w / 1000, h / (780 if self.focus == "acc" else 560)))
            self.pip["zoom"] = zoom
            w, h = int(w / zoom), int(h / zoom)
            self.hits, self.bars, self.areas, self.tiles = [], {}, {}, []
            self.text(PAD, 24, self.pip_title(), self.accent(), 0, True, "w")
            cw = self.button(w - 10, 23, "✕", "#F87171", self.close_focus, "e")
            self.button(w - 18 - cw, 23, "⛶", self.accent(), self.toggle_focus_fullscreen, "e")
            c.create_line(18, 46, w - 18, 46, fill="#94A3B8", tags="fg")
            rect = (0, 48, w, h - 48)
            if self.focus == "acc":
                self.focus_acc(rect)
            else:
                getattr(self, "sec_" + self.focus)(rect, True)
            if zoom != 1.0:
                self.zoom_canvas(c, zoom)

    def pip_box(self, e):
        return next((h for h in self.pip["hits"]
                     if h[0][0] <= e.x <= h[0][2] and h[0][1] <= e.y <= h[0][3]), None)

    def pip_click(self, e):
        self.pip_logical(e)
        win = self.pip["win"]
        win.focus_force()
        for name, (x, y1, y2, over) in self.pip["bars"].items():
            if abs(e.x - x) <= 9 and y1 <= e.y <= y2:
                self.drag = ("bar", name, y1, y2, over)
                return self.on_drag(e)
        hit = self.pip_box(e)
        if hit:
            return hit[1]()
        if self.pip["full"]:
            return
        w, h = win.winfo_width(), win.winfo_height()
        if e.x > w - 20 and e.y > h - 20:
            self.drag = ("pipsize", e.x_root, e.y_root, w, h)
        elif e.y < 46:
            self.drag = ("pipmove", e.x_root, e.y_root, win.winfo_x(), win.winfo_y())

    def pip_motion(self, e):
        self.pip_logical(e)
        hit = self.pip_box(e)
        box = hit[0] if hit else None
        self.pip["canvas"].config(cursor="hand2" if box else "")
        if box != self.pip["hover"]:
            self.pip["hover"] = box
            self.draw_focus()
            self.update_labels()

    def pip_wheel(self, e):
        self.pip_logical(e)
        step = -1 if (e.num == 4 or e.delta > 0) else 1
        for (x1, y1, x2, y2), var, hi in self.pip["tiles"]:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                return self.bump(var, -step, hi)
        for name, (x, y1, y2) in self.pip["areas"].items():
            if y1 <= e.y <= y2 and (self.focus != "acc" or e.x > x - 320):
                self.scroll[name] = max(0, self.scroll[name] + step)
                return self.refresh()

    def pip_key(self, e):
        if e.keysym == "Escape":
            if self.pip["full"]:
                return self.toggle_focus_fullscreen()
            return self.close_focus()
        for tile, var, hi in self.pip["tiles"]:
            if tile == self.pip["hover"] and e.char.isdigit():
                lo, text = getattr(var, "lo", 0), var.get()
                value = int(("0" if text == "∞" else text[-1]) + e.char)
                if not lo <= value <= hi:
                    value = max(lo, int(e.char))
                var.set("∞" if value == 0 and getattr(var, "inf", False) else f"{value:02d}")
                return self.refresh()

    def focus_acc(self, rect):
        """Tích lũy thời gian: đồng hồ bên trái, bên phải là Lịch sử tích lũy (trên) và Lịch sử ngày (dưới)."""
        x, y, w, h = rect
        lw = int(w * (4 / 6))
        rw, split = w - lw, int(h * 0.5)
        self.sec_acc((x, y, lw, h), True)
        self.canvas.create_line(x + lw, y + 28, x + lw, y + h - 28, fill="#475569", tags="fg")
        self.draw_days((x + lw, y, rw - 0, split))
        self.canvas.create_line(x + lw + 28, y + split, x + w - 28, y + split, fill="#475569", tags="fg")
        self.draw_logs((x + lw, y + split, rw, h - split))

    def help_tip(self, hx, hy, tips):
        """Bảng hướng dẫn hiện phía trên dấu ? (dùng cho khung nằm sát đáy cửa sổ)."""
        c = self.canvas
        f = self.fnt_obj(self.font(-1))
        tw, pad = 340, 16
        lines = ["• " + self.tr(k) for k in tips]
        heights = [self.wrap_lines(t, f, tw - pad * 2) * f.metrics("linespace") + 6 for t in lines]
        head_h = self.fnt_obj(self.font(0, True)).metrics("linespace") + 8
        th = pad * 2 + head_h + sum(heights)
        tx, ty = max(8, min(hx - 10, self.top[2] - tw - 10)), max(4, hy - 16 - th)
        key = ("tip", tw, th)
        if key not in self.glass_cache:
            k = 3
            im = Image.new("RGBA", (tw * k, th * k), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle((0, 0, tw * k - 1, th * k - 1), 14 * k, fill=(15, 23, 42, 245),
                                                 outline=(255, 255, 255, 55), width=k)
            self.glass_cache[key] = ImageTk.PhotoImage(im.resize((tw, th), Image.Resampling.LANCZOS))
        c.create_image(tx, ty, image=self.glass_cache[key], anchor="nw", tags="fg")
        self.text(tx + pad, ty + pad, self.tr("Cách dùng"), self.accent(), 0, True, "nw")
        yy = ty + pad + head_h
        for t, hh in zip(lines, heights):
            self.text(tx + pad, yy, t, "#E5E7EB", -1, anchor="nw", wrap=tw - pad * 2)
            yy += hh

    def wrap_lines(self, text, font, width):
        """Đếm số dòng khi ngắt chữ theo bề rộng (tiếng Trung không có dấu cách thì ngắt từng chữ)."""
        sep = " " if " " in text else ""
        count, cur = 1, ""
        for tok in (text.split(" ") if sep else list(text)):
            trial = cur + sep + tok if cur else tok
            if cur and font.measure(trial) > width:
                count, cur = count + 1, tok
            else:
                cur = trial
        return count

    def update_labels(self):
        self.write_labels()
        if self.pip:
            with self.on_pip():
                self.write_labels()

    def write_labels(self):
        now = clock_now()
        live = time.time() - self.start_timestamp if self.is_running else 0
        total = self.data.get(self.current_key(), {}).get("total_seconds", 0) + live
        for tag, value in (("session", fmt(live)), ("total", f"{self.tr('Hôm nay')}: {fmt(total)}"),
                           ("sw", self.sw_text()),
                           ("clock", f"{now:%H:%M:%S}"),
                           ("day", f"{WEEKDAYS.get(self.config['lang'], THU)[now.weekday()]}, {now:%d/%m/%Y}")):
            self.canvas.itemconfig(tag, text=value)
        if self.ringing:
            self.canvas.itemconfig("left", text=self.tr("Đang reo"))
        elif self.alarm:
            left = max(0, self.alarm["target"] - time.time())
            self.canvas.itemconfig("left", text=fmt(math.ceil(left)))
            self.set_arc("arc", max(0.1, min(359.9, 360 * left / self.alarm["total"])))
        if self.pomo:
            left = max(0, self.pomo["target"] - time.time())
            secs = math.ceil(left)
            self.canvas.itemconfig("pleft", text=f"{secs // 60:02d}:{secs % 60:02d}")
            self.set_arc("parc", max(0.1, min(359.9, 360 * left / self.pomo["total"])))
        if self.cd_ringing:
            self.canvas.itemconfig("cleft", text=self.tr("Đang reo"))
        elif self.cd:
            left = max(0, self.cd["target"] - time.time())
            self.canvas.itemconfig("cleft", text=fmt(math.ceil(left)))
            self.set_arc("carc", max(0.1, min(359.9, 360 * left / self.cd["total"])))

    def tick(self):
        if datetime.now().date() != self.seen_day:  # sang ngày mới: cập nhật điểm danh, streak và dọn lịch sử cũ
            self.seen_day = datetime.now().date()
            self.prune_history()
            self.refresh()
        if self.alarm and not self.ringing and time.time() >= self.alarm["target"]:
            self.ring()
        self.pomo_tick()
        self.cd_tick()
        if self.ringing and time.time() >= self.ring_end:  # tự tắt sau 1 phút
            self.alarm_stop()
        self.update_labels()
        self.root.after(100, self.tick)

    # ---------- Đồng hồ bấm giờ và báo thức ----------
    def sw_text(self):
        t = time.time() - self.sw_start if self.sw_start else 0
        return f"{fmt(t)}.{int(t * 10) % 10}"

    def sw_lap(self, label="Vòng"):
        self.lap_count = self.lap_count + 1 if label == "Vòng" else 0
        now = clock_now()
        self.laps.insert(0, [self.sw_text(), f"{label}, {now:%H:%M %d/%m/%Y}", now.date().isoformat(), self.hm(self.sw_start)])
        self.scroll["sw"] = 0
        self.save_extra()
        self.refresh()

    def sw_toggle(self):
        if self.sw_start is None:
            self.sw_start = time.time()
            self.refresh()
        else:
            self.sw_lap("Dừng")
            self.sw_start = None
            self.refresh()

    def alarm_on(self):
        try:
            hour, minute = int(self.hh.get()), int(self.mm.get())
            now = clock_now()
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0).timestamp()
        except ValueError:
            return
        if target <= time.time():
            target += 86400  # giờ đã qua thì hẹn sang ngày mai
        self.alarm = {"target": target, "total": target - time.time()}
        self.root.focus_set()
        self.save_extra()
        self.refresh()

    def alarm_stop(self):
        if self.ringing:
            self.ringing.set()
            if self.alarm_log and not self.alarm_log[-1].get("end"):
                self.alarm_log[-1]["end"] = clock_now().strftime("%H:%M")
            if WINDOWS:
                import winsound
                winsound.PlaySound(None, 0)
        self.ringing = self.alarm = None
        self.save_extra()
        self.refresh()

    def save_extra(self):
        self.prune_history()  # chỉ giữ 30 ngày gần nhất, không giới hạn số lần trong ngày
        try:
            write_json(EXTRA_FILE, {"alarm": self.alarm, "rung": self.rung, "laps": self.laps,
                           "pomo": self.pomo, "pomo_done": self.pomo_done, "pomo_log": self.pomo_log,
                           "cd": self.cd, "cd_log": self.cd_log,
                           "alarm_log": self.alarm_log, "pomo_runs": self.pomo_runs}, None)
        except OSError:
            pass

    # ---------- Pomodoro ----------
    def hm(self, stamp):
        return datetime.fromtimestamp(stamp, ZONE).strftime("%H:%M")

    def close_pomo_run(self):
        if self.pomo_runs and not self.pomo_runs[-1].get("e"):
            self.pomo_runs[-1]["e"] = clock_now().strftime("%H:%M")

    def cur_volume(self):
        return self.config["volume"] if self.vol_override is None else self.config.get(self.vol_override, 0.8)

    def pomo_note(self, kind, mins):
        now = clock_now()
        self.pomo_log.append({"d": now.date().isoformat(), "t": now.strftime("%H:%M"), "k": kind, "m": mins,
                              "b": self.hm(self.pomo["target"] - self.pomo["total"])})

    def pomo_start(self):
        try:
            focus, rest = max(1, min(99, int(self.pf.get()))), max(1, min(99, int(self.pb.get())))
            rounds = 0 if self.pr.get() == "∞" else int(self.pr.get())
        except ValueError:
            return
        self.config.update(pomo_focus=focus, pomo_break=rest, pomo_rounds=rounds)
        for key in ("pomo_focus", "pomo_break", "pomo_rounds"):
            self.save_key(key)
        self.pomo = {"phase": "focus", "target": time.time() + focus * 60, "total": focus * 60,
                     "round": 1, "rounds": rounds}
        now = clock_now()
        self.pomo_runs.append({"d": now.date().isoformat(), "s": now.strftime("%H:%M"), "e": None})
        self.root.focus_set()
        self.save_extra()
        self.refresh()

    def pomo_stop(self):
        p = self.pomo
        if p:  # pha đang chạy dở cũng được ghi, với trạng thái Kết thúc
            now = clock_now()
            done = max(0, min(p["total"], p["total"] - (p["target"] - time.time())))
            self.pomo_log.append({"d": now.date().isoformat(), "t": now.strftime("%H:%M"), "k": "stop", "m": 0,
                                  "b": self.hm(p["target"] - p["total"]), "sec": round(done), "end": True})
        self.pomo = None
        self.close_pomo_run()
        if self.pomo_snd:
            self.pomo_snd.set()
            if WINDOWS and not (self.ringing or self.cd_ringing):
                import winsound
                winsound.PlaySound(None, 0)
        self.save_extra()
        self.refresh()

    def pomo_alert(self, seconds, phase="focus"):
        """Lặp chuông trong `seconds` giây rồi nhỏ dần trong 3 giây."""
        if self.ringing or self.cd_ringing:
            return
        if self.pomo_snd:
            self.pomo_snd.set()
        self.pomo_snd = threading.Event()
        threading.Thread(target=self.fade_sound, args=(self.pomo_snd, seconds, 3, self.config.get(f"pomo_{phase}_sound", "default")), daemon=True).start()

    def fade_sound(self, stop, seconds, fade, kind=None):
        total = seconds + fade
        end = time.time() + total
        kind = kind or "default"
        volume = self.config.get("pomo_volume", 0.8)
        if not WINDOWS:
            while not stop.is_set() and time.time() < end:
                print("\a", end="", flush=True)
                stop.wait(1)
            return
        import winsound
        if kind not in self.MELODIES and self.mci_open(kind, "bamgiopomo"):
            self.mci("play bamgiopomo from 0")
            while not stop.is_set() and time.time() < end:
                level = volume * min(1, max(0, end - time.time()) / fade)
                self.mci(f"setaudio bamgiopomo volume to {int(level * 1000)}")
                if self.mci("status bamgiopomo mode")[1] != "playing":
                    self.mci("play bamgiopomo from 0")
                stop.wait(0.1)
            self.mci("close bamgiopomo")
            return
        params, base, gain = self.load_sound(kind)
        per_second = params[2] * params[0]
        count, tail = int(total * per_second), fade * per_second
        out = array("h", (max(-32767, min(32767, int(base[i % len(base)] * volume * gain * min(1, (count - i) / tail))))
                          for i in range(count)))
        path = os.path.join(tempfile.gettempdir(), "bam_gio_pomo.wav")
        try:
            with wave.open(path, "wb") as f:
                f.setparams(params)
                f.writeframes(out.tobytes())
            if not stop.is_set():
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                stop.wait(total)
        except (OSError, RuntimeError):
            winsound.Beep(880, 600)

    def pomo_tick(self):
        p = self.pomo
        if not p or time.time() < p["target"]:
            return
        self.pomo_note(p["phase"], round(p["total"] / 60))
        rounds, current = p.get("rounds", 0), p.get("round", 1)
        if p["phase"] == "focus":
            phase = "break"
        else:
            phase, current = "focus", current + 1
            if rounds and current > rounds:
                self.pomo = None
                self.close_pomo_run()
                self.pomo_log[-1]["end"] = True
                self.save_extra()
                self.refresh()
                return self.pomo_alert(10, "break")
        mins = int(self.config["pomo_break" if phase == "break" else "pomo_focus"])
        self.pomo = {"phase": phase, "target": time.time() + mins * 60, "total": mins * 60,
                     "round": current, "rounds": rounds}
        self.save_extra()
        self.refresh()
        self.pomo_alert(10 if phase == "break" else 5, phase)

    # ---------- Cooldown (đếm ngược) ----------
    def cd_start(self):
        try:
            h, m, s = int(self.ch.get()), int(self.cm.get()), int(self.cs.get())
        except ValueError:
            return
        total = h * 3600 + m * 60 + s
        if total <= 0:
            return
        self.config.update(cd_h=h, cd_m=m, cd_s=s)
        for key in ("cd_h", "cd_m", "cd_s"):
            self.save_key(key)
        self.cd = {"target": time.time() + total, "total": total}
        self.root.focus_set()
        self.save_extra()
        self.refresh()

    def cd_stop(self):
        if self.cd_ringing:
            self.cd_ringing.set()
            self.cd_ringing = None
            if WINDOWS and not self.ringing:
                import winsound
                winsound.PlaySound(None, 0)
        self.cd = None
        self.save_extra()
        self.refresh()

    def cd_tick(self):
        """Hết giờ: giữ vòng tròn, hiện Đang reo trong 30 giây."""
        if self.cd_ringing and time.time() >= self.cd_ring_end:
            return self.cd_stop()
        c = self.cd
        if not c or time.time() < c["target"]:
            return
        now = clock_now()
        self.cd_log.append({"d": now.date().isoformat(), "t": now.strftime("%H:%M"), "s": round(c["total"]), "b": self.hm(c["target"] - c["total"])})
        self.cd = None
        self.cd_ringing, self.cd_ring_end = threading.Event(), time.time() + 15
        self.save_extra()
        self.refresh()
        if not self.ringing:
            threading.Thread(target=self.cd_sound, args=(self.cd_ringing, self.cd_ring_end), daemon=True).start()

    def cd_sound(self, stop, end):
        self.vol_override = "cd_volume"
        try:
            self.play_sound(stop, end, self.config.get("cd_alarm_sound", "default"))
        finally:
            self.vol_override = None

    def ring(self):
        if self.cd_ringing:
            self.cd_ringing.set()
            self.vol_override = None
        if self.pomo_snd:
            self.pomo_snd.set()
        self.ringing = stop = threading.Event()
        self.ring_end = time.time() + 60
        stamp = f"{clock_now():%H:%M %d/%m/%Y}"
        self.rung.insert(0, stamp)
        begin = self.hm(self.alarm["target"] - self.alarm["total"]) if self.alarm else None
        self.alarm_log.append({"ring": stamp, "start": begin, "end": None})
        self.save_extra()
        self.refresh()
        threading.Thread(target=self.play_sound, args=(stop, self.ring_end), daemon=True).start()

    def play_sound(self, stop, end, kind=None):
        """Chạy ở luồng riêng để giao diện không chặn tiếng chuông."""
        try:
            import winsound
        except ImportError:
            while not stop.is_set() and time.time() < end:
                print("\a", end="", flush=True)
                stop.wait(1)
            return
        if self.mci_alarm(stop, end, kind):
            return
        path = os.path.join(tempfile.gettempdir(), "bam_gio_chuong.wav")
        try:
            while not stop.is_set() and time.time() < end:
                self.write_alarm_wav(path, kind)
                winsound.PlaySound(path, winsound.SND_FILENAME)
        except (OSError, RuntimeError):
            while not stop.is_set() and time.time() < end:
                winsound.Beep(880, 400)
                stop.wait(0.2)

    # ---------- Chuột, phím ----------
    def hit(self, e):
        for (x1, y1, x2, y2), command in self.hits:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                return command

    def on_click(self, e):
        for name, (x, y1, y2, over) in self.bars.items():
            if abs(e.x - x) <= 9 and y1 <= e.y <= y2:
                self.drag = ("bar", name, y1, y2, over)
                return self.on_drag(e)
        command = self.hit(e)
        if command:
            command()
        elif self.confirm:
            return
        elif self.menu:  # bấm ra ngoài menu thì đóng lại
            x1, y1, x2, y2 = self.menu_box
            if not (x1 <= e.x <= x2 and y1 <= e.y <= y2):
                self.menu = None
                self.refresh()
        elif WINDOWS:
            w, h = self.root.winfo_width(), self.root.winfo_height()
            if self.normal_geo:
                if e.y < BAR_H:  # giữ thanh trên khi đang phóng to: kéo là thu về cỡ cũ
                    self.drag = ("restore", e.x_root, e.y_root, e.x, e.y)
                return
            if e.x > w - 20 and e.y > h - 20:  # kéo góc phải dưới để đổi cỡ
                self.drag = ("size", e.x_root, e.y_root, w, h)
            elif e.y < GAP + 44:  # kéo thanh trên để di chuyển
                self.drag = ("move", e.x_root, e.y_root, self.root.winfo_x(), self.root.winfo_y())

    def on_motion(self, e):
        box = next((b for b, _ in self.hits if b[0] <= e.x <= b[2] and b[1] <= e.y <= b[3]), None)
        corner = WINDOWS and e.x > self.root.winfo_width() - 20 and e.y > self.root.winfo_height() - 20
        self.canvas.config(cursor="hand2" if box else "size_nw_se" if corner else "")
        if box != self.hover:
            self.hover = box
            if not self.menu_job and not self.hover_job:  # gộp nhiều lần rê chuột thành một lần vẽ
                self.hover_job = self.root.after_idle(self.hover_redraw)

    def on_leave(self, e):
        self.hover = None
        self.refresh()

    def bump(self, var, step, hi):
        lo = getattr(var, "lo", 0)  # giá trị thấp nhất của ô (ô Pomodoro tập trung/nghỉ là 1)
        text = var.get()
        cur = 0 if text == "∞" else int(text)
        cur = lo + (cur - lo + step) % (hi - lo + 1)
        var.set("∞" if cur == 0 and getattr(var, "inf", False) else f"{cur:02d}")
        self.refresh()

    def on_key(self, e):
        if self.confirm:  # Esc = Không
            if e.keysym == "Escape":
                self.close_confirm()
            return
        if self.focus and not self.menu and e.keysym == "Escape":  # Esc đóng cửa sổ lớn
            return self.close_focus()
        if self.menu:  # menu đang mở: Esc để đóng, gõ chữ để tìm thành phố
            if e.keysym == "Escape":
                self.menu = None
            elif self.menu == "zone" and e.keysym == "BackSpace":
                self.menu_query = self.menu_query[:-1]
            elif self.menu == "zone" and e.char and e.char.isprintable():
                self.menu_query += e.char
            else:
                return
            self.scroll["zone"] = 0
            return self.refresh()
        for tile, var, hi in self.tiles:  # rê chuột vào ô rồi gõ số
            if tile == self.hover and e.char.isdigit():
                lo, text = getattr(var, "lo", 0), var.get()
                value = int(("0" if text == "∞" else text[-1]) + e.char)
                if not lo <= value <= hi:
                    value = max(lo, int(e.char))
                var.set("∞" if value == 0 and getattr(var, "inf", False) else f"{value:02d}")
                return self.refresh()

    # ---------- Chức năng ----------
    wheel_time = tick_time = 0
    anim = gear_path = None
    pending = {}

    def on_wheel(self, e):
        step = -1 if (e.num == 4 or e.delta > 0) else 1
        if self.confirm:
            return
        if self.menu:
            if self.menu == "zone":
                self.scroll_by("zone", step)
            return
        for (x1, y1, x2, y2), var, hi in self.tiles:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                self.gear_sound()
                return self.bump(var, -step, hi)
        for name, (x, y1, y2) in self.areas.items():
            px, py, pw, ph = self.rects[{"sw": 1, "hist": 2, "alarm": 3, "box": 4, "pomo": 7, "cd": 6}[name]]
            inside = px <= e.x <= px + pw and py <= e.y <= py + ph
            if inside:
                return self.scroll_by(name, step)

    def scroll_by(self, name, step):
        now = time.time()
        gap, self.wheel_time = now - self.wheel_time, now
        boost = 3 if gap < 0.04 else 2 if gap < 0.09 else 1  # lăn càng nhanh đi càng xa
        left = self.pending.get(name, 0)
        self.pending[name] = (left if left * step > 0 else 0) + step * boost
        if not self.anim:
            self.animate_scroll()

    def animate_scroll(self):
        self.anim, moved = None, False
        for name, left in list(self.pending.items()):
            move = math.ceil(abs(left) * 0.35) * (1 if left > 0 else -1)  # chậm dần khi gần dừng
            over = self.bars.get(name, (0, 0, 0, 0))[3]
            new = max(0, min(over, self.scroll[name] + move))
            if new != self.scroll[name]:
                self.scroll[name], moved = new, True
                self.pending[name] = left - move
            else:
                self.pending[name] = 0
            if not self.pending[name]:
                del self.pending[name]
        if moved:
            self.refresh()
            self.gear_sound()
        if self.pending:
            self.anim = self.root.after(30, self.animate_scroll)

    def gear_sound(self):
        if not WINDOWS or self.ringing or time.time() - self.tick_time < 0.06:
            return
        self.tick_time = time.time()
        import winsound
        try:
            if not self.gear_path:
                path = os.path.join(tempfile.gettempdir(), "bam_gio_banh_rang.wav")
                with wave.open(path, "wb") as f:
                    f.setparams((1, 2, 22050, 0, "NONE", "NONE"))
                    f.writeframes(b"".join(struct.pack("<h", int(
                        5000 * math.exp(-i / 110) * (math.sin(2 * math.pi * 240 * i / 22050)
                        + 0.4 * math.sin(2 * math.pi * 1100 * i / 22050))))
                        for i in range(700)))
                self.gear_path = path
            winsound.PlaySound(self.gear_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except (OSError, RuntimeError):
            pass

    def refresh(self):
        self.draw()
        self.update_labels()

    def start_timer(self):
        if not self.is_running:
            self.is_running = True
            self.start_timestamp = time.time()
            self.start_time_str = clock_now().strftime("%H:%M:%S")
            self.refresh()

    def stop_timer(self):
        if not self.is_running:
            return
        self.is_running = False
        elapsed = round(time.time() - self.start_timestamp, 2)
        key = self.current_key()
        day = self.data.setdefault(key, {"total_seconds": 0, "logs": [], "note": "", "tz": zone_label(self.config["zone"])})
        day["total_seconds"] += elapsed
        day["last"] = time.time()
        day["logs"].append({"start": self.start_time_str, "stop": clock_now().strftime("%H:%M:%S"),
                            "duration": elapsed})
        self.save_data()
        self.select(key)

    def select(self, date_str):
        self.selected_date, self.scroll["hist"] = date_str, 0
        self.refresh()

    def save_data(self):
        try:
            write_json(DATA_FILE, self.data)
        except OSError:
            write_json(os.path.join(BASE_DIR, "time_tracker_backup.json"), self.data)

    def toggle_pin(self):
        self.is_pinned = not self.is_pinned
        for win in [self.root, self.custom_win, self.pip and self.pip["win"], *self.note_windows.values()]:
            if win and win.winfo_exists():
                win.attributes("-topmost", self.is_pinned)
        self.refresh()

    BG, CARD, FG, MUTED = "#111827", "#1E293B", "#F1F5F9", "#94A3B8"

    def popup(self, title):
        win = tk.Toplevel(self.root)
        win.withdraw()
        win.title(title)
        win.configure(bg=self.BG)
        win.transient(self.root)
        if WINDOWS:
            win.overrideredirect(True)
        win.attributes("-topmost", self.is_pinned)
        win.close = win.destroy
        head = tk.Frame(win, bg=self.CARD, height=44)
        head.pack(fill="x")
        head.pack_propagate(False)
        name = tk.Label(head, text=title, bg=self.CARD, fg=self.FG, font=self.font(1, True))
        name.pack(side="left", padx=16)
        x = tk.Label(head, text="✕", bg=self.CARD, fg=self.MUTED, font=self.font(2), cursor="hand2")
        x.pack(side="right", padx=14)
        x.bind("<Button-1>", lambda e: win.close())
        x.bind("<Enter>", lambda e: x.config(fg="#F87171"))
        x.bind("<Leave>", lambda e: x.config(fg=self.MUTED))
        strip = ImageTk.PhotoImage(self.gradient(THEMES[self.config["theme"]], (640, 3)))
        line = tk.Label(win, image=strip, bg=self.BG, bd=0, height=3)
        line.image = strip
        line.pack(fill="x")

        def press(e):
            win.grab_at = (e.x_root - win.winfo_x(), e.y_root - win.winfo_y())

        def move(e):
            win.geometry(f"+{e.x_root - win.grab_at[0]}+{e.y_root - win.grab_at[1]}")

        for part in (head, name):
            part.bind("<Button-1>", press)
            part.bind("<B1-Motion>", move)
        win.bind("<Escape>", lambda e: win.close())
        return win

    def show_center(self, win, w, h=None):
        """Đặt cửa sổ vào chính giữa app."""
        self.root.update_idletasks()
        win.update_idletasks()
        h = h or win.winfo_reqheight()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{x}+{y}")
        win.deiconify()
        win.lift()
        if WINDOWS:
            win.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
            rgn = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, w + 1, h + 1, RADIUS * 2, RADIUS * 2)
            ctypes.windll.user32.SetWindowRgn(hwnd, rgn, True)
        win.focus_force()

    def round_image(self, w, h, colors, radius):
        big = self.gradient(colors, (w * 3, h * 3)).convert("RGBA")
        mask = Image.new("L", big.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), radius * 3, fill=255)
        big.putalpha(mask)
        return ImageTk.PhotoImage(big.resize((w, h), Image.Resampling.LANCZOS))

    def pill_button(self, parent, text, command, colors=("#334155", "#334155")):
        w = self.fnt_obj(self.font(0, True)).measure(text) + 30
        h = self.fnt_obj(self.font(0, True)).metrics("linespace") + 14
        c = tk.Canvas(parent, width=w, height=h, bg=self.BG, highlightthickness=0, cursor="hand2")
        normal = self.round_image(w, h, colors, h // 2)
        light = ["#%02x%02x%02x" % tuple(min(255, v + 30) for v in self.rgb(col)) for col in colors]
        c.images = (normal, self.round_image(w, h, light, h // 2))
        item = c.create_image(0, 0, image=normal, anchor="nw")
        c.create_text(w / 2, h / 2, text=text, fill="#FFFFFF", font=self.font(0, True))
        c.bind("<Enter>", lambda e: c.itemconfig(item, image=c.images[1]))
        c.bind("<Leave>", lambda e: c.itemconfig(item, image=c.images[0]))
        c.bind("<Button-1>", lambda e: command())
        return c

    def slider(self, parent, label, lo, hi, res, value, command):
        top = tk.Frame(parent, bg=self.BG)
        top.pack(fill="x", padx=20, pady=(8, 0))
        tk.Label(top, text=label, bg=self.BG, fg=self.MUTED, font=self.font(-1)).pack(side="left")
        shown = tk.Label(top, bg=self.BG, fg=self.FG, font=self.font(-1, True))
        shown.pack(side="right")
        c = tk.Canvas(parent, width=400, height=18, bg=self.BG, highlightthickness=0, cursor="hand2")
        c.pack(padx=20)
        accent = THEMES[self.config["theme"]][0]

        def draw(v):
            x = 8 + 384 * (v - lo) / (hi - lo)
            c.delete("all")
            c.create_line(8, 9, 392, 9, fill="#334155", width=4, capstyle="round")
            c.create_line(8, 9, x, 9, fill=accent, width=4, capstyle="round")
            c.create_oval(x - 7, 2, x + 7, 16, fill="#FFFFFF", width=0)
            shown.config(text=str(int(v)) if res >= 1 else f"{round(v * 100)}%")

        def drag(e):
            frac = max(0, min(1, (e.x - 8) / 384))
            v = round(lo + round(frac * (hi - lo) / res) * res, 2)
            v = int(v) if res >= 1 else v
            draw(v)
            command(v)

        c.bind("<Button-1>", drag)
        c.bind("<B1-Motion>", drag)
        draw(value)
        return draw

    def open_note(self, date_str):
        old = self.note_windows.get(date_str)
        if old and old.winfo_exists():
            self.show_center(old, 460, 360)
            return
        title = f"{self.tr('Ghi chú ngày')} {date_of(date_str)}"
        win = self.note_windows[date_str] = self.popup(title)
        tk.Label(win, text=self.tz_text(self.data[date_str]), bg=self.BG, fg=self.MUTED,
                 font=self.font(-1)).pack(anchor="w", padx=18, pady=(10, 4))

        def save(event=None):
            self.data[date_str]["note"] = txt.get("1.0", "end-1c").strip()
            self.save_data()
            win.destroy()
            self.refresh()
            return "break"

        bar = tk.Frame(win, bg=self.BG)
        bar.pack(side="bottom", fill="x", padx=16, pady=12)
        self.pill_button(bar, self.tr("Lưu"), save, THEMES[self.config["theme"]]).pack(side="right")
        self.pill_button(bar, self.tr("Hủy"), win.destroy).pack(side="right", padx=8)
        txt = tk.Text(win, font=self.font(), wrap="word", bg=self.CARD, fg=self.FG,
                      insertbackground=self.FG, relief="flat", padx=12, pady=10, height=5)
        txt.pack(fill="both", expand=True, padx=16)
        txt.insert("1.0", self.data[date_str].get("note", ""))
        txt.bind("<Control-s>", save)
        self.show_center(win, 460, 360)
        txt.focus_set()

    SOUNDS = {"default": "Mặc định", "iphone": "Kiểu iPhone", "samsung": "Kiểu Samsung",
              "xiaomi": "Kiểu Xiaomi", "oppo": "Kiểu Oppo / Vivo"}
    # (các nốt (tần số Hz, giây), độ tắt dần): tự tạo bằng code, mô phỏng phong cách chứ không phải bản gốc của hãng
    MELODIES = {
        "default": ([(880, .15), (0, .15)] * 3, 0),
        "iphone": ([(659, .11), (784, .11), (988, .11), (1319, .26), (0, .05), (988, .11), (1319, .3), (0, .35)], 5),
        "samsung": ([(523, .16), (659, .16), (784, .16), (1047, .34), (0, .12), (784, .16), (1047, .4), (0, .3)], 4),
        "xiaomi": ([(1047, .09), (1319, .09), (1047, .09), (1319, .09), (0, .08), (1568, .14), (0, .42)], 2),
        "oppo": ([(784, .24), (659, .24), (523, .42), (0, .1), (659, .24), (523, .42), (0, .3)], 3),
    }
    sound_cache = {}

    def load_sound(self, kind):
        """Trả về (thông số wav, mẫu âm thanh gốc, hệ số khuếch đại). Có nhớ lại để khỏi tính lại."""
        if kind in self.sound_cache:
            return self.sound_cache[kind]
        rate, params = 22050, (1, 2, 22050, 0, "NONE", "NONE")
        if kind in self.MELODIES:
            notes, decay = self.MELODIES[kind]
            base = array("h")
            for freq, dur in notes:
                n = int(rate * dur)
                for i in range(n):
                    t = i / rate
                    env = math.exp(-t * decay) * min(1, i / 150, (n - i) / 150)
                    wave_v = math.sin(2 * math.pi * freq * t) + .3 * math.sin(4 * math.pi * freq * t)
                    base.append(int(11000 * env * wave_v) if freq else 0)
            result = (params, base, 2)
        else:
            try:
                with wave.open(kind, "rb") as f:
                    channels, width, fr, n = f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()
                    raw = f.readframes(n)
                if width != 2:
                    raise ValueError("chỉ nhận wav 16-bit")
                base = array("h")
                base.frombytes(raw)
                result = ((channels, 2, fr, 0, "NONE", "NONE"), base, 1)
            except (OSError, ValueError, EOFError, wave.Error):
                return self.load_sound("default")
        self.sound_cache[kind] = result
        return result

    def write_alarm_wav(self, path, kind=None):
        params, base, gain = self.load_sound(kind or self.config.get("alarm_sound", "default"))
        vol = self.cur_volume() * gain  # đọc lại mỗi vòng nên chỉnh âm lượng khi đang reo vẫn có tác dụng
        out = array("h", (max(-32767, min(32767, int(v * vol))) for v in base))
        with wave.open(path, "wb") as f:
            f.setparams(params)
            f.writeframes(out.tobytes())

    # ----- Phát âm thanh bằng bộ phát có sẵn của Windows (MCI): nhận mp3, wav, wma, m4a, aac, mid... -----
    def mci(self, command):
        if not WINDOWS:
            return 1, ""
        buf = ctypes.create_unicode_buffer(128)
        err = ctypes.windll.winmm.mciSendStringW(command, buf, 127, 0)
        return err, buf.value

    def mci_open(self, path, alias):
        ext = os.path.splitext(path)[1].lower()
        kind = "waveaudio" if ext == ".wav" else "sequencer" if ext in (".mid", ".midi") else "mpegvideo"
        self.mci(f"close {alias}")
        for suffix in (f" type {kind}", ""):  # thử theo định dạng, không được thì để Windows tự đoán
            if self.mci(f'open "{path}"{suffix} alias {alias}')[0] == 0:
                return True
        return False

    def can_play(self, path):
        if not WINDOWS:
            return path.lower().endswith(".wav")
        ok = self.mci_open(path, "bamgiotest")
        self.mci("close bamgiotest")
        return ok

    def mci_alarm(self, stop, end, kind=None):
        """Reo bằng file người dùng chọn. Trả về False nếu không phát được để dùng âm mặc định."""
        kind = kind or self.config.get("alarm_sound", "default")
        if kind in self.MELODIES or not self.mci_open(kind, "bamgioalarm"):
            return False
        try:
            while not stop.is_set() and time.time() < end:
                self.mci(f"setaudio bamgioalarm volume to {int(self.cur_volume() * 1000)}")
                self.mci("seek bamgioalarm to start")
                if self.mci("play bamgioalarm")[0]:
                    return False
                while not stop.is_set() and time.time() < end and self.mci("status bamgioalarm mode")[1] == "playing":
                    stop.wait(0.1)
        finally:
            self.mci("close bamgioalarm")
        return True

    preview_until, preview_alias = 0, False

    def preview_sound(self, kind, volkey="volume"):
        """Nghe thử đúng âm và âm lượng của ô đang chọn. Trả về True nếu đã phát."""
        self.stop_sound()
        if WINDOWS and kind not in self.MELODIES:
            if not self.mci_open(kind, "bamgiothu"):
                return False
            self.mci(f"setaudio bamgiothu volume to {int(self.config.get(volkey, 0.8) * 1000)}")
            self.preview_alias = True
            return self.mci("play bamgiothu from 0")[0] == 0
        try:
            import winsound
            path = os.path.join(tempfile.gettempdir(), "bam_gio_nghe_thu.wav")
            old, self.vol_override = self.vol_override, volkey
            try:
                self.write_alarm_wav(path, kind)
            finally:
                self.vol_override = old
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            self.preview_until = time.time() + len(self.load_sound(kind)[1]) / 22050
            return True
        except (ImportError, OSError, RuntimeError):
            self.root.bell()
            return False

    def preview_active(self):
        if self.preview_alias:
            return self.mci("status bamgiothu mode")[1] == "playing"
        return time.time() < self.preview_until

    def stop_sound(self):
        was, self.preview_alias, self.preview_until = self.preview_alias, False, 0
        if was:
            self.mci("stop bamgiothu")
            self.mci("close bamgiothu")
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except ImportError:
            pass

    def open_custom(self):
        if self.custom_win and self.custom_win.winfo_exists():
            self.show_center(self.custom_win, 440, self.custom_win.height)
            return
        win = self.custom_win = self.popup("Custom")
        snapshot = dict(self.config)

        def change(key, value):
            self.config[key] = value
            self.schedule()

        def label(parent, text):
            tk.Label(parent, text=text, bg=self.BG, fg=self.MUTED, font=self.font(-1)).pack(anchor="w", padx=20, pady=(10, 4))

        style = ttk.Style(win)
        style.theme_use("clam")
        style.configure("Dark.TCombobox", fieldbackground=self.CARD, background=self.CARD, foreground=self.FG,
                        arrowcolor=self.FG, bordercolor=self.CARD, lightcolor=self.CARD, darkcolor=self.CARD, padding=5)
        style.map("Dark.TCombobox", fieldbackground=[("readonly", self.CARD)], foreground=[("readonly", self.FG)])
        for opt, val in (("background", self.CARD), ("foreground", self.FG), ("selectBackground", "#334155"),
                         ("selectForeground", "#7DD3FC"), ("relief", "flat"), ("borderWidth", 0)):
            win.option_add(f"*TCombobox*Listbox.{opt}", val)  # danh sách xổ xuống của ô chọn font cùng tông

        tabs = tk.Frame(win, bg=self.BG)
        tabs.pack(fill="x", padx=16, pady=(10, 0))
        bar = tk.Frame(win, bg=self.BG)
        bar.pack(side="bottom", fill="x", padx=16, pady=14)
        pages = {"ui": tk.Frame(win, bg=self.BG), "sound": tk.Frame(win, bg=self.BG)}
        ui, snd = pages["ui"], pages["sound"]
        tab_labels = {}

        def goto(name):
            for n, page in pages.items():
                page.pack_forget()
                tab_labels[n].config(fg=self.FG if n == name else self.MUTED)
            pages[name].pack(fill="both", expand=True)
            if getattr(win, "height", 0):
                self.show_center(win, 440, win.height)

        for n, text in (("ui", "Giao diện"), ("sound", "Âm thanh")):
            b = tk.Label(tabs, text=self.tr(text), bg=self.BG, fg=self.MUTED, font=self.font(1, True), cursor="hand2", padx=10)
            b.pack(side="left")
            b.bind("<Button-1>", lambda e, n=n: goto(n))
            tab_labels[n] = b

        # ----- Tab giao diện -----
        label(ui, self.tr("Font chữ:"))
        cmb = ttk.Combobox(ui, values=sorted(set(tkfont.families())), state="readonly", style="Dark.TCombobox")
        cmb.set(self.config["font_family"])
        cmb.pack(fill="x", padx=20)
        cmb.bind("<<ComboboxSelected>>", lambda e: change("font_family", cmb.get()))

        sliders = {}
        for key, text, lo, hi, res in (
            ("font_size", "Size chữ", MIN_FONT_SIZE, MAX_FONT_SIZE, 1),
            ("bg_scale", "Phóng to nền", 1.0, 2.5, 0.05),
            ("bg_brightness", "Sáng/Tối nền", 0.15, 1.0, 0.05),
            ("frame_opacity", "Trong suốt khung (1 = trong hoàn toàn)", 0.0, 1.0, 0.05),
            ("shadow_strength", "Độ đậm bóng", 0.05, 1.0, 0.05),
        ):
            sliders[key] = self.slider(ui, self.tr(text), lo, hi, res, self.config[key],
                                       lambda v, k=key: change(k, v))

        label(ui, self.tr("Màu giao diện"))
        swatches = tk.Frame(ui, bg=self.BG)
        swatches.pack(padx=20)
        win.images = []
        for n, colors in enumerate(THEMES):
            win.images.append(self.round_image(68, 26, colors, 13))
            b = tk.Label(swatches, image=win.images[n], bg=self.BG, cursor="hand2")
            b.grid(row=n // 5, column=n % 5, padx=4, pady=4)
            b.bind("<Button-1>", lambda e, n=n: change("theme", n))

        shadow = tk.BooleanVar(value=self.config["shadow"])
        tk.Checkbutton(ui, text=self.tr("Đổ bóng"), variable=shadow, bg=self.BG, fg=self.FG, selectcolor=self.CARD,
                       activebackground=self.BG, activeforeground=self.FG, font=self.font(),
                       command=lambda: change("shadow", shadow.get())).pack(anchor="w", padx=16, pady=(8, 0))

        def set_image(path):
            self.config["bg_image_path"] = path
            self.load_bg()
            self.schedule()

        def front():
            if win.winfo_exists():
                win.deiconify()
                win.attributes("-topmost", True)
                win.lift()
                win.focus_force()
                win.after(100, lambda: win.winfo_exists() and win.attributes("-topmost", self.is_pinned))

        def choose():
            path = filedialog.askopenfilename(parent=win, filetypes=[("Ảnh", "*.png *.jpg *.jpeg *.bmp *.webp")])
            if path:
                set_image(path)
            win.after(150, front)

        # ----- Tab âm thanh: 4 ô dùng chung thư viện, chỉ có hiệu lực khi bấm Lưu & Đóng -----
        slots = (("alarm_sound", "Âm báo thức", "volume"), ("cd_alarm_sound", "Âm đếm ngược", "cd_volume"),
                 ("pomo_focus_sound", "Âm Pomodoro: vào tập trung", "pomo_volume"),
                 ("pomo_break_sound", "Âm Pomodoro: vào nghỉ", "pomo_volume"))
        chosen = {slot: self.config.get(slot, "default") for slot, _, _ in slots}
        custom = list(self.config.get("custom_sounds", []))
        keys = lambda: [*self.SOUNDS, *custom]
        names = lambda k: self.tr(self.SOUNDS[k]) if k in self.SOUNDS else "♪ " + os.path.basename(k)
        fields, buttons, state = {}, {}, {"on": None, "open": None}
        lst = tk.Frame(snd, bg=self.CARD, highlightthickness=1, highlightbackground="#334155")

        def fit(text, px):
            f = self.fnt_obj(self.font())
            if f.measure(text) <= px:
                return text
            while text and f.measure(text + "...") > px:
                text = text[:-1]
            return text.rstrip() + "..."

        def show_names():
            for slot, (_, current) in fields.items():
                current.config(text=fit(names(chosen[slot] if chosen[slot] in keys() else "default"), 220))

        def close_list():
            lst.place_forget()
            state["open"] = None

        def set_labels():
            for slot, btn in buttons.items():
                btn.itemconfig(btn.find_all()[1], text="⏹" if state["on"] == slot else "▶")

        def stop_preview():
            self.stop_sound()
            state["on"] = None
            set_labels()

        def watch(slot):
            if win.winfo_exists() and state["on"] == slot:
                if self.preview_active():
                    win.after(250, lambda: watch(slot))
                else:
                    stop_preview()

        def toggle(slot, volkey):
            close_list()
            playing = state["on"]
            stop_preview()
            kind = chosen[slot] if chosen[slot] in keys() else "default"
            if playing != slot and self.preview_sound(kind, volkey):
                state["on"] = slot
                set_labels()
                win.after(300, lambda: watch(slot))

        def pick(slot, k):
            chosen[slot] = k
            show_names()
            close_list()
            stop_preview()

        def remove(slot, k):
            custom.remove(k)
            for s in chosen:
                if chosen[s] == k:
                    chosen[s] = "default"
            show_names()
            open_list(slot)

        def open_list(slot):
            for w in lst.winfo_children():
                w.destroy()
            for k in keys():
                item = tk.Frame(lst, bg=self.CARD)
                item.pack(fill="x")
                lab = tk.Label(item, text=fit(names(k), 200), bg=self.CARD, anchor="w", font=self.font(),
                               cursor="hand2", fg="#7DD3FC" if k == chosen[slot] else self.FG)
                lab.pack(side="left", fill="x", expand=True, padx=12, pady=4)
                lab.bind("<Button-1>", lambda e, k=k: pick(slot, k))
                if k not in self.SOUNDS:
                    x = tk.Label(item, text="✕", bg=self.CARD, fg=self.MUTED, font=self.font(), cursor="hand2")
                    x.pack(side="right", padx=12)
                    x.bind("<Button-1>", lambda e, k=k: remove(slot, k))
            state["open"] = slot
            lst.place(in_=fields[slot][0], x=0, rely=1.0, y=4, relwidth=1.0)
            lst.lift()

        def switch(slot):
            close_list() if state["open"] == slot else open_list(slot)

        def add(slot):
            close_list()
            path = filedialog.askopenfilename(parent=win, filetypes=[("MP3", "*.mp3")])
            if path and not (path.lower().endswith(".mp3") and self.can_play(path)):
                hint.config(text=self.tr("Windows chưa phát được định dạng này"), fg="#F87171")
            elif path:
                hint.config(text=self.tr("Chỉ hỗ trợ file .mp3"), fg=self.MUTED)
                if path not in custom:
                    custom.append(path)
                chosen[slot] = path
                show_names()
            win.after(150, front)

        for slot, text, volkey in slots:
            label(snd, self.tr(text))
            row = tk.Frame(snd, bg=self.BG)
            row.pack(fill="x", padx=20)
            buttons[slot] = self.pill_button(row, "▶", lambda s=slot, v=volkey: toggle(s, v))
            buttons[slot].pack(side="right", padx=(8, 0))
            self.pill_button(row, "+", lambda s=slot: add(s)).pack(side="right", padx=(8, 0))
            field = tk.Frame(row, bg=self.CARD, height=34, cursor="hand2")
            field.pack(side="left", fill="x", expand=True)
            field.pack_propagate(False)
            current = tk.Label(field, bg=self.CARD, fg=self.FG, anchor="w", font=self.font(), cursor="hand2")
            current.pack(side="left", fill="both", expand=True, padx=(12, 0))
            arrow = tk.Label(field, text="▾", bg=self.CARD, fg=self.MUTED, font=self.font(1), cursor="hand2")
            arrow.pack(side="right", padx=10)
            fields[slot] = (field, current)
            for part in (field, current, arrow):
                part.bind("<Button-1>", lambda e, s=slot: switch(s))
        hint = tk.Label(snd, text=self.tr("Chỉ hỗ trợ file .mp3"), bg=self.BG, fg=self.MUTED, font=self.font(-2))
        hint.pack(anchor="w", padx=22, pady=(10, 0))
        show_names()

        def reset():
            keep = {k: self.config[k] for k in ("lang", "zone", "custom_sounds", *chosen)}
            self.config = {**DEFAULTS, "ver": 2, **keep}
            cmb.set(DEFAULTS["font_family"])
            for key, draw in sliders.items():
                draw(DEFAULTS[key])
            shadow.set(False)
            for slot in chosen:
                chosen[slot] = "default"
            show_names()
            set_image("")

        def save():
            self.stop_sound()
            for slot in chosen:
                self.config[slot] = chosen[slot] if chosen[slot] in keys() else "default"
            self.config["custom_sounds"] = list(custom)
            self.save_config()
            win.destroy()

        def cancel():
            self.stop_sound()
            keep = {k: self.config[k] for k in ("lang", "volume", "zone")}
            self.config = {**snapshot, **keep}
            self.load_bg()
            win.destroy()
            self.schedule()

        self.cancel_custom = win.close = cancel
        win.protocol("WM_DELETE_WINDOW", cancel)
        tools = tk.Frame(ui, bg=self.BG)
        tools.pack(fill="x", padx=16, pady=(10, 0))
        for text, cmd in (("Chọn ảnh", choose), ("Xóa ảnh", lambda: set_image("")), ("Mặc định", reset)):
            self.pill_button(tools, self.tr(text), cmd).pack(side="left", padx=4)
        self.pill_button(bar, self.tr("Lưu & Đóng"), save, THEMES[self.config["theme"]]).pack(side="right")
        self.pill_button(bar, self.tr("Hủy"), cancel).pack(side="right", padx=8)

        heights = []  # hai tab cao bằng nhau để cửa sổ không nhảy khi đổi tab
        for n in pages:
            goto(n)
            win.update_idletasks()
            heights.append(win.winfo_reqheight())
        win.height = max(heights)
        goto("ui")
        self.show_center(win, 440, win.height)

    def history_lines(self, name):
        """Lịch sử 30 ngày gần nhất: danh sách (kiểu dòng, chữ). Dấu \t dùng để dóng cột."""
        out, none = [], "--:--"

        def day_text(iso):
            return f"{dt_date.fromisoformat(iso):%d/%m/%Y}"

        def cols(tag, *values):
            out.append((tag, "\t" + "\t".join(values)))

        def head(tag, *names):
            cols(tag, *(c if c == "STT" else self.tr(c) for c in names))

        def back(end, seconds):  # giờ bắt đầu suy ra từ giờ kết thúc
            return f"{datetime.strptime(end, '%H:%M') - timedelta(seconds=seconds):%H:%M}"

        line = ("sep", "─" * 36)
        if name == "acc":
            for d in self.sorted_dates():
                info = self.data[d]
                head("ac", "STT", "Bắt đầu", "Kết thúc", "Thời lượng")
                for n, log in enumerate(info["logs"], 1):
                    cols("al", str(n), log["start"], log["stop"], fmt(log["duration"]))
                out.append(("ah", f"{date_of(d)}  ·  {fmt(info['total_seconds'])} {self.tr('tổng')}"
                                  f"  ·  {len(info['logs'])} {self.tr('lần')}"))
                out.append(("m", "  " + self.tz_text(info)))
                if info.get("note"):
                    out.append(("m", "  " + " ".join(info["note"].split())))
                out.append(line)
        elif name == "sw":
            last = None
            for item, n, stop in self.lap_numbers():
                try:
                    stamp = item[1].split(", ", 1)[1].split(" ")
                    day = day_text(item[2]) if len(item) > 2 else stamp[-1]
                    begin = item[3] if len(item) > 3 else None
                    if not begin:
                        h, m, s = item[0].split(":")
                        begin = back(stamp[0], int(h) * 3600 + int(m) * 60 + float(s))
                except (IndexError, ValueError):
                    continue
                if day != last:
                    out.append(("h", day))
                    head("sc", "STT", "Thời lượng", "Bắt đầu", "Kết thúc")
                    last = day
                elif stop:
                    out.append(line)
                cols("s", f"{self.tr('Vòng')} {n}", item[0], begin, stamp[0])
        elif name == "alarm":
            logs = {e.get("ring"): e for e in self.alarm_log}
            last = None
            for item in self.rung:
                clock, _, day = item.partition(" ")
                if day != last:
                    out.append(("h", day))
                    head("c", "Bắt đầu", "Đã reo")
                    last = day
                cols("t", logs.get(item, {}).get("start") or none, clock)
        elif name == "pomo":
            for iso in sorted({e["d"] for e in self.pomo_log}, reverse=True):
                logs = [e for e in self.pomo_log if e["d"] == iso]
                focus = sum(e.get("m", 0) for e in logs if e["k"] == "focus")
                out.append(("h", f"{day_text(iso)}  ·  {self.tr('Tập trung')}: {fmt(focus * 60)}"))
                head("pc", "Thời lượng", "Bắt đầu", "Kết thúc", "Trạng thái")
                for i, e in enumerate(reversed(logs)):
                    seconds = e.get("sec", e.get("m", 0) * 60)
                    if i and e.get("end"):  # mỗi lần dùng cách nhau một đường kẻ
                        out.append(line)
                    status = "Kết thúc" if e.get("end") else "Tập trung" if e["k"] == "focus" else "Nghỉ"
                    cols("p", fmt(seconds), e.get("b") or back(e["t"], seconds), e["t"], self.tr(status))
        else:  # đếm ngược
            last = None
            for e in reversed(self.cd_log):
                if e["d"] != last:
                    out.append(("h", day_text(e["d"])))
                    head("c", "Thời lượng", "Bắt đầu", "Kết thúc")
                    last = e["d"]
                cols("t", fmt(e["s"]), e.get("b") or back(e["t"], e["s"]), e["t"])
        return out or [("m", self.tr("Chưa có dữ liệu"))]

    def stats_history(self, parent):
        """Cột bên phải cửa sổ Thống kê: lịch sử đầy đủ của các tính năng, mỗi tính năng một tab."""
        box = tk.Frame(parent, bg=self.BG)
        box.pack(side="left", fill="both", expand=True, padx=(10, 20), pady=(14, 18))
        tabs = tk.Frame(box, bg=self.BG)
        tabs.pack(fill="x")
        txt = tk.Text(box, width=44, height=1, wrap="none", bg=self.CARD, fg=self.FG, relief="flat", padx=14, pady=10,
                      font=self.font(-1), cursor="arrow", highlightthickness=0, bd=0)
        txt.pack(fill="both", expand=True, pady=(8, 0))
        txt.tag_configure("h", foreground=self.accent(), font=self.font(-1, True), spacing1=10)
        txt.tag_configure("m", foreground=self.MUTED)
        txt.tag_configure("sep", foreground="#64748B", spacing1=2, spacing3=2)
        normal, bold = self.fnt_obj(self.font(-1)), self.fnt_obj(self.font(-1, True))
        u = normal.measure("0")
        col1 = bold.measure("00/00/0000") + 3 * u
        col2 = col1 + bold.measure(f"00:00:00 {self.tr('tổng')}") + 3 * u
        txt.tag_configure("ah", foreground=self.accent(), font=self.font(-1, True), spacing1=10, tabs=(col1, col2))
        txt.tag_configure("al", tabs=(2 * u, 6 * u, 6 * u + normal.measure("00:00:00 – 00:00:00") + 4 * u))
        for tag in ("sw", "t", "c"):
            txt.tag_configure(tag, tabs=(2 * u, 16 * u, 30 * u))
        txt.tag_configure("c", foreground=self.MUTED)
        for tag in ("p", "pc"):
            txt.tag_configure(tag, tabs=(u, 10 * u, 20 * u, 32 * u))
        txt.tag_configure("pc", foreground=self.MUTED)
        for tags, stops in ((("ac", "al"), (1, 8, 20, 32)), (("sc", "s"), (1, 10, 23, 33)),
                            (("pc", "p"), (1, 12, 22, 32))):
            for tag in tags:
                txt.tag_configure(tag, tabs=tuple(v * u for v in stops))
        for tag in ("ac", "sc"):
            txt.tag_configure(tag, foreground=self.MUTED, spacing1=6)
        txt.tag_configure("ah", spacing1=4, tabs=())
        labels = {}

        def show(name):
            for k, lab in labels.items():
                lab.config(fg=self.FG if k == name else self.MUTED)
            txt.config(state="normal")
            txt.delete("1.0", "end")
            for kind, line in self.history_lines(name):
                txt.insert("end", line + "\n", kind)
            txt.config(state="disabled")

        for key, text in (("acc", "Tích lũy"), ("sw", "Bấm giờ"), ("alarm", "Báo thức"), ("pomo", "Pomodoro"), ("cd", "Đếm ngược")):
            b = tk.Label(tabs, text=self.tr(text) if text in TEXTS else text, bg=self.BG, fg=self.MUTED,
                         font=self.font(0, True), cursor="hand2", padx=8)
            b.pack(side="left")
            b.bind("<Button-1>", lambda e, k=key: show(k))
            labels[key] = b
        show("acc")

    def open_stats(self):
        old = getattr(self, "stats_win", None)
        if old and old.winfo_exists():
            old.destroy()  # mở lại thì dựng mới để số liệu luôn cập nhật
        win = self.stats_win = self.popup(self.tr("Thống kê"))
        W, H, L, R, T, B, S = 720, 250, 46, 708, 12, 218, 2
        today_d = datetime.now().date()
        days = [today_d - timedelta(days=29 - i) for i in range(30)]
        hours = dict.fromkeys(days, 0.0)
        for key, info in self.data.items():
            d = parse_date(key)
            if d in hours:
                hours[d] += info.get("total_seconds", 0) / 3600
        step = (R - L) / 29
        pts = [(L + i * step, B - min(hours[d], 24) / 24 * (B - T)) for i, d in enumerate(days)]

        # Biểu đồ vùng: trục dọc 0-24 giờ, trục ngang 30 ngày gần nhất
        img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        for hr in (0, 6, 12, 18, 24):
            gy = (B - hr / 24 * (B - T)) * S
            ImageDraw.Draw(img).line((L * S, gy, R * S, gy), fill=(255, 255, 255, 45), width=S)
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).polygon([(L * S, B * S)] + [(px * S, py * S) for px, py in pts] + [(R * S, B * S)], fill=255)
        fade = Image.linear_gradient("L").rotate(180).resize(img.size).point(lambda v: 30 + v * 150 // 255)
        fill = self.gradient(THEMES[self.config["theme"]], img.size).convert("RGBA")
        fill.putalpha(ImageChops.multiply(mask, fade))
        img = Image.alpha_composite(img, fill)
        dr = ImageDraw.Draw(img)
        dr.line([(px * S, py * S) for px, py in pts], fill=(255, 255, 255, 235), width=3 * S, joint="curve")
        for (px, py), d in zip(pts, days):
            if hours[d] > 0:
                dr.ellipse((px * S - 4 * S, py * S - 4 * S, px * S + 4 * S, py * S + 4 * S), fill=(255, 255, 255, 255))
        chart = ImageTk.PhotoImage(img.resize((W, H), Image.Resampling.LANCZOS))

        # Biểu đồ tròn: tỷ lệ % giữa số ngày điểm danh và streak
        count, done = self.checkin_streak()
        streak = self.compute_streak()[1]
        total = count + streak
        P, k = 190, 3
        pie = Image.new("RGBA", (P * k, P * k), (0, 0, 0, 0))
        box = (6 * k, 6 * k, (P - 6) * k, (P - 6) * k)
        slices = [(count, (52, 211, 153, 255)), (streak, (251, 146, 60, 255))]
        pd = ImageDraw.Draw(pie)
        if not total:
            pd.ellipse(box, fill=(100, 116, 139, 120))
        else:
            ang = -90.0
            for v, col in slices:
                if v:
                    end = ang + 360 * v / total
                    pd.ellipse(box, fill=col) if v == total else pd.pieslice(box, ang, end, fill=col)
                    ang = end
        pie_img = ImageTk.PhotoImage(pie.resize((P, P), Image.Resampling.LANCZOS))

        body = tk.Frame(win, bg=self.BG)
        body.pack(fill="both", expand=True)
        c = tk.Canvas(body, width=740, height=510, bg=self.BG, highlightthickness=0)
        c.pack(side="left", padx=(20, 10), pady=(14, 18))
        self.stats_history(body)  # lịch sử đầy đủ của các tính năng còn lại nằm bên phải biểu đồ
        c.images = (chart, pie_img)
        c.create_text(10, 12, text=self.tr("Thời gian học 30 ngày gần nhất"), anchor="w", fill=self.accent(), font=self.font(0, True))
        c.create_image(10, 34, image=chart, anchor="nw")
        for hr in (0, 6, 12, 18, 24):
            c.create_text(10 + L - 8, 34 + B - hr / 24 * (B - T), text=f"{hr}h", anchor="e", fill=self.MUTED, font=self.font(-2))
        for i in [*range(0, 30, 5), 29]:
            c.create_text(10 + pts[i][0], 34 + B + 8, text=days[i].strftime("%d/%m"), anchor="n", fill=self.MUTED, font=self.font(-2))

        top = 34 + H + 24
        c.create_image(10, top, image=pie_img, anchor="nw")
        pcts = [round(100 * v / total) if total else 0 for v, _ in slices]
        if total:
            pcts[1] = 100 - pcts[0]
            ang = -90.0
            for (v, _), pct in zip(slices, pcts):
                if v:
                    mid = math.radians(ang + 180 * v / total)
                    ang += 360 * v / total
                    if pct >= 8:
                        c.create_text(10 + P / 2 + 0.58 * (P / 2 - 6) * math.cos(mid), top + P / 2 + 0.58 * (P / 2 - 6) * math.sin(mid),
                                      text=f"{pct}%", fill="#0F172A", font=self.font(1, True))
        rows = (("#34D399", self.tr("Điểm danh"), count, pcts[0]), ("#FB923C", self.tr("Streak"), streak, pcts[1]))
        for n, (color, name, value, pct) in enumerate(rows):
            ry = top + 34 + n * 38
            c.create_oval(250, ry - 7, 264, ry + 7, fill=color, width=0)
            c.create_text(276, ry, anchor="w", fill=self.FG, font=self.font(0, True),
                          text=f"{name}: {value} {self.tr('ngày')} ({pct}%)")
        if not total:
            note = self.tr("Chưa có dữ liệu")
        elif streak > count:
            note = self.tr("Streak cao hơn điểm danh: bạn có học nhưng quên điểm danh.")
        elif count > streak:
            note = self.tr("Điểm danh cao hơn streak: bạn có vào lớp nhưng chưa học bài.")
        else:
            note = self.tr("Điểm danh và streak bằng nhau: bạn vào lớp và học đều.")
        c.create_text(250, top + 120, anchor="nw", fill=self.MUTED, font=self.font(-1), text=note, width=460)
        win.update_idletasks()
        win.height = win.winfo_reqheight()
        self.show_center(win, 1360, win.height)

    def save_config(self):
        try:
            write_json(CUSTOM_FILE, self.config)
        except OSError:
            pass

    def on_closing(self):
        if WINDOWS:
            ctypes.windll.winmm.timeEndPeriod(1)
        self.stop_timer()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = TimeTrackerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()