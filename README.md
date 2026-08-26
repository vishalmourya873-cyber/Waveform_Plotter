## Waveform Plotter

A Python-based **Dynamic CSV Waveform Analyzer and Real-Time LiveData Plotter** designed for waveform visualization, signal analysis, serial/USB data acquisition, suspicious-sample detection, and CSV data export.

The application provides two operating modes:

* **Plotter Mode** – Load and analyze waveform data from CSV files.
* **LiveData Mode** – Acquire and visualize real-time numerical data from a USB/serial interface at **1,000,000 baud**.

## 🚀 Key Features

### 📂 CSV Waveform Plotter

* Open waveform data from CSV files.
* Automatically detect the number of channels from CSV columns.
* Plot multiple channels simultaneously.
* Each channel is displayed using a different waveform color.
* Supports large datasets using PyQtGraph's optimized plotting capabilities.
* Automatic downsampling for efficient visualization.
* Grid-based waveform display.
* Interactive waveform navigation.

---

### 🧹 Automatic Invalid Row Removal

The application automatically cleans the loaded CSV data.

During CSV loading:

1. Data is converted to numeric values.
2. Invalid/non-numeric values are converted to `NaN`.
3. Rows containing invalid values are removed.
4. Values outside the supported range are removed.

The currently implemented valid data range is:

```text
0 to 4196
```

The application also reports how many rows were removed.

Example:

```text
Loaded 4 channels, 100,000 samples
(Removed 125 invalid rows)
```

This makes the tool useful for analyzing CSV files that contain corrupted or invalid samples.

---

## 📊 Multi-Channel Waveform Visualization

The application dynamically creates a waveform for every CSV column.

For example:

```text
CSV File
   │
   ├── Column 1 → CH0
   ├── Column 2 → CH1
   ├── Column 3 → CH2
   └── Column 4 → CH3
```

Each channel can be individually enabled or disabled using channel checkboxes.

### Channel Controls

* CH0
* CH1
* CH2
* CH3
* etc.

This allows the user to focus on specific signals without removing other channels from the loaded dataset.

---

# 📡 LiveData Mode

One of the major features of this project is **real-time data acquisition**.

LiveData Mode communicates with a USB/serial device using PySerial.

The application uses:

```text
Baud Rate: 1,000,000
```

The user can select an available serial/USB port from a dedicated selection dialog.

---

## ▶️ Start / Stop Live Data

LiveData Mode includes dedicated:

* **Start**
* **Stop**

buttons.

These buttons are only displayed when **LiveData Mode** is active.

### Start

Begins gathering data from the serial/USB interface.

### Stop

Stops data acquisition while keeping the already acquired data in memory.

This allows the user to pause acquisition without immediately losing the captured waveform.

---

# 🔄 Live Data Acquisition

The expected incoming serial data format is one numerical sample per line.

Example:

```text
1234
2048
1980
2100
2055
```

The application also supports multiple channels in a single line using comma-separated values:

```text
100,200,300
110,210,310
120,220,320
```

The application interprets this as:

```text
CH0    CH1    CH2
100    200    300
110    210    310
120    220    320
```

The first valid received row determines the number of channels.

Rows with a different number of channels are ignored.

---

# ⚡ High-Speed Serial Acquisition

The application reads all currently available serial bytes rather than reading only one sample at a time.

It also maintains a persistent receive buffer to handle situations where USB/serial packets split a line between multiple reads.

Conceptually:

```text
USB / Serial
     ↓
Receive Bytes
     ↓
Persistent Buffer
     ↓
Split by New Line
     ↓
Convert to Numeric Values
     ↓
Validate Channel Count
     ↓
Store Samples
     ↓
Update Waveform
```

This makes the LiveData acquisition mechanism more robust against fragmented serial packets.

---

# 📈 Real-Time Waveform Display

The LiveData waveform is updated dynamically while data is being received.

The application maintains the acquired data internally while displaying a moving window of the most recent samples.

The configured visible window is:

```text
40,000 samples
```

Therefore, the graph can continue moving forward as more data is acquired while maintaining a manageable visible plotting range.

The X-axis automatically follows the acquired sample number.

---

