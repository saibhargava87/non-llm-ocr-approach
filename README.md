# Screen Recorder Chrome Extension

A modern Chrome extension for recording your screen with start, pause, resume, and stop controls. Built with Chrome Extension Manifest V3 standards.

## Features

- 🎬 **Screen Recording**: Record your entire screen or specific windows
- ⏸️ **Pause/Resume**: Pause and resume recording without losing data
- 🔄 **Seamless Recording**: Recording continues even when switching tabs or windows
- 📱 **Modern UI**: Clean, responsive popup interface
- ⚙️ **Customizable Settings**: Choose video quality and frame rate
- 💾 **Local Download**: Save recordings as WebM files locally
- 🔍 **OCR Text Extraction**: Advanced AI-powered text extraction with structured parsing
- 📊 **Smart Analytics**: Automatic event classification, product recognition, and session insights
- 📋 **Text Management**: Copy, download, and manage both structured and raw extracted text
- 🔒 **Privacy Focused**: All processing happens locally
- 🚨 **Error Handling**: Graceful error handling with user-friendly messages
- 📊 **Real-time Info**: Live recording time and file size display
- 🎯 **Persistent Context**: Uses Chrome's Offscreen API for uninterrupted recording

## Installation

### Prerequisites

1. **Python 3.7+** installed on your system
2. **Tesseract OCR** installed (see setup instructions below)
3. **Chrome browser** (version 88+)

### Step 1: Setup OCR Backend

1. **Install Python dependencies**:
   ```bash
   python setup_ocr.py
   ```

2. **Start the OCR backend server**:
   ```bash
   python start_ocr_server.py
   ```
   The server will be available at `
   http://localhost:5001`
   
   **Note**: You can visit `http://localhost:5001` in your browser to see the API status page.

### Step 2: Load Chrome Extension

1. **Download or Clone** this repository to your local machine
2. **🚀 CRITICAL: Prepare for Chrome** (MUST DO THIS):
   ```bash
   ./prepare_for_chrome.sh
   ```
3. **Open Chrome** and navigate to `chrome://extensions/`
4. **Enable Developer Mode** by toggling the switch in the top-right corner
5. **Click "Load unpacked"** and select the extension directory
6. **Pin the extension** to your toolbar for easy access

> **⚠️ Important**: If you get a "Cannot load extension" error mentioning `__pycache__` or files starting with `_`, run the cleanup script above.

### Preventing Cache File Issues

To prevent `__pycache__` directories from being created (which break Chrome extensions):

1. **🚀 ALWAYS run this before loading the extension**:
   ```bash./prepare_for_chrome.sh
   
   ```

2. **Use the safe OCR backend starter**:
   ```bash
   ./start_ocr_safely.sh
   ```

3. **Use the safe Python runner for scripts**:
   ```bash
   ./safe_python.sh text_parser.py
   ./safe_python.sh example_usage.py
   ```

4. **Or use Python with -B flag**:
   ```bash
   python3 -B text_parser.py
   ```

5. **Set environment variable permanently**:
   ```bash
   export PYTHONDONTWRITEBYTECODE=1
   ```

6. **Manual cleanup if needed**:
   ```bash
   python3 clean_extension.py
   ```

> **⚠️ CRITICAL**: Always run `./prepare_for_chrome.sh` before loading the extension in Chrome!

### Method 2: Create Icons (Required)

The extension requires icon files. Create the following PNG files in the `icons/` directory:

- `icon16.png` (16x16 pixels)
- `icon32.png` (32x32 pixels) 
- `icon48.png` (48x48 pixels)
- `icon128.png` (128x128 pixels)

**Icon Design Suggestions:**
- Background: Gradient from #667eea to #764ba2
- Symbol: Camera or recording symbol in white
- Style: Modern, clean design

You can create these icons using:
- Online icon generators
- Image editing software (Photoshop, GIMP, etc.)
- Icon design tools (Figma, Sketch, etc.)

## Usage

### Screen Recording

