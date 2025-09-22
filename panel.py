import sys
import os
import json
import pandas as pd
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QTabWidget,
    QMessageBox, QLabel, QComboBox, QFileDialog
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt

# 🔹 JSON dosyaları
VERI_YOLLARI = {
    "Yemek Menüsü": "veritabani/yemek.json",
    "Doğum Günleri": "veritabani/dogumgunu.json",
    "Nöbetçi Öğretmenler": "veritabani/nobetci.json",
    "Önemli Günler": "veritabani/onemligun.json",
}


# 🔹 Excel → JSON dönüşüm fonksiyonları
def excel_to_json(excel_path, json_path):
    df = pd.read_excel(excel_path)
    data = {}
    for _, row in df.iterrows():
        tarih = str(row["Tarih"]).split(" ")[0]
        yemekler = [row["Yemek 1"], row["Yemek 2"], row["Yemek 3"], row["Yemek 4"]]
        data[tarih] = yemekler
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def nobet_excel_to_json(excel_path, json_path):
    df = pd.read_excel(excel_path)
    data = []
    for _, row in df.iterrows():
        tarih = str(row["Tarih"]).split(" ")[0]
        nobetler = []
        for col in df.columns[1:]:
            nobetler.append({"yer": col, "ogretmen": row[col]})
        data.append({"tarih": tarih, "nobetler": nobetler})
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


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

