# 🚀 Quick Start Guide

## Screen Recorder + OCR Extension

Get up and running with the Screen Recorder Chrome extension with OCR text extraction in just a few steps!

## ⚡ Quick Setup (5 minutes)

### 1. Install Python Dependencies
```bash
python setup_ocr.py
```

### 2. Start OCR Backend
```bash
python start_ocr_server.py
```
*Keep this terminal window open - the server needs to stay running*

### 3. Load Chrome Extension
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top-right)
3. Click "Load unpacked" and select this folder
4. Pin the extension to your toolbar

### 4. Test It Out!
1. **Record**: Click extension → "Start Recording" → Allow screen sharing
2. **Extract Text**: Upload any video → "Extract Text" → View results

## 🎯 What You Can Do

### Screen Recording
- ✅ Record your entire screen or specific windows
- ✅ Pause/resume without losing data
- ✅ Continue recording even when switching tabs
- ✅ Download as WebM files

### Text Extraction (OCR)
- ✅ Upload video files (MP4, WebM, AVI, MOV, MKV)
- ✅ Extract text from screen recordings
- ✅ Copy text to clipboard
- ✅ Download as text files
- ✅ Adjustable processing speed

## 🔧 Troubleshooting

### "OCR Backend not responding"
- Make sure `python start_ocr_server.py` is running
- Check that the server shows "Running on http://localhost:5000"

### "Tesseract not found"
- Install Tesseract OCR:
  - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
  - **macOS**: `brew install tesseract`
  - **Linux**: `sudo apt-get install tesseract-ocr`

### Extension not loading
- Check that all files are in the same directory
- Make sure icons are present in the `icons/` folder
- Reload the extension in `chrome://extensions/`

## 📁 File Structure
```
extension/
├── 🎬 Screen Recording Files
│   ├── manifest.json, popup.html, popup.js, etc.
├── 🔍 OCR Backend Files  
│   ├── ocr_backend.py, requirements.txt
├── 🛠️ Setup Files
│   ├── setup_ocr.py, start_ocr_server.py
└── 📖 Documentation
    ├── README.md, QUICKSTART.md
```

## 🎉 You're Ready!

Your Screen Recorder + OCR extension is now ready to use! 

**Pro Tips:**
- Use "Medium" quality for best balance of file size and text clarity
- Process every 30 frames for optimal OCR results
- The extension works offline once the OCR backend is running

Happy recording and text extracting! 🎬📝
