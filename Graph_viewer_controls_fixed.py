
# Dynamic CSV Waveform Analyzer (Auto-removes invalid rows)
# pip install pyqt5 pyqtgraph pandas numpy

import sys
import numpy as np
import pandas as pd

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFileDialog,
    QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QCheckBox, QMessageBox, QScrollArea, QDialog, QTextEdit,
    QGroupBox, QSlider
)

from PyQt5.QtCore import Qt

import pyqtgraph as pg


class WaveformViewer(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
        QMainWindow {
            background-color: #101010;
        }

        QWidget {
            background-color: #101010;
            color: white;
        }

        QPushButton {
            background-color: #202020;
            color: white;
            border: 1px solid #404040;
            padding: 6px;
        }

        QPushButton:hover {
            background-color: #303030;
        }

        QScrollArea {
            background-color: #101010;
            border: 1px solid #303030;
        }

        QCheckBox {
            background-color: #101010;
            color: white;
            spacing: 5px;
        }

        QLabel {
            color: white;
            background-color: #101010;
        }
        """)

        self.setWindowTitle("Dynamic CSV Waveform Analyzer")
        self.resize(1800, 1000)

        self.data = []
        self.curves = []
        self.checkboxes = []
        self.suspicious_positions = []
        self.suspicious_lines = []
        self.channel_offsets = []
        self.offset_sliders = []
        self.control_boxes = []      

        self.colors = [
            (0,255,0),        # Green
            (255,255,0),      # Yellow
            (0,255,255),      # Cyan
            (255,128,0),      # Orange
            (255,0,255),      # Magenta
            (255,0,0),        # Red
            (0,128,255),      # Blue
            (255,255,255),    # White
        ]

        self.init_ui()

    def init_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout()
        central.setLayout(layout)

        top = QHBoxLayout()

        self.btn_open = QPushButton("Open CSV")
        self.btn_x_plus = QPushButton("-X")
        self.btn_x_minus = QPushButton("+X")
        self.btn_y_plus = QPushButton("-Y")
        self.btn_y_minus = QPushButton("+Y")
        self.btn_autofit = QPushButton("Auto Fit")
        self.btn_stats = QPushButton("Parameters")
        self.btn_controls = QPushButton("Controls")

        top.addWidget(self.btn_open)
        top.addWidget(self.btn_x_plus)
        top.addWidget(self.btn_x_minus)
        top.addWidget(self.btn_y_plus)
        top.addWidget(self.btn_y_minus)
        top.addWidget(self.btn_autofit)
        top.addWidget(self.btn_stats)
        top.addWidget(self.btn_controls)

        layout.addLayout(top)

        self.scroll = QScrollArea()
        self.scroll.setMaximumHeight(80)

        self.checkbox_widget = QWidget()
        self.checkbox_layout = QHBoxLayout()
        self.checkbox_widget.setLayout(self.checkbox_layout)

        self.chk_suspicious = QCheckBox(
            "Show Suspicious Samples"
        )

        self.chk_suspicious.setChecked(False)

        self.chk_suspicious.stateChanged.connect(
            self.suspicious_checkbox_changed
        )

        self.checkbox_layout.addWidget(
            self.chk_suspicious
        )

        self.chk_suspicious.hide()

        self.scroll.setWidget(self.checkbox_widget)
        self.scroll.setWidgetResizable(True)

        
        layout.addWidget(self.scroll)

        self.control_scroll = QScrollArea()
        self.control_scroll.setMaximumHeight(220)

        self.control_widget = QWidget()
        self.control_layout = QHBoxLayout()
        self.control_widget.setLayout(self.control_layout)

        self.control_scroll.setWidget(self.control_widget)
        self.control_scroll.setWidgetResizable(True)

        layout.addWidget(self.control_scroll)
        self.control_scroll.hide()


        self.plot = pg.PlotWidget()

        self.plot.setBackground("#000000")
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.plot.setClipToView(True)
        self.plot.setDownsampling(mode="peak")

        axis_pen = pg.mkPen((180, 180, 180))

        self.plot.getAxis("left").setPen(axis_pen)
        self.plot.getAxis("bottom").setPen(axis_pen)

        self.plot.getAxis("left").setTextPen(axis_pen)
        self.plot.getAxis("bottom").setTextPen(axis_pen)

        self.plot.setLabel("left", "Value")
        self.plot.setLabel("bottom", "Sample Number")

        layout.addWidget(self.plot)

        self.vLine = pg.InfiniteLine(
            angle=90,
            movable=False,
            pen=pg.mkPen((255,255,255), width=1)
        )

        self.hLine = pg.InfiniteLine(
            angle=0,
            movable=False,
            pen=pg.mkPen((255,255,255), width=1)
        )

        self.plot.addItem(self.vLine)
        self.plot.addItem(self.hLine)

        self.info = QLabel("Open CSV file")
        layout.addWidget(self.info)

        self.btn_open.clicked.connect(self.load_csv)
        self.btn_autofit.clicked.connect(self.auto_fit)
        self.btn_stats.clicked.connect(self.show_statistics)
        self.btn_controls.clicked.connect(self.toggle_controls)

        self.btn_x_plus.clicked.connect(self.expand_x)
        self.btn_x_minus.clicked.connect(self.compress_x)

        self.btn_y_plus.clicked.connect(self.expand_y)
        self.btn_y_minus.clicked.connect(self.compress_y)

        self.proxy = pg.SignalProxy(
            self.plot.scene().sigMouseMoved,
            rateLimit=60,
            slot=self.mouse_moved
        )

    def suspicious_checkbox_changed(self):

        self.toggle_suspicious_markers()

        self.auto_fit()

    def detect_suspicious_samples(self):

        self.suspicious_positions.clear()

        if not self.data:
            return

        suspect_set = set()

        threshold = 500
        neighbor_match = 50

        channels = len(self.data)
        samples = len(self.data[0])

        for ch in range(channels):

            signal = self.data[ch]

            for i in range(1, samples - 1):

                prev_val = signal[i - 1]
                curr_val = signal[i]
                next_val = signal[i + 1]

                expected = (
                    prev_val + next_val
                ) / 2

                if (
                    abs(curr_val - expected)
                    > threshold
                    and
                    abs(prev_val - next_val)
                    < neighbor_match
                ):

                    suspect_set.add(i)

        self.suspicious_positions = sorted(
            list(suspect_set)
        )

    def toggle_suspicious_markers(self):

        for line in self.suspicious_lines:
            self.plot.removeItem(line)

        self.suspicious_lines.clear()

        if not self.chk_suspicious.isChecked():
            return

        for pos in self.suspicious_positions:

            line = pg.InfiniteLine(
                pos=pos,
                angle=90,
                movable=False,
                pen=pg.mkPen(
                    (255,0,0),
                    width=1
                )
            )

            self.plot.addItem(line)

            self.suspicious_lines.append(line)

    def clear_channels(self):

        for curve in self.curves:
            self.plot.removeItem(curve)

        self.curves.clear()
        self.data.clear()

        while self.checkbox_layout.count():

            item = self.checkbox_layout.takeAt(0)

            widget = item.widget()

            if widget is None:
                continue

            if widget == self.chk_suspicious:
                continue

            widget.deleteLater()

        self.checkboxes.clear()

        self.checkbox_layout.addWidget(
            self.chk_suspicious
        )

        while self.control_layout.count():
            item = self.control_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.offset_sliders.clear()
        self.channel_offsets.clear()

    def load_csv(self):

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Open CSV",
            "",
            "CSV Files (*.csv)"
        )

        if not filename:
            return

        try:

            self.clear_channels()

            df = pd.read_csv(
                filename,
                header=None,
                low_memory=False
            )

            original_rows = len(df)

            df = df.apply(
                pd.to_numeric,
                errors="coerce"
            )

            df = df.dropna()

            valid_mask = (
                (df >= 0) &
                (df <= 4196)
            ).all(axis=1)

            df = df[valid_mask]

            df = df.reset_index(drop=True)

            removed_rows = original_rows - len(df)

            x = np.arange(len(df))

            self.channel_offsets = []
            self.offset_sliders = []

            for col in range(df.shape[1]):

                channel = df.iloc[:, col].to_numpy()

                self.data.append(channel)
                self.channel_offsets.append(0)

                color = self.colors[
                    col % len(self.colors)
                ]

                curve = self.plot.plot(
                    x,
                    channel,
                    pen=pg.mkPen(
                        color=color,
                        width=1
                    ),
                    autoDownsample=True
                )

                self.curves.append(curve)

                chk = QCheckBox(f"CH{col}")
                chk.setChecked(True)

                chk.setStyleSheet(
                    f"color: rgb({color[0]}, {color[1]}, {color[2]});"
                )

                chk.stateChanged.connect(
                    self.update_visibility
                )

                self.checkbox_layout.addWidget(chk)

                self.checkboxes.append(chk)

                box = QGroupBox(f"CH{col}")
                v = QVBoxLayout()

                offset_slider = QSlider(Qt.Horizontal)
                offset_slider.setMinimum(-5000)
                offset_slider.setMaximum(5000)
                offset_slider.setValue(0)
                offset_slider.valueChanged.connect(
                    lambda value, ch=col: self.update_channel_transform(ch)
                )

                reset_btn = QPushButton("Reset")
                reset_btn.clicked.connect(
                    lambda _, ch=col: self.offset_sliders[ch].setValue(0)
                )

                v.addWidget(QLabel("Offset"))
                v.addWidget(offset_slider)
                v.addWidget(reset_btn)

                box.setLayout(v)

                # while self.control_layout.count():
                #     item = self.control_layout.takeAt(0)

                #     if item.widget():
                #         item.widget().deleteLater()

                # self.offset_sliders.clear()
                # self.channel_offsets.clear()

                self.control_layout.addWidget(box)

                self.offset_sliders.append(offset_slider)


            self.detect_suspicious_samples()

            self.chk_suspicious.show()

            self.chk_suspicious.setText(
                f"Show UART Errors "
                f"({len(self.suspicious_positions)})"
            )

            self.auto_fit()

            self.info.setText(
                f"Loaded {df.shape[1]} channels, "
                f"{len(df):,} samples "
                f"(Removed {removed_rows:,} invalid rows) "
                f"| Suspicious Samples: "
                f"{len(self.suspicious_positions)}"
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    def update_visibility(self):

        for i in range(len(self.curves)):
            self.curves[i].setVisible(
                self.checkboxes[i].isChecked()
            )

    def mouse_moved(self, evt):

        if not self.data:
            return

        pos = evt[0]

        if not self.plot.sceneBoundingRect().contains(pos):
            return

        point = (
            self.plot.plotItem.vb
            .mapSceneToView(pos)
        )

        sample = int(round(point.x()))

        if sample < 0:
            sample = 0

        max_sample = len(self.data[0]) - 1

        if sample > max_sample:
            sample = max_sample

        try:

            text = f"Sample: {sample:,}"

            for i, chk in enumerate(self.checkboxes):

                if chk.isChecked() and sample < len(self.data[i]):

                    text += (
                        f" | CH{i}: "
                        f"{self.data[i][sample]}"
                    )

            self.info.setText(text)

            self.vLine.setPos(sample)
            self.hLine.setPos(point.y())

        except Exception:
            pass

    def auto_fit(self):

        if not self.data:
            return

        include_suspicious = (
            self.chk_suspicious.isChecked()
        )

        suspect_set = set(
            self.suspicious_positions
        )

        ymin = float("inf")
        ymax = float("-inf")

        for ch, signal in enumerate(self.data):

            if include_suspicious:

                values = signal + self.channel_offsets[ch]

            else:

                values = [
                    v
                    for i, v in enumerate(signal)
                    if i not in suspect_set
                ]

            if len(values) == 0:
                continue

            ymin = min(
                ymin,
                np.min(values)
            )

            ymax = max(
                ymax,
                np.max(values)
            )

        if ymin == float("inf"):
            return

        margin = (ymax - ymin) * 0.05

        if margin < 1:
            margin = 1

        self.plot.setXRange(
            0,
            len(self.data[0]),
            padding=0
        )

        self.plot.setYRange(
            ymin - margin,
            ymax + margin,
            padding=0
        )

    def expand_x(self):

        vb = self.plot.plotItem.vb

        xr, _ = vb.viewRange()

        center = (xr[0] + xr[1]) / 2
        width = (xr[1] - xr[0]) * 1.25

        vb.setXRange(
            center - width / 2,
            center + width / 2,
            padding=0
        )

    def compress_x(self):

        vb = self.plot.plotItem.vb

        xr, _ = vb.viewRange()

        center = (xr[0] + xr[1]) / 2
        width = (xr[1] - xr[0]) * 0.8

        vb.setXRange(
            center - width / 2,
            center + width / 2,
            padding=0
        )

    def expand_y(self):

        vb = self.plot.plotItem.vb

        _, yr = vb.viewRange()

        center = (yr[0] + yr[1]) / 2
        height = (yr[1] - yr[0]) * 1.25

        vb.setYRange(
            center - height / 2,
            center + height / 2,
            padding=0
        )

    def compress_y(self):

        vb = self.plot.plotItem.vb

        _, yr = vb.viewRange()

        center = (yr[0] + yr[1]) / 2
        height = (yr[1] - yr[0]) * 0.8

        vb.setYRange(
            center - height / 2,
            center + height / 2,
            padding=0
        )



    def toggle_controls(self):

        self.control_scroll.setVisible(
            not self.control_scroll.isVisible()
        )

    def update_channel_transform(self, ch):

        if not self.data:
            return

        self.channel_offsets[ch] = self.offset_sliders[ch].value()

        signal = self.data[ch] + self.channel_offsets[ch]

        x = np.arange(len(signal))

        self.curves[ch].setData(x, signal)

    def auto_center_channel(self, ch):

        if not self.data:
            return

        mean = np.mean(self.data[ch])

        self.offset_sliders[ch].setValue(int(-mean))


    def show_statistics(self):

        if not self.data:
            QMessageBox.information(
                self,
                "Parameters",
                "No waveform loaded."
            )
            return

        vb = self.plot.plotItem.vb
        xr, _ = vb.viewRange()

        start = max(0, int(xr[0]))
        end = min(len(self.data[0]), int(xr[1]))

        report = []

        report.append(
            f"Selected Samples : {start:,} -> {end:,}\n"
        )

        for ch, full_signal in enumerate(self.data):

            signal = full_signal[start:end]

            if len(signal) < 2:
                continue

            max_val = np.max(signal)
            min_val = np.min(signal)
            mean_val = np.mean(signal)
            rms_val = np.sqrt(np.mean(np.square(signal)))

            std_val = np.std(signal)
            peak_to_peak = np.ptp(signal)

            report.append(
                f"CH{ch}\n"
                f"  MAX        : {max_val:.3f}\n"
                f"  MIN        : {min_val:.3f}\n"
                f"  PEAK-PEAK  : {peak_to_peak:.3f}\n"
                f"  MEAN       : {mean_val:.3f}\n"
                f"  RMS        : {rms_val:.3f}\n"
                f"  STD DEV    : {std_val:.3f}\n"
            )

        dlg = QDialog(self)
        dlg.setWindowTitle("Measurement Parameters")
        dlg.resize(500, 600)

        layout = QVBoxLayout(dlg)

        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setText("\n".join(report))

        layout.addWidget(txt)

        dlg.exec_()


if __name__ == "__main__":

    pg.setConfigOptions(
        antialias=False
    )

    app = QApplication(sys.argv)

    viewer = WaveformViewer()
    viewer.show()

    sys.exit(app.exec_())