# 🔹 Yönetim Paneli
class AdminPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Yönetim Paneli")
        self.setMinimumSize(950, 650)
        self.setStyleSheet("background-color: #fdfdfd;")

        main_layout = QVBoxLayout(self)

        # HEADER
        top_frame = QFrame()
        top_frame.setObjectName("top_frame")
        top_frame.setFixedHeight(100)
        top_layout = QHBoxLayout(top_frame)
        top_layout.setContentsMargins(20, 8, 20, 8)
        top_layout.setSpacing(10)
        
        big_font = QFont("Arial", 28, QFont.Weight.Bold)

        lbl_left = QLabel("Yönetim Paneli")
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

        top_layout.addWidget(lbl_left, 3)
        top_layout.addWidget(lbl_center, 2)
        top_layout.addWidget(lbl_right, 3)

        main_layout.addWidget(top_frame)

        # Veri Seti Seçme + Excel Yükleme Butonu
        selection_layout = QHBoxLayout()
        selection_label = QLabel("Veri Seti Seç:")
        selection_label.setFont(QFont("Arial", 12))
        self.dataset_combo = QComboBox()
        self.dataset_combo.addItems(list(VERI_YOLLARI.keys()))
        self.dataset_combo.setStyleSheet("""
            QComboBox { padding: 6px; font-size: 12px; border: 1px solid #777; border-radius: 5px; }
            QComboBox:hover { border: 1px solid #0078d7; }
        """)
        excel_btn = QPushButton("📂 Excel'den Yükle")
        excel_btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        excel_btn.setStyleSheet("""
            QPushButton { background-color: #0078d7; color: white; border-radius: 6px; padding: 6px; }
            QPushButton:hover { background-color: #005a9e; }
        """)
        excel_btn.clicked.connect(self.load_excel)

        selection_layout.addWidget(selection_label)
        selection_layout.addWidget(self.dataset_combo)
        selection_layout.addWidget(excel_btn)
        main_layout.addLayout(selection_layout)

        # Tab alanı
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #ccc; border-radius: 10px; }
            QTabBar::tab { background: #0078d7; color: white; padding: 8px; border-radius: 6px; margin:2px; }
            QTabBar::tab:selected { background: #005a9e; }
        """)
        main_layout.addWidget(self.tabs)

        self.tab_tables = {}
        for name, path in VERI_YOLLARI.items():
            tab = QWidget()
            tab_layout = QVBoxLayout(tab)
            table = QTableWidget()
            table.setStyleSheet("""
                QHeaderView::section { background-color: #333; color: white; padding: 4px; }
                QTableWidget { background-color: #ffffff; gridline-color: #ccc; }
            """)
            table.setFont(QFont("Arial", 11))
            tab_layout.addWidget(table)

            btn_layout = QHBoxLayout()
            load_btn = QPushButton("Yükle")
            save_btn = QPushButton("Kaydet")
            for btn in [load_btn, save_btn]:
                btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
                btn.setStyleSheet("""
                    QPushButton { background-color: #28a745; color: white; border-radius: 6px; padding: 6px; }
                    QPushButton:hover { background-color: #218838; }
                """)
            btn_layout.addWidget(load_btn)
            btn_layout.addWidget(save_btn)
            tab_layout.addLayout(btn_layout)

            load_btn.clicked.connect(lambda checked, t=name: self.load_json(t))
            save_btn.clicked.connect(lambda checked, t=name: self.save_json(t))

            self.tabs.addTab(tab, name)
            self.tab_tables[name] = table
            self.load_json(name)
            
        # Footer (Teşekkür Yazısı)
        footer_label = QLabel("Öğrencilerimizden HalisTech kurucusu Hakan Celep'e emeklerinden dolayı teşekkür ederiz.")
        footer_label.setFont(QFont("Arial", 10, QFont.Weight.Normal))
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet("color: gray; margin-top: 10px;")
        main_layout.addWidget(footer_label)

        # Stil
        self.setStyleSheet("""
            #top_frame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #005a9e, stop:1 #0078d7);
                border-bottom: 3px solid #003d6b;
            }
        """)

    # JSON Yükleme
    def load_json(self, tab_name):
        path = VERI_YOLLARI[tab_name]
        table = self.tab_tables[tab_name]

        if not os.path.exists(path):
            table.setRowCount(0)
            table.setColumnCount(0)
            return

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            rows = len(data)
            columns = max(len(item.keys()) for item in data) if rows > 0 else 0
            table.setRowCount(rows)
            table.setColumnCount(columns)
            table.setHorizontalHeaderLabels(list(data[0].keys()) if rows > 0 else [])
            for r, item in enumerate(data):
                for c, key in enumerate(item.keys()):
                    table.setItem(r, c, QTableWidgetItem(str(item[key])))
        elif isinstance(data, dict):
            keys = list(data.keys())
            table.setRowCount(len(keys))
            table.setColumnCount(2)
            table.setHorizontalHeaderLabels(["Anahtar", "Değer"])
            for r, key in enumerate(keys):
                table.setItem(r, 0, QTableWidgetItem(key))
                table.setItem(r, 1, QTableWidgetItem(str(data[key])))
        table.resizeColumnsToContents()

    # JSON Kaydetme
    def save_json(self, tab_name):
        path = VERI_YOLLARI[tab_name]
        table = self.tab_tables[tab_name]
        data = []
        for r in range(table.rowCount()):
            row_data = {}
            for c in range(table.columnCount()):
                header = table.horizontalHeaderItem(c).text()
                item = table.item(r, c)
                row_data[header] = item.text() if item else ""
            data.append(row_data)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            QMessageBox.information(self, "Başarılı", f"{tab_name} kaydedildi!")
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))

    # Excel’den yükleme
    def load_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Excel Dosyası Seç", "", "Excel Files (*.xlsx *.xls)")
        if not file_path:
            return

        selected = self.dataset_combo.currentText()
        json_path = VERI_YOLLARI[selected]

        try:
            if selected == "Yemek Menüsü":
                excel_to_json(file_path, json_path)
            elif selected == "Nöbetçi Öğretmenler":
                nobet_excel_to_json(file_path, json_path)
            else:
                QMessageBox.warning(self, "Uyarı", "Bu veri seti için Excel desteği eklenmedi!")
                return

            QMessageBox.information(self, "Başarılı", f"{selected} Excel’den JSON’a çevrildi!")
            self.load_json(selected)
        except Exception as e:
            QMessageBox.critical(self, "Hata", str(e))


# 🔹 Çalıştır
def open_admin_panel():
    global admin_window
    admin_window = AdminPanel()
    admin_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    open_admin_panel()
    sys.exit(app.exec())
