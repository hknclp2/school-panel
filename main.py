import sys
import os
import json
import datetime as _dt
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QTimer
from datetime import datetime, time, timedelta

def get_today_iso() -> str:
    """Bugünün tarihini YYYY-MM-DD formatında döndürür."""
    return _dt.date.today().isoformat()


def load_menu(json_path="veritabani/yemek.json") -> str:
    """Yemek listesini bugüne göre döndürür."""
    today = get_today_iso()

    if not os.path.exists(json_path):
        return "Yemek listesi bulunamadı."

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("JSON okunamadı:", e)
        return "Yemek listesi okunamadı."

    # Eğer JSON liste formatındaysa
    if isinstance(data, list):
        for item in data:
            if item.get("date") == today:
                menu_today = item.get("menu", [])
                if isinstance(menu_today, list):
                    return " - " + "\n - ".join(menu_today)
                return str(menu_today)
        return f"{today} için yemek menüsü yok."

    # Eğer JSON sözlük formatındaysa
    elif isinstance(data, dict):
        menu_today = data.get(today)
        if not menu_today:
            return f"{today} için yemek menüsü yok."
        if isinstance(menu_today, list):
            return " - " + "\n - ".join(menu_today)
        return str(menu_today)

    else:
        return "Geçersiz yemek veri formatı."


def load_birthdays(json_path="veritabani/dogumgunu.json") -> str:
    """Bugün doğum günü olan öğrencileri döndürür."""
    today = _dt.date.today()
    today_str = today.strftime("%m-%d")  # sadece ay-gün kısmı

    if not os.path.exists(json_path):
        return "Doğum günü listesi bulunamadı."

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("JSON okunamadı:", e)
        return "Doğum günü listesi okunamadı."

    birthdays_today = []
    for student in data:
        dogum = student.get("dogum_tarihi", "")
        try:
            dogum_date = _dt.datetime.strptime(dogum, "%Y-%m-%d").date()
            if dogum_date.month == today.month and dogum_date.day == today.day:
                isim = student.get("isim", "İsimsiz")
                sinif = student.get("sinif", "")
                birthdays_today.append(f"{isim} ({sinif})")
        except:
            continue

    if birthdays_today:
        return "\n".join(birthdays_today)
    else:
        return "Bugün doğum günü olan öğrenci yok."
    
def load_today_teachers(json_path="veritabani/nobetci.json") -> list:
    """Bugünün nöbetçi öğretmenlerini döndürür."""
    today = _dt.date.today().isoformat()  # YYYY-MM-DD

    if not os.path.exists(json_path):
        return ["Nöbetçi öğretmen listesi bulunamadı."]

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("JSON okunamadı:", e)
        return ["Nöbetçi öğretmen listesi okunamadı."]

    teachers_today = []
    for entry in data:
        if entry.get("tarih") == today:
            for nobet in entry.get("nobetler", []):
                yer = nobet.get("yer", "")
                ogretmen = nobet.get("ogretmen", "")
                teachers_today.append(f"{yer}: {ogretmen}")

    if not teachers_today:
        return ["Bugün için nöbetçi öğretmen yok."]

    return teachers_today