# 💾 LiveData Storage and CSV Export

All acquired LiveData samples are retained in the application's internal buffers.

The **Export CSV** button becomes available after LiveData acquisition begins and samples are available.

The important point is that the export function exports the **acquired backend data**, not just the samples currently visible in the graph.

Example exported structure:

```text
CH0,CH1,CH2
100,200,300
110,210,310
120,220,320
```

This allows the captured waveform to be analyzed later using tools such as Excel, MATLAB, Python, or other data-analysis software.

---

# 🔍 Suspicious Sample Detection

The CSV Plotter includes an automatic mechanism for detecting potentially suspicious waveform samples.

The application compares a sample against its neighboring samples.

The basic concept is:

```text
Previous ── Current ── Next
```

It calculates an expected value based on the neighboring samples:

```text
Expected = (Previous + Next) / 2
```

A sample is marked suspicious when:

* The current sample differs significantly from the expected value.
* The neighboring samples are relatively close to each other.

The implemented thresholds are:

```text
Difference threshold = 500
Neighbor difference  = 50
```

Detected suspicious positions can be displayed as vertical markers on the waveform.

---

# 🚨 UART Error / Suspicious Sample Visualization

The interface provides a:

**Show UART Errors**

checkbox.

It displays the number of detected suspicious samples.

When enabled, suspicious locations are displayed as vertical markers on the waveform.

This provides a quick visual method for locating potential communication/data corruption events.

---

# 📐 Measurement Parameters

The **Parameters** feature provides numerical measurements for the currently selected waveform region.

The application calculates:

* Maximum
* Minimum
* Peak-to-Peak
* Mean
* RMS
* Standard Deviation

Example:

```text
CH0
  MAX        : 4090.000
  MIN        : 100.000
  PEAK-PEAK  : 3990.000
  MEAN       : 2050.000
  RMS        : 2200.000
  STD DEV    : 500.000
```

The calculations are performed for the currently visible/selected X-axis sample range.

---

# 🎛️ Waveform Controls

The application provides several controls for adjusting the waveform view.

### X-Axis Controls

```text
-X
+X
```

These controls adjust the horizontal viewing range.

### Y-Axis Controls

```text
-Y
+Y
```

These controls adjust the vertical viewing range.

### Auto Fit

Automatically adjusts the waveform view based on the available signal data.

---

# ↕️ Individual Channel Offset

Each CSV channel has its own control section.

The channel controls include an offset slider with a range of:

```text
-5000 to +5000
```

This allows multiple overlapping waveforms to be vertically separated for easier visualization.

Example:

```text
CH0 ───────────────

CH1     ───────────────

CH2          ───────────────
```

A **Reset** button is provided for each channel to return its offset to zero.

---

# 🖱️ Interactive Waveform Inspection

The application includes an interactive crosshair system.

When the mouse moves across the graph, the application identifies the nearest sample position and displays information such as:

```text
Sample: 12500 | CH0: 2048 | CH1: 1980 | CH2: 2150
```

The interface provides:

* Vertical cursor line
* Horizontal cursor line
* Sample number
* Channel values

This is particularly useful when inspecting individual waveform samples.

---

# 🌓 Dark Engineering Interface

The application uses a dark-themed GUI designed for comfortable waveform monitoring.

The interface includes:

* Dark background
* Dark plotting area
* High-contrast waveform colors
* Dedicated control panels
* Interactive buttons
* Scrollable channel controls
* Real-time status information

---

# 🔁 Two Operating Modes

The application has two primary modes.

## Plotter Mode

Used for offline CSV analysis.

Features include:

* Open CSV
* Multi-channel plotting
* Channel visibility
* Suspicious sample detection
* Channel offsets
* Auto Fit
* X/Y zoom controls
* Measurement parameters
* Interactive sample inspection

## LiveData Mode

Used for real-time USB/serial acquisition.

Features include:

* Serial port selection
* 1,000,000 baud communication
* Start acquisition
* Stop acquisition
* Real-time plotting
* Multi-channel support
* Sample counter
* Moving display window
* Live sample inspection
* CSV export

---

# 🔄 Application Workflow

## CSV Analysis