1. **Click the extension icon** in your Chrome toolbar
2. **Configure settings** (optional):
   - Video Quality: High (1080p), Medium (720p), or Low (480p)
   - Frame Rate: 15, 30, or 60 FPS
3. **Click "Start Recording"** to begin screen capture
4. **Use controls** to pause, resume, or stop recording
5. **Download** your recording when finished

### Text Extraction (OCR)

1. **Upload a video file** using the "Upload Video for OCR" button
2. **Configure OCR settings**:
   - Frame Interval: Choose how often to process frames (15/30/60)
3. **Click "Extract Text"** to process the video
4. **View extracted text** in the results section
5. **Copy or download** the extracted text as needed

**Supported video formats**: MP4, WebM, AVI, MOV, MKV

## Permissions

This extension requires the following permissions:

- **activeTab**: To access the current tab for screen recording
- **storage**: To save user preferences and settings
- **host_permissions**: To work on all websites

## Technical Details

### Architecture

- **Manifest V3**: Uses the latest Chrome extension standards
- **Service Worker**: Background script that manages the offscreen document
- **Offscreen Document**: Persistent context for uninterrupted recording
- **Content Script**: Provides UI enhancements and recording indicators
- **Popup Interface**: Clean, modern UI for recording controls

## 🧠 Structured Text Parsing

The extension includes an advanced text parser that converts unstructured OCR output into meaningful, structured data:

### What it Extracts:
- **🛍️ Product Information**: Identifies product names, descriptions, and brands
- **💰 Pricing Data**: Extracts prices, currencies, and discount percentages  
- **🎯 User Actions**: Detects interactions like "Add to Cart", "Buy Now", "Compare"
- **🕒 Timestamps**: Creates timeline-based event sequences
- **📊 Session Analytics**: Generates insights and behavioral patterns

### Event Types:
- `add_to_cart` 🛒 - Items added to shopping cart
- `purchase_intent` 💳 - Purchase actions (buy now, checkout)
- `price_view` 💰 - Price information viewing
- `product_view` 👁️ - Product page interactions
- `discount_view` 🏷️ - Discount/offer viewing
- `comparison` ⚖️ - Product comparison activities
- `wishlist` ❤️ - Wishlist interactions
- `content_view` 📖 - General content viewing

### Example Output:

**JSON Format:**
```json
{
  "events": [
    {
      "timestamp": "2025-09-03T13:14:20.843519",
      "event_type": "add_to_cart",
      "product_name": "Brightening Face Serum",
      "price": {"value": 25.99, "currency": "USD"},
      "percentages": [{"value": "20%", "context": "off"}],
      "actions": ["add cart"]
    }
  ],
  "summary": {
    "total_events": 5,
    "unique_products": 3,
    "session_duration": "0:00:45",
    "price_range": {"min": 25.99, "max": 379.0}
  }
}
```

## 🔧 Technical Libraries & Dependencies

The OCR system relies on several powerful Python libraries for video processing, text extraction, and natural language processing:

### 📹 OpenCV (cv2)
**Purpose**: Video processing and frame extraction
- **Video Loading**: Opens and reads video files in various formats (MP4, WebM, AVI, MOV, MKV)
- **Frame Extraction**: Processes video frames at specified intervals (every 15, 30, or 60 frames)
- **Image Preprocessing**: Converts frames to grayscale for better OCR accuracy
- **Performance Optimization**: Efficiently handles large video files without loading entire content into memory

```python
import cv2

# Load video file
cap = cv2.VideoCapture(video_path)

# Process frames at specified intervals
if frame_count % frame_interval == 0:
    # Convert to grayscale for better OCR
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Extract text using OCR
    text = pytesseract.image_to_string(gray, lang="eng")
```

### 🔍 Pytesseract (Tesseract OCR)
**Purpose**: Optical Character Recognition (OCR) text extraction
- **Text Detection**: Identifies and extracts text from video frames
- **Language Support**: Configured for English text recognition
- **Accuracy Optimization**: Works with preprocessed grayscale images for better results
- **Confidence Scoring**: Provides confidence levels for extracted text

