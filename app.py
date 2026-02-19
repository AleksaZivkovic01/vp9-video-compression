import sys
import os
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QPushButton,
    QLineEdit,
    QLabel,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QDialog,
    QSpinBox,
    QComboBox,
    QDialogButtonBox,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QGroupBox,
)
from PyQt5.QtCore import Qt
from encoder import is_ffmpeg_available, run_vp9_encode
from openpyxl import Workbook 


class CompressionSettingsDialog(QDialog):
    """
    Dijalog za izbor parametara kompresije:
    - CRF (kvalitet)
    - speed (brzina kodiranja)
    - tip videa
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Parametri kompresije")

        self.crf_spin = QSpinBox()
        self.crf_spin.setRange(20, 50)
        self.crf_spin.setValue(32)  # srednja vrednost

        self.speed_combo = QComboBox()
        for s in range(0, 9):
            self.speed_combo.addItem(str(s), s)
        self.speed_combo.setCurrentIndex(4) # srednja vrednost

        # tip videa – padajući meni sa unapred definisanim tipovima
        self.video_type_combo = QComboBox()
        self.video_type_combo.addItems(
            [
                "Statični video",
                "Animirani film",
                "Običan film",
                "Video sa postepenim promenama scena",
                "Video sa naglim promenama scena",
                "Time-lapse video",
                "Slow-motion video",
                "4K video",
                "8K video",
            ]
        )

        form_layout = QFormLayout()
        form_layout.addRow("CRF (20=bolji kvalitet, 50=veca kompresija):", self.crf_spin)
        form_layout.addRow("Speed (0=sporije, 8=brze):", self.speed_combo)
        form_layout.addRow("Tip videa:", self.video_type_combo)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addWidget(button_box)

        self.setLayout(main_layout)

    def get_values(self):
        crf = self.crf_spin.value()
        speed = self.speed_combo.currentData()
        video_type = self.video_type_combo.currentText()
        return crf, speed, video_type


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("VP9 kompresija videa")
        self.resize(920, 640)

        self.input_line = QLineEdit()
        self.output_line = QLineEdit()

        self.btn_browse_input = QPushButton("Izaberi ulazni fajl...")
        self.btn_browse_input.setObjectName("btnBrowse")
        self.btn_browse_output = QPushButton("Izaberi izlazni fajl...")
        self.btn_browse_output.setObjectName("btnBrowse")

        self.btn_browse_input.clicked.connect(self.choose_input_file)
        self.btn_browse_output.clicked.connect(self.choose_output_file)

        self.btn_compress = QPushButton("Kompresija u VP9")
        self.btn_compress.setObjectName("btnCompress")
        self.btn_compress.clicked.connect(self.start_compression)

        self.btn_export_csv = QPushButton("Sačuvaj rezultate u Excel")
        self.btn_export_csv.setObjectName("btnExport")
        self.btn_export_csv.clicked.connect(self.export_results_to_csv)

        self.metrics_label = QLabel("Metrike kompresije ce biti prikazane ovde")
        self.metrics_label.setObjectName("metricsLabel")
        self.metrics_label.setWordWrap(True) # za prelamanje teksta u novi red

        # tabela rezultata
        self.results_table = QTableWidget(0, 8)
        self.results_table.setHorizontalHeaderLabels(
            [
                "Tip videa",
                "Ulaz (MB)",
                "Izlaz (MB)",
                "% kompresije",
                "Usteda (%)",
                "Vreme (s)",
                "Ulazni fajl",
                "Izlazni fajl",
            ]
        )
        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch) # kolone se ravnomerno sire

        # grupa: fajlovi
        file_group = QGroupBox("Fajlovi")
        file_layout = QFormLayout()
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_line)
        input_layout.addWidget(self.btn_browse_input)
        output_layout = QHBoxLayout()
        output_layout.addWidget(self.output_line)
        output_layout.addWidget(self.btn_browse_output)
        file_layout.addRow("Ulazni video:", input_layout)
        file_layout.addRow("Izlazni video:", output_layout)
        file_group.setLayout(file_layout)

        # grupa: akcije
        actions_group = QGroupBox("Obrada videa")
        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.btn_compress)
        buttons_layout.addWidget(self.btn_export_csv)
        actions_group.setLayout(buttons_layout)

        # grupa: metrike
        metrics_group = QGroupBox("Metrike kompresije")
        metrics_layout = QVBoxLayout()
        metrics_layout.addWidget(self.metrics_label)
        metrics_group.setLayout(metrics_layout)

        # grupa: tabela rezultata
        table_group = QGroupBox("Rezultati")
        table_layout = QVBoxLayout()
        table_layout.addWidget(self.results_table)
        table_group.setLayout(table_layout)

        top_layout = QVBoxLayout()
        top_layout.setSpacing(14)
        top_layout.addWidget(file_group)
        top_layout.addWidget(actions_group)
        top_layout.addWidget(metrics_group)
        top_layout.addWidget(table_group)

        container = QWidget()
        container.setLayout(top_layout)
        self.setCentralWidget(container) # centralni widget

    def choose_input_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Izaberi ulazni video fajl",
            "",  
            "Video fajlovi (*.mp4 *.avi *.mov *.mkv *.yuv *.webm);;Svi fajlovi (*.*)",
        )
        if path:
            self.input_line.setText(path)

            input_filename = os.path.basename(path)
            name, _ = os.path.splitext(input_filename) # ime videa bez ekstenzije

           
            input_dir = os.path.dirname(path)
            root_dir = os.path.dirname(input_dir)  
            output_dir = os.path.join(root_dir, "output") # output folder

            suggested_output = os.path.join(output_dir, name + "-compressed.webm") # predlozeni izlazni fajl

            if not self.output_line.text():
                self.output_line.setText(suggested_output) # ako nije unet izlazni fajl, postavi predlozeni


    def choose_output_file(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Izaberi izlazni VP9 fajl",
            "",
            "WebM video (*.webm);;IVF fajl (*.ivf);;Svi fajlovi (*.*)",
        )
        if path:
            self.output_line.setText(path)

    def start_compression(self):
        input_path = self.input_line.text().strip()
        output_path = self.output_line.text().strip()

        if not input_path or not os.path.isfile(input_path):
            QMessageBox.warning(self, "Greška", "Morate izabrati ispravan ulazni fajl.")
            return

        if not output_path:
            QMessageBox.warning(self, "Greška", "Morate uneti putanju izlaznog fajla.")
            return

        
        settings_dialog = CompressionSettingsDialog(self)
        if settings_dialog.exec_() != QDialog.Accepted:
            return  

        crf, speed, video_type = settings_dialog.get_values()

        # da li je ffmpeg dostupan u path-u
        if not is_ffmpeg_available():
            QMessageBox.critical(
                self,
                "FFmpeg nije pronađen",
                "FFmpeg nije dostupan u PATH-u. Proverite instalaciju i PATH promenljivu.",
            )
            return

        QApplication.setOverrideCursor(Qt.WaitCursor)
        self.btn_compress.setEnabled(False)
        self.metrics_label.setText("Kompresija u toku...")
        QApplication.processEvents()  # osvezavanje teksta u labeli pre kompresije

        try:
            results = run_vp9_encode(input_path, output_path, crf, speed)
        # exception handling - except blokovi
        except FileNotFoundError as e:
            QMessageBox.critical(self, "Greska", str(e))
            self.metrics_label.setText("Greska: fajl nije pronadjen.")
            QApplication.restoreOverrideCursor()
            self.btn_compress.setEnabled(True)
            return
        except ValueError as e:
            QMessageBox.warning(self, "Greska", str(e))
            self.metrics_label.setText("Greska: ulazni fajl ima 0 bajtova.")
            QApplication.restoreOverrideCursor()
            self.btn_compress.setEnabled(True)
            return
        except RuntimeError as e:
            QMessageBox.critical(
                self,
                "Greska pri kompresiji",
                f"FFmpeg je vratio gresku:\n\n{e}",
            )
            self.metrics_label.setText("Greska pri kompresiji.")
            QApplication.restoreOverrideCursor()
            self.btn_compress.setEnabled(True)
            return
        except Exception as e:
            QMessageBox.critical(
                self,
                "Neocekivana greska",
                f"Doslo je do neocekivane greske:\n{e}",
            )
            self.metrics_label.setText("Doslo je do neocekivane greske pri kompresiji.")
            QApplication.restoreOverrideCursor()
            self.btn_compress.setEnabled(True)
            return

        QApplication.restoreOverrideCursor()
        self.btn_compress.setEnabled(True)

        input_mb = results["input_mb"]
        output_mb = results["output_mb"]
        compression_time = results["compression_time"]
        percent_after = results["percent_after"]
        percent_saving = results["percent_saving"]

        self.metrics_label.setText(
            f"Ulaz: {input_mb:.2f} MB | Izlaz: {output_mb:.2f} MB\n"
            f"Vreme kompresije: {compression_time:.2f} s\n"
            f"% kompresije (koliki je izlaz u odnosu na ulaz): {percent_after:.2f} %\n"
            f"Ušteda prostora: {percent_saving:.2f} %"
        )

        # dodavanje u tabelu 
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)

        def set_item(col, value):
            item = QTableWidgetItem(str(value))
            item.setFlags(item.flags() ^ Qt.ItemIsEditable) # ne moze da se menja vrednost u tabeli
            self.results_table.setItem(row, col, item)

        set_item(0, video_type if video_type else "Nedefinisano")
        set_item(1, f"{input_mb:.2f}")
        set_item(2, f"{output_mb:.2f}")
        set_item(3, f"{percent_after:.2f}")
        set_item(4, f"{percent_saving:.2f}")
        set_item(5, f"{compression_time:.2f}")
        set_item(6, input_path)
        set_item(7, output_path)

    def export_results_to_csv(self):
        if self.results_table.rowCount() == 0:
            QMessageBox.information(self, "Nema podataka", "Tabela rezultata je prazna.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Sačuvaj rezultate u Excel",
            "",
            "Excel fajl (*.xlsx);;Svi fajlovi (*.*)",
        )
        if not path:
            return

        if not path.lower().endswith(".xlsx"):
            path = path + ".xlsx"

        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Rezultati kompresije"
            for col in range(self.results_table.columnCount()):
                header = self.results_table.horizontalHeaderItem(col)
                ws.cell(row=1, column=col + 1, value=header.text() if header else "")
            for row in range(self.results_table.rowCount()):
                for col in range(self.results_table.columnCount()):
                    item = self.results_table.item(row, col)
                    ws.cell(row=row + 2, column=col + 1, value=item.text() if item else "")
            wb.save(path)

            QMessageBox.information(
                self,
                "Sačuvano",
                f"Rezultati su sačuvani u fajl:\n{path}",
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Greška pri čuvanju",
                f"Nije moguće sačuvati fajl:\n{e}",
            )


def main():
    app = QApplication(sys.argv)
    # ucitavanje stila iz fajla styles.qss
    try:
        with open("styles.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