```text
Open CSV
   ↓
Read CSV
   ↓
Convert Data to Numeric
   ↓
Remove Invalid Rows
   ↓
Remove Out-of-Range Rows
   ↓
Create Channels
   ↓
Plot Waveforms
   ↓
Detect Suspicious Samples
   ↓
Analyze / Inspect / Adjust
```

## LiveData Acquisition

```text
LiveData Mode
     ↓
Select USB/Serial Port
     ↓
Open Serial Port
     ↓
Press START
     ↓
Receive Serial Data
     ↓
Parse Data
     ↓
Store Samples
     ↓
Update Waveform
     ↓
Press STOP
     ↓
Export Complete Data to CSV
```

---

# 🛠️ Technologies Used

| Technology | Purpose                                      |
| ---------- | -------------------------------------------- |
| Python     | Application development                      |
| PyQt5      | GUI framework                                |
| PyQtGraph  | High-performance waveform plotting           |
| NumPy      | Numerical calculations and signal processing |
| Pandas     | CSV loading, cleaning, and exporting         |
| PySerial   | USB/Serial LiveData acquisition              |

---

# 📦 Installation

Install the required packages:

```bash
pip install pyqt5 pyqtgraph pandas numpy pyserial
```

Then run the application:

```bash
python waveform_analyzer.py
```

---

# 📋 Input CSV Format

The application expects numerical waveform data arranged in columns.

Example:

```text
100,200,300
105,205,305
110,210,310
115,215,315
120,220,320
```

Each column is treated as a separate channel:

```text
Column 1 → CH0
Column 2 → CH1
Column 3 → CH2
```

---

# 📤 Output CSV Format

LiveData can be exported as a CSV file.

For example:

```text
CH0,CH1
1000,2000
1010,2010
1020,2020
1030,2030
```

The exported file contains the acquired channel data rather than only the currently visible graph window.

---

# 🎯 Applications

This project can be useful for:

* Embedded system development
* UART/USB data monitoring
* ADC waveform analysis
* Sensor data visualization
* Signal debugging
* Hardware testing
* Data acquisition systems
* Communication testing
* Embedded firmware debugging
* Waveform inspection
* Engineering test benches
* Industrial data monitoring

---

# 🔮 Future Improvements

Possible future enhancements include:

* Adjustable LiveData baud rate
* Configurable serial data format
* Start/stop acquisition recording controls
* Maximum recording size configuration
* LiveData pause/resume
* Trigger-based waveform capture
* Trigger level configuration
* FFT/Frequency analysis
* Digital filtering
* Peak detection
* Data sampling-rate calculation
* Automatic channel naming
* CSV import/export configuration
* Binary data acquisition
* Communication error counters
* Data acquisition statistics
* Multiple serial-device support
* Real-time data logging directly to disk
* Standalone `.exe` application packaging

---

# 📁 Suggested GitHub Repository Structure

```text
Dynamic-CSV-Waveform-Analyzer/
│
├── waveform_analyzer.py
├── README.md
├── requirements.txt
├── screenshots/
│   └── waveform_analyzer.png
└── LICENSE
```

### `requirements.txt`

```text
PyQt5
pyqtgraph
pandas
numpy
pyserial
```

---

# 📌 Project Summary

**Dynamic CSV Waveform Analyzer** is a Python-based engineering tool that combines **offline CSV waveform analysis and real-time USB/serial data acquisition** into a single application.

The project demonstrates the integration of **PyQt5 GUI development, high-performance PyQtGraph visualization, NumPy-based signal calculations, Pandas data processing, PySerial communication, real-time acquisition, suspicious-sample detection, multi-channel waveform analysis, and CSV data export**.

It is particularly useful as a development and debugging tool for engineers working with **embedded systems, sensors, ADC data, serial communication, and real-time measurement systems**.

### 🔑 Keywords

`Python` `PyQt5` `PyQtGraph` `NumPy` `Pandas` `PySerial` `Waveform Analyzer` `CSV Analyzer` `Data Acquisition` `Live Data` `USB Serial` `UART` `Signal Analysis` `Embedded Systems` `Waveform Plotter` `Real-Time Plotting` `Data Visualization` `Engineering Tool`
