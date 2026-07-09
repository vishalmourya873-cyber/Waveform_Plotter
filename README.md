# Waveform_Plotter

### Main Purpose
The application is a multi-channel waveform viewer and analyzer designed to load CSV data, automatically clean invalid samples, visualize signals, detect suspicious spikes (UART-like errors), and provide measurement statistics.

### 1. CSV Import & Validation

  Opens .csv files through a file dialog.
  Reads data without requiring a header row.
  Converts all values to numeric automatically.
  Removes rows containing non-numeric or missing values (NaN).
  Validates that every sample is within 0 to 4196.
  Automatically removes invalid rows before plotting.
  Displays how many rows were removed.

### 2. Multi-Channel Waveform Display

  Automatically detects the number of CSV columns.
  Creates one waveform per column (CH0, CH1, CH2 …).
  Uses distinct colors for each channel.
  Supports 8 repeating color themes (green, yellow, cyan, orange, magenta, red, blue, white).
  Plots all channels on the same graph.
  Uses PyQtGraph downsampling for large datasets.

### 3. Channel Visibility Control

  Each channel gets a checkbox toggle.
  Users can show or hide channels instantly.
  Checkbox text is color-coded to match the waveform.
  Controls remain scrollable when many channels exist.

### 4. Per-Channel Offset Controls

  For every channel the application creates a dedicated control panel containing:
    Horizontal slider (range -5000 to +5000)
    Real-time vertical offset adjustment
    Reset button to return offset to zero

### 5. Cursor & Sample Inspection

  The graph includes a crosshair cursor with:
    Vertical tracking line
    Horizontal tracking line
    Mouse-following updates at 60 Hz.
    Live sample index display.
    Live value display for all visible channels.
		
<img width="581" height="110" alt="Screenshot from 2026-07-09 22-20-44" src="https://github.com/user-attachments/assets/67ca047f-cbbe-4386-abef-b551e32e14b7" />

### 6. Zoom & Navigation

  The toolbar provides dedicated buttons for:
*	Expand X: Zoom out horizontally
*	Compress X: Zoom in horizontally
*	Expand Y: Increase vertical range
*	Compress Y: Reduce vertical range
*	Auto Fit: Fit all data
  
  Zoom operations preserve the current center position for smooth navigation.
<img width="1316" height="57" alt="Screenshot from 2026-07-09 22-27-17" src="https://github.com/user-attachments/assets/f628543d-7e36-4383-aef0-7a643824de17" />


### 7. Suspicious Sample / UART Error Detection

  This is one of the most important features in the application.
  Detection Logic
  A sample is marked suspicious when:
    It differs from the average of its two neighbors by more than 500 counts.
    The neighboring samples differ by less than 50 counts.
  This effectively detects isolated spikes or dropouts, which are common in UART communication errors, ADC glitches, or transmission corruption.
  What the user sees
    A checkbox labeled Show UART Errors (N).
    Red vertical markers at suspicious sample positions.
    Automatic counting of detected events.
    Option to include or exclude these points during auto-fit calculations.

### 8. Measurement & Statistics Window

  Pressing Parameters opens a detailed report for the currently visible X-range.
  Computed for each channel:
	
	Parameter        Meaning
    MAX              Maximum value
    MIN              Minimum value
    PEAK-PEAK        Signal swing
    MEAN             Average level
    RMS              Root-mean-square value
    STD DEV          Noise/spread measurement