```python
import pytesseract

# Extract text from processed frame
text = pytesseract.image_to_string(gray, lang="eng")

# Get detailed OCR data with confidence scores
ocr_data = pytesseract.image_to_data(gray, output_type=Output.DICT)
```

### 📚 Natural Language Toolkit (NLTK)
**Purpose**: Advanced text processing and analysis
- **Text Tokenization**: Breaks down text into words, sentences, and phrases
- **Part-of-Speech Tagging**: Identifies grammatical components (nouns, verbs, adjectives)
- **Named Entity Recognition**: Extracts entities like names, locations, organizations
- **Text Classification**: Categorizes content for structured parsing

```python
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.tag import pos_tag
from nltk.chunk import ne_chunk

# Tokenize text into words
tokens = word_tokenize(text)

# Tag parts of speech
pos_tags = pos_tag(tokens)

# Extract named entities
entities = ne_chunk(pos_tags)
```

### 🔄 Integration Workflow

1. **Video Processing** (OpenCV):
   - Load video file → Extract frames → Convert to grayscale

2. **Text Extraction** (Pytesseract):
   - Process frames → Extract text → Combine results

3. **Text Analysis** (NLTK):
   - Tokenize text → Analyze structure → Classify content

4. **Structured Output**:
   - Generate events → Create summaries → Export formats

### 📊 Performance Considerations

- **Frame Interval**: Adjustable processing frequency (15-60 frames) balances speed vs. accuracy
- **Memory Management**: Processes videos in chunks to handle large files
- **Error Handling**: Graceful fallbacks for corrupted frames or OCR failures
- **Caching**: Stores intermediate results to avoid reprocessing

### 🛠️ Installation & Setup

#### Prerequisites
1. **Python 3.8+** with pip package manager
2. **Tesseract OCR Engine** (system-level installation required)

#### macOS Installation
```bash
# Install Tesseract OCR
brew install tesseract

# Install Python dependencies
pip install -r requirements.txt

# Download NLTK data (first-time setup)
python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"
```

#### Linux Installation
```bash
# Install Tesseract OCR
sudo apt-get install tesseract-ocr

# Install Python dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"
```

#### Windows Installation
```bash
# Download and install Tesseract OCR from:
# https://github.com/UB-Mannheim/tesseract/wiki

# Install Python dependencies
pip install -r requirements.txt

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"
```

#### Verification
```bash
# Test OpenCV installation
python -c "import cv2; print('OpenCV version:', cv2.__version__)"

# Test Tesseract installation
python -c "import pytesseract; print('Tesseract version:', pytesseract.get_tesseract_version())"

# Test NLTK installation
python -c "import nltk; print('NLTK version:', nltk.__version__)"
```

## 🔄 Workflow Parsing

The extension includes an advanced workflow parser that converts unstructured OCR text into step-by-step workflow data with timestamps:

### What it Extracts:
- **🎯 User Actions**: Identifies clicks, navigation, form inputs, searches, uploads, downloads
- **📍 Targets**: Extracts what the user interacted with (buttons, fields, pages)
- **⏰ Timestamps**: Creates timeline-based step sequences
- **📊 Workflow Analysis**: Generates complexity scores and action breakdowns
- **🔍 Context**: Extracts numbers, URLs, emails, file extensions

### Action Types:
- `click` 🖱️ - Button clicks, taps, presses
- `enter` ⌨️ - Text input, form filling
- `select` 📋 - Dropdown selections, choices
- `navigate` 🧭 - Page navigation, browsing
- `scroll` 📜 - Scrolling, swiping
- `search` 🔍 - Search operations
- `upload` ⬆️ - File uploads
- `download` ⬇️ - File downloads
- `submit` ✅ - Form submissions
- `cancel` ❌ - Cancellation actions
- `confirm` ✔️ - Confirmation actions
- `delete` 🗑️ - Deletion operations

### Example Output:

