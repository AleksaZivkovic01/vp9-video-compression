# VP9 Video Compression (Python + FFmpeg)

## What the Application Doesi

-Select input video file
-Select output VP9 file
-Configure compression parameters (CRF, speed)
-Run compression via FFmpeg (libvpx-vp9 codec)
-Display metrics: input/output size, compression %, space saved, compression time
-Results table for multiple measurements
-Export results table to CSV


## Requirements Before Running

1. **FFmpeg**  
   The application uses FFmpeg for VP9 compression. It must be available in the system PATH.


## Installing FFmpeg (Windows)

1. Download FFmpeg for Windows :  
   https://www.gyan.dev/ffmpeg/builds/ 

2. Extract the archive.

3. Add the bin folder to your PATH:
	-Press Win + S, type Environment Variables
	-Click Edit the system environment variables
	-Click the Environment Variables button
	-Under System variables, find Path, click Edit
	-Click New and enter the path to the bin folder
	-Confirm with OK in all windows


## Project Structure

- **app.py** – main application (GUI, dialog, table, CSV export)
- **encoder.py** – FFmpeg execution and compression metrics calculation
- **styles.qss** – UI styling (colors, buttons, tables)
- **requirements.txt** – Python dependencies (PyQt5)
- **videos/input i videos/output** - ofolders for test video files


## Running the Application

1. Open a terminal (PowerShell or CMD) in the project folder (where app.py and requirements.txt are located).

2. (Optional) Create and activate a virtual environment:
   ```powershell
	python -m venv venv
	.\venv\Scripts\Activate.ps1

   
  If using CMD instead of PowerShell:
   ```cmd
   venv\Scripts\activate.bat
   

3. Install Python dependencies::
   ```powershell
   pip install -r requirements.txt
   

4. Run the application:
   ```powershell
   python app.py

5. In the application window:
Select the input video, choose the output file, click Compress to VP9, adjust CRF and speed, and enter the video type.
After completion, you will see the metrics and a new row in the results table.
You can save the results using the Save Results to CSV button.


## Notes

-If the application reports “FFmpeg not found”, verify that the command ffmpeg -version works in a new terminal window.

-For testing, you can use video files from the videos/input folder and save outputs to videos/output.