class LogoLabel(QLabel):
    """Logo gösterimi için QLabel alt sınıfı; yeniden boyutlandırmada pixmap ölçekler."""

    def __init__(self, img_path=None, parent=None, scale_factor=1.3):
        super().__init__(parent)
        self.img_path = img_path
        self.pixmap_orig = None
        self.scale_factor = scale_factor
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if img_path and os.path.exists(img_path):
            pix = QPixmap(img_path)
            if not pix.isNull():
                self.pixmap_orig = pix
            else:
                self.setText("LOGO")
        else:
            self.setText("LOGO")

        self.setStyleSheet("background: transparent; color: black;")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.pixmap_orig:
            h = int(self.height() * self.scale_factor)
            w = int(self.width() * self.scale_factor)
            scaled = self.pixmap_orig.scaled(
                w,
                h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.setPixmap(scaled)


class PhotoSlideshow(QWidget):
    def __init__(self, folder, interval=5000):
        super().__init__()
        self.folder = folder
        self.interval = interval

        if not os.path.exists(folder):
            os.makedirs(folder)

        self.photos = [
            os.path.join(folder, f)
            for f in os.listdir(folder)
            if f.lower().endswith((".png", ".jpg", ".jpeg"))
        ]
        self.index = 0

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setScaledContents(False)
        self.label.setStyleSheet("border-radius: 20px;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_photo)

        if self.photos:
            self.show_photo(0)
            self.timer.start(self.interval)
        else:
            self.label.setText("Fotoğraf bulunamadı")
            self.label.setFont(QFont("Arial", 16))
            self.label.setStyleSheet("color: black;")

    def show_photo(self, i):
        pixmap = QPixmap(self.photos[i])
        if not pixmap.isNull():
            scaled = pixmap.scaled(
                self.label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.label.setPixmap(scaled)

    def next_photo(self):
        if not self.photos:
            return
        self.index = (self.index + 1) % len(self.photos)
        self.show_photo(self.index)

    def resizeEvent(self, event):
        if self.photos:
            self.show_photo(self.index)
        super().resizeEvent(event)


class SchoolDashboard(QWidget):

    def __init__(self):

        super().__init__()
        self.setWindowTitle("Okul Bilgi Ekranı")
        self.setMinimumSize(1024, 768)
        self.showMaximized()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ===== ÜST BANT =====
        top_frame = QFrame()
        top_frame.setObjectName("top_frame")
        top_frame.setFixedHeight(90)
        top_layout = QHBoxLayout(top_frame)
        top_layout.setContentsMargins(20, 8, 20, 8)
        top_layout.setSpacing(10)

        big_font = QFont("Arial", 28, QFont.Weight.Bold)

        lbl_left = QLabel("ŞÖHAL")
        lbl_left.setFont(big_font)
        lbl_left.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        lbl_left.setStyleSheet("background: transparent; color: #ffdd55;")

        lbl_center = LogoLabel("logo.png", scale_factor=1.8)

        lbl_right = QLabel("HalisTech")
        lbl_right.setFont(big_font)
        lbl_right.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        lbl_right.setStyleSheet("background: transparent; color: #ffdd55;")

        top_layout.addWidget(lbl_left, 2)
        top_layout.addWidget(lbl_center, 3)
        top_layout.addWidget(lbl_right, 2)

        main_layout.addWidget(top_frame)

        # ===== ORTA KISIM ===================================================
        middle_layout = QHBoxLayout()
        middle_layout.setContentsMargins(12, 12, 12, 12)
        middle_layout.setSpacing(12)

        # Sol panel (slayt gösterisi ve yemek menüsü)
        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)

        self.slideshow_widget = PhotoSlideshow("photos", interval=5000)
        left_panel.addWidget(self.slideshow_widget, stretch=3)

        # --- Yemek Menüsü ---
        frame_menu = QFrame()
        frame_menu.setFrameShape(QFrame.Shape.NoFrame)
        frame_menu.setObjectName("food_menu_frame")
        menu_layout = QVBoxLayout(frame_menu)
        menu_layout.setContentsMargins(0, 0, 0, 0)

        lbl_menu = QLabel("YEMEK MENÜSÜ")
        lbl_menu.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_menu.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        lbl_menu.setStyleSheet(
            """
            background-color: #A2009F80;
            color: white;
            padding: 6px;
            border-top-left-radius: 10px;
            border-top-right-radius: 10px;
        """
        )

        menu_text = load_menu("veritabani/yemek.json")
        menu_content = QLabel(menu_text)
        menu_content.setFont(QFont("Arial", 14))
        menu_content.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )
        menu_content.setWordWrap(True)
        menu_content.setStyleSheet("color: black; padding: 10px;")

        menu_layout.addWidget(lbl_menu)
        menu_layout.addWidget(menu_content)
        
        # --- Afiyet olsun yazısı ---
        afiyet_label = QLabel("Afiyet olsun!")
        afiyet_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        afiyet_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        afiyet_label.setStyleSheet("color: #B22222; padding: 6px;")
        menu_layout.addWidget(afiyet_label)

        frame_menu.setStyleSheet(
            """
            QFrame#food_menu_frame { 
                border-radius: 10px; 
                background-color: #f0f0f0; 
                border: 1px solid #d0d0d0;
            }
        """
        )

        left_panel.addWidget(frame_menu, stretch=1)

        middle_layout.addLayout(left_panel, stretch=3)

        # ===== SAĞ PANEL ======================================================
        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)

        # --- Nöbetçi Öğretmenler ---
        teachers_frame = QFrame()
        teachers_frame.setFrameShape(QFrame.Shape.NoFrame)
        teachers_frame.setObjectName("teachers_frame")
        teachers_layout = QVBoxLayout(teachers_frame)
        teachers_layout.setContentsMargins(0, 0, 0, 0)

        tlabel = QLabel("NÖBETÇİ ÖĞRETMENLER")
        tlabel.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        tlabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tlabel.setStyleSheet(
            """
            background-color: #003366;
            color: white;
            padding: 6px;
            border-radius: 10px;
        """
        )
        teachers_layout.addWidget(tlabel)

        teachers_list = load_today_teachers("veritabani/nobetci.json")

        teachers_list_widget = QWidget()
        teachers_list_layout = QVBoxLayout(teachers_list_widget)
        teachers_list_layout.setContentsMargins(10, 10, 10, 10)
        teachers_list_layout.setSpacing(8)

        for t in teachers_list:
            label = QLabel(t)
            label.setFont(QFont("Arial", 14))
            label.setStyleSheet("color: black;")
            teachers_list_layout.addWidget(label)

        teachers_layout.addWidget(teachers_list_widget)

        teachers_list_widget.setStyleSheet(
            """
            QWidget {
                background-color: #f0f0f0;
                border-radius: 10px;
            }
            """
        )
        right_panel.addWidget(teachers_frame)

        # --- Belirli Gün ve Haftalar ---
        days_frame = QFrame()
        days_frame.setFrameShape(QFrame.Shape.NoFrame)
        days_frame.setObjectName("days_frame")
        days_layout = QVBoxLayout(days_frame)
        days_layout.setContentsMargins(0, 0, 0, 0)

        dlabel = QLabel("BELİRLİ GÜN VE HAFTALAR")
        dlabel.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        dlabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dlabel.setStyleSheet(
            """
            background-color: #228B22;
            color: white;
            padding: 6px;
            border-radius: 8px;
        """
        )
        days_layout.addWidget(dlabel)

        # --- Bugünün önemli gün ve haftalarını yükleyen fonksiyon ---
        def load_today_important_days(json_path="veritabani/onemligun.json") -> str:
            today = _dt.date.today().isoformat()  # YYYY-MM-DD

            if not os.path.exists(json_path):
                return "Önemli günler listesi bulunamadı."

            try:
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                print("JSON okunamadı:", e)
                return "Önemli günler listesi okunamadı."

            items = data.get("önemli_günler_ve_haftalar", [])
            lines = []
            for entry in items:
                if entry.get("tarih") == today:
                    ad = entry.get("ad", "")
                    hafta = entry.get("hafta", "")
                    line = f"<span style='color:red'>{today}</span>: <span style='color:black'>{ad} ({hafta})</span>"
                    lines.append(line)

            if not lines:
                return "Bugün için önemli gün veya hafta yok."

            return "<br>".join(lines)

        # QLabel oluştur ve metni ata
        dcontent = QLabel()
        dcontent.setText(load_today_important_days("veritabani/onemligun.json"))
        dcontent.setFont(QFont("Arial", 11))
        dcontent.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        dcontent.setWordWrap(True)
        dcontent.setTextFormat(Qt.TextFormat.RichText)  # HTML renkleri için
        dcontent.setStyleSheet("padding: 8px; background: transparent;")
        days_layout.addWidget(dcontent)

        days_frame.setStyleSheet(
            "QFrame#days_frame { border-radius: 10px; background-color: #f0f0f0; }"
        )

        right_panel.addWidget(days_frame)


        # --- Doğum Günü ---
        birthday_frame = QFrame()
        birthday_frame.setFrameShape(QFrame.Shape.NoFrame)
        birthday_frame.setObjectName("birthday_frame")
        birthday_layout = QVBoxLayout(birthday_frame)
        birthday_layout.setContentsMargins(0, 0, 0, 0)

        b_label = QLabel("DOĞUM GÜNÜN KUTLU OLSUN!")
        b_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        b_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        b_label.setStyleSheet(
            """
            background-color: #6A0DAD;
            color: white;
            padding: 6px;
            border-radius: 8px;
        """
        )
        birthday_layout.addWidget(b_label)

        b_content = QLabel(load_birthdays("veritabani/dogumgunu.json"))
        b_content.setFont(QFont("Arial", 11))
        b_content.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        b_content.setWordWrap(True)
        b_content.setStyleSheet("color: black; padding: 8px; background: transparent;")
        birthday_layout.addWidget(b_content)

        birthday_frame.setStyleSheet(
            "QFrame#birthday_frame { border-radius: 10px; background-color: #f0f0f0; }"
        )

        right_panel.addWidget(birthday_frame)

       # --- YKS Sayaç ---
        self.yks_frame = QFrame()
        self.yks_frame.setFrameShape(QFrame.Shape.NoFrame)
        self.yks_frame.setObjectName("yks_frame")
        yks_layout = QVBoxLayout(self.yks_frame)
        yks_layout.setContentsMargins(0, 0, 0, 0)

        # Başlık
        y_label = QLabel("YKS SAYACI")
        y_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        y_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        y_label.setStyleSheet("""
            background-color: #1E90FF;
            color: white;
            padding: 6px;
            border-radius: 8px;
        """)
        yks_layout.addWidget(y_label)

        # Sayaç QLabel
        self.y_content = QLabel()
        self.y_content.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.y_content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.y_content.setWordWrap(True)
        self.y_content.setStyleSheet("color: black; padding: 8px; background: transparent;")
        yks_layout.addWidget(self.y_content)

        # Frame stili
        self.yks_frame.setStyleSheet(
            "QFrame#yks_frame { border-radius: 10px; background-color: #f0f0f0; }"
        )
        right_panel.addWidget(self.yks_frame)

        # ===== Geri sayım timer =====
        self.yks_month = 6
        self.yks_day = 22
        self.yks_hour = 9
        self.yks_minute = 0

        def get_next_yks_datetime():
            now = _dt.datetime.now()
            yks_this_year = _dt.datetime(now.year, self.yks_month, self.yks_day, self.yks_hour, self.yks_minute)
            if yks_this_year > now:
                return yks_this_year
            else:
                return _dt.datetime(now.year + 1, self.yks_month, self.yks_day, self.yks_hour, self.yks_minute)

        self.yks_datetime = get_next_yks_datetime()

        def update_yks_timer():
            now = _dt.datetime.now()
            diff = self.yks_datetime - now
            if diff.total_seconds() < 0:
                self.yks_datetime = get_next_yks_datetime()
                diff = self.yks_datetime - now

            total_seconds = int(diff.total_seconds())
            days, remainder = divmod(total_seconds, 86400)
            hours, remainder = divmod(remainder, 3600)
            minutes, seconds = divmod(remainder, 60)
            teks = f"YKS'ye {days} gün, {hours} saat, {minutes} dakika, {seconds} saniye kaldı"
            self.y_content.setText(teks)

        self.yks_timer = QTimer()
        self.yks_timer.timeout.connect(update_yks_timer)
        self.yks_timer.start(1000)
        update_yks_timer()


        # --- Ders / Teneffüs ---
        lesson_frame = QFrame()
        lesson_frame.setFrameShape(QFrame.Shape.NoFrame)
        lesson_frame.setObjectName("lesson_frame")
        lesson_layout = QVBoxLayout(lesson_frame)
        lesson_layout.setContentsMargins(0, 0, 0, 0)

        l_label = QLabel("ZİLE NE KADAR KALDI?")
        l_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        l_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_label.setStyleSheet(
            """
            background-color: #B22222;
            color: white;
            padding: 6px;
            border-radius: 8px;
        """
        )
        lesson_layout.addWidget(l_label)

        # Ders ve teneffüs saatleri
        self.schedule = [
            (time(9,0), time(9,40)),    # 1. Ders
            (time(9,40), time(9,50)),   # 1. Teneffüs
            (time(9,50), time(10,30)),  # 2. Ders
            (time(10,30), time(10,40)), # 2. Teneffüs
            (time(10,40), time(11,20)), # 3. Ders
            (time(11,20), time(11,30)), # 3. Teneffüs
            (time(11,30), time(12,10)), # 4. Ders
            (time(12,10), time(13,0)),  # Öğle arası
            (time(13,0), time(13,40)),  # 5. Ders
            (time(13,40), time(13,50)), # 5. Teneffüs
            (time(13,50), time(14,30)), # 6. Ders
            (time(14,30), time(14,40)), # 6. Teneffüs
            (time(14,40), time(15,20)), # 7. Ders
            (time(15,20), time(15,30)), # 7. Teneffüs
            (time(15,30), time(16,10)), # 8. Ders
        ]

        # QLabel oluştur
        self.lesson_label = QLabel()
        self.lesson_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.lesson_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lesson_label.setWordWrap(True)
        self.lesson_label.setStyleSheet("color: black; padding: 8px; background: transparent;")
        lesson_layout.addWidget(self.lesson_label)

        # Fonksiyon
        def update_lesson_timer():
            now = datetime.now().time()
            msg = "Şu an ders yok"
            
            for i, (start, end) in enumerate(self.schedule):
                if start <= now <= end:
                    remaining = datetime.combine(datetime.today(), end) - datetime.combine(datetime.today(), now)
                    mins = int(remaining.total_seconds() // 60)
                    if i % 2 == 0:
                        # Ders
                        ders_no = i//2 + 1
                        msg = f"{ders_no}. ders, teneffüse {mins} dakika kaldı"
                    else:
                        # Teneffüs
                        if i == 7:  # Öğle arası indeksi schedule listende 7
                            msg = f"Öğle arası bitimine {mins} dakika kaldı"
                        else:
                            msg = f"Teneffüsün bitimine {mins} dakika kaldı"
                    break
            
            self.lesson_label.setText(msg)

        # Timer
        lesson_timer = QTimer()
        lesson_timer.timeout.connect(update_lesson_timer)
        lesson_timer.start(1000)
        update_lesson_timer()

        right_panel.addWidget(lesson_frame)

        # Sağ panelı orta bölüme ekle
        middle_layout.addLayout(right_panel, stretch=2)

        # ORTA KISIM'i ana düzene ekle
        main_layout.addLayout(middle_layout)

        # ===== STYLESHEET =====
        self.setStyleSheet(
            """
            QWidget {
                background-color: white;
            }
            #top_frame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #0f4c81, stop:1 #36a2f5);
                border-bottom: 3px solid #022b44;
            }
            QLabel {
                color: black;
            }
            QFrame {
                background: transparent;
            }
        """
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if not os.path.exists("photos"):
        os.makedirs("photos")
    window = SchoolDashboard()
    window.show()
    sys.exit(app.exec())