**JSON Format:**
```json
{
  "workflow_id": "workflow_20250903_162643",
  "total_steps": 9,
  "steps": [
    {
      "step_number": 1,
      "timestamp": "2025-09-03T16:26:43.041489",
      "raw_text": "Click on Stream",
      "action": "click",
      "target": "Stream",
      "confidence": 0.3,
      "context": {}
    }
  ],
  "summary": {
    "workflow_type": "search_workflow",
    "complexity_score": 0.78,
    "estimated_duration": "0:27",
    "most_common_action": ["click", 3]
  }
}
```

**Human-Readable Format:**
```
🔄 Workflow Summary
==================================================
Workflow ID: workflow_20250903_162643
Total Steps: 9

📋 Workflow Steps:
------------------------------
[16:26:43] Step 1: Click Stream
[16:26:44] Step 2: Click Events
[16:26:45] Step 3: Navigate Home
[16:26:46] Step 4: Enter Login

📊 Workflow Analysis:
------------------------------
Workflow Type: Search Workflow
Complexity Score: 0.78
Estimated Duration: 0:27
Most Common Action: Click (3 times)
```

### File Structure

```
extension/
├── manifest.json          # Extension configuration
├── popup.html            # Popup interface
├── popup.css             # Popup styling
├── popup.js              # Popup functionality
├── background.js         # Service worker (manages offscreen document)
├── content.js            # Content script (recording indicator)
├── offscreen.html        # Offscreen document HTML
├── offscreen.js          # Persistent recording logic
├── icons/                # Extension icons
│   ├── icon16.png
│   ├── icon32.png
│   ├── icon48.png
│   └── icon128.png
├── ocr_backend.py        # Python OCR API server
├── text_parser.py        # Structured text parsing engine
├── workflow_parser.py    # Workflow parsing engine
├── example_usage.py      # Parser usage examples
├── requirements.txt      # Python dependencies
├── setup_ocr.py         # Setup script for OCR backend
├── start_ocr_server.py  # OCR server startup script
├── clean_extension.py   # Extension cleanup utility
├── check_extension.py   # Extension health checker
├── prepare_for_chrome.sh # Chrome loading preparation script
├── start_ocr_safely.sh  # Safe OCR backend starter
├── safe_python.sh       # Safe Python script runner
└── README.md             # This file
```

### Browser Compatibility

- **Chrome**: Version 88+ (Manifest V3 support)
- **Edge**: Version 88+ (Chromium-based)
- **Other Chromium browsers**: With Manifest V3 support

## Development

### Prerequisites

- Chrome browser (version 88+)
- Basic knowledge of HTML, CSS, and JavaScript

### Local Development

1. Make changes to the extension files
2. Go to `chrome://extensions/`
3. Click the refresh icon on the extension card
4. Test your changes

### Debugging

- **Popup**: Right-click extension icon → "Inspect popup"
- **Background Script**: Go to `chrome://extensions/` → Click "service worker" link
- **Content Script**: Use browser DevTools on any webpage

## Error Handling

The extension handles various error scenarios:

- **Permission Denied**: User-friendly message when screen sharing is denied
- **No Source Found**: Handles cases where no screen source is available
- **Unsupported Browser**: Detects and reports browser compatibility issues
- **Recording Errors**: Graceful handling of MediaRecorder errors

## Privacy & Security

- **Local Processing**: All recording happens locally in your browser
- **No Data Collection**: No user data is collected or transmitted
- **Secure Permissions**: Only requests necessary permissions
- **Open Source**: Full source code is available for review

## Troubleshooting

### Common Issues

1. **"Permission denied" error**:
   - Make sure to allow screen sharing when prompted
   - Check that no other application is using screen capture

2. **"No recording data" error**:
   - Ensure you have sufficient disk space
   - Try reducing video quality settings

3. **Extension not loading**:
   - Verify all required files are present
   - Check that icons are in PNG format
   - Ensure manifest.json is valid

### Support

For issues or questions:
1. Check the browser console for error messages
2. Verify all files are present and properly formatted
3. Test with a fresh Chrome profile

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

---

**Note**: This extension is for educational and personal use. Make sure to comply with local laws and regulations regarding screen recording.
