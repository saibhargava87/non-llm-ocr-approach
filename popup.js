/**
 * Screen Recorder Extension - Popup Script
 * Handles UI interactions and communicates with background script
 */

class ScreenRecorderPopup {
  constructor() {
    this.elements = {
      startBtn: document.getElementById('startBtn'),
      pauseBtn: document.getElementById('pauseBtn'),
      resumeBtn: document.getElementById('resumeBtn'),
      stopBtn: document.getElementById('stopBtn'),
      statusDot: document.getElementById('statusDot'),
      statusText: document.getElementById('statusText'),
      recordingInfo: document.getElementById('recordingInfo'),
      timerValue: document.getElementById('timerValue'),
      fileSize: document.getElementById('fileSize'),
      errorMessage: document.getElementById('errorMessage'),
      successMessage: document.getElementById('successMessage'),
      videoQuality: document.getElementById('videoQuality'),
      frameRate: document.getElementById('frameRate'),
      uploadVideoBtn: document.getElementById('uploadVideoBtn'),
      videoFileInput: document.getElementById('videoFileInput'),
      ocrSettings: document.getElementById('ocrSettings'),
      frameInterval: document.getElementById('frameInterval'),
      extractTextBtn: document.getElementById('extractTextBtn'),
      ocrResults: document.getElementById('ocrResults'),
      textPreview: document.getElementById('textPreview'),
      copyTextBtn: document.getElementById('copyTextBtn'),
      downloadTextBtn: document.getElementById('downloadTextBtn'),
      downloadWorkflowBtn: document.getElementById('downloadWorkflowBtn'),
      downloadStructuredBtn: document.getElementById('downloadStructuredBtn')
    };

    this.recordingState = 'ready'; // ready, recording, paused, stopped
    this.startTime = null;
    this.timerInterval = null;
    this.recordingData = null;
    this.selectedFile = null;
    this.extractedText = null;
    this.ocrApiUrl = 'http://localhost:5001'; // OCR backend URL

    this.init();
  }

  /**
   * Initialize the popup
   */
  init() {
    this.bindEvents();
    this.loadSettings();
    this.updateUI();
    this.checkRecordingStatus();
  }

  /**
   * Bind event listeners
   */
  bindEvents() {
    this.elements.startBtn.addEventListener('click', () => this.startRecording());
    this.elements.pauseBtn.addEventListener('click', () => this.pauseRecording());
    this.elements.resumeBtn.addEventListener('click', () => this.resumeRecording());
    this.elements.stopBtn.addEventListener('click', () => this.stopRecording());
    
    this.elements.videoQuality.addEventListener('change', () => this.saveSettings());
    this.elements.frameRate.addEventListener('change', () => this.saveSettings());
    
    // OCR event listeners
    this.elements.uploadVideoBtn.addEventListener('click', () => this.elements.videoFileInput.click());
    this.elements.videoFileInput.addEventListener('change', (e) => this.handleFileSelect(e));
    this.elements.extractTextBtn.addEventListener('click', () => this.extractTextFromVideo());
    this.elements.copyTextBtn.addEventListener('click', () => this.copyTextToClipboard());
    this.elements.downloadTextBtn.addEventListener('click', () => this.downloadText());
    this.elements.downloadWorkflowBtn.addEventListener('click', () => this.downloadWorkflow());
    this.elements.downloadStructuredBtn.addEventListener('click', () => this.downloadStructured());

    // Listen for messages from background/offscreen
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message);
    });
  }

  /**
   * Handle messages from background/offscreen
   */
  handleMessage(message) {
    switch (message.type) {
      case 'recording-started':
        this.recordingState = 'recording';
        this.startTime = Date.now();
        this.startTimer();
        this.updateUI();
        this.showSuccess('Recording started successfully!');
        break;
      
      case 'recording-paused':
        this.recordingState = 'paused';
        this.stopTimer();
        this.updateUI();
        this.showSuccess('Recording paused');
        break;
      
      case 'recording-resumed':
        this.recordingState = 'recording';
        this.startTimer();
        this.updateUI();
        this.showSuccess('Recording resumed');
        break;
      
      case 'recording-stopped':
        this.recordingState = 'ready';
        this.stopTimer();
        this.updateUI();
        this.showSuccess(`Recording saved as ${message.filename}!`);
        break;
      
      case 'recording-error':
        this.recordingState = 'ready';
        this.stopTimer();
        this.updateUI();
        this.showError(message.error || 'An error occurred during recording');
        break;
      
      case 'recording-data':
        this.updateFileSize(message.size);
        break;
      
      case 'timer-update':
        this.elements.timerValue.textContent = this.formatTime(message.elapsed);
        break;
    }
  }

  /**
   * Start screen recording
   */
  async startRecording() {
    try {
      this.showError(''); // Clear any previous errors
      
      const settings = this.getSettings();
      
      // Send message to background script to start recording in offscreen document
      const response = await chrome.runtime.sendMessage({
        type: 'start-recording',
        settings: settings
      });

      if (!response.success) {
        throw new Error('Failed to start recording');
      }

    } catch (error) {
      console.error('Error starting recording:', error);
      this.showError(this.getErrorMessage(error));
    }
  }

  /**
   * Pause recording
   */
  async pauseRecording() {
    try {
      await chrome.runtime.sendMessage({ type: 'pause-recording' });
    } catch (error) {
      console.error('Error pausing recording:', error);
      this.showError('Failed to pause recording');
    }
  }

  /**
   * Resume recording
   */
  async resumeRecording() {
    try {
      await chrome.runtime.sendMessage({ type: 'resume-recording' });
    } catch (error) {
      console.error('Error resuming recording:', error);
      this.showError('Failed to resume recording');
    }
  }

  /**
   * Stop recording
   */
  async stopRecording() {
    try {
      await chrome.runtime.sendMessage({ type: 'stop-recording' });
    } catch (error) {
      console.error('Error stopping recording:', error);
      this.showError('Failed to stop recording');
    }
  }

  /**
   * Update UI based on current state
   */
  updateUI() {
    const { startBtn, pauseBtn, resumeBtn, stopBtn, statusDot, statusText, recordingInfo } = this.elements;

    // Reset all buttons
    [startBtn, pauseBtn, resumeBtn, stopBtn].forEach(btn => {
      btn.disabled = false;
    });

    // Update button states based on recording state
    switch (this.recordingState) {
      case 'ready':
        startBtn.disabled = false;
        pauseBtn.disabled = true;
        resumeBtn.disabled = true;
        stopBtn.disabled = true;
        recordingInfo.style.display = 'none';
        break;
      
      case 'recording':
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        resumeBtn.disabled = true;
        stopBtn.disabled = false;
        recordingInfo.style.display = 'block';
        break;
      
      case 'paused':
        startBtn.disabled = true;
        pauseBtn.disabled = true;
        resumeBtn.disabled = false;
        stopBtn.disabled = false;
        recordingInfo.style.display = 'block';
        break;
      
      case 'stopped':
        startBtn.disabled = false;
        pauseBtn.disabled = true;
        resumeBtn.disabled = true;
        stopBtn.disabled = true;
        recordingInfo.style.display = 'none';
        break;
    }

    // Update status indicator
    statusDot.className = 'status-dot';
    switch (this.recordingState) {
      case 'recording':
        statusDot.classList.add('recording');
        statusText.textContent = 'Recording';
        break;
      case 'paused':
        statusDot.classList.add('paused');
        statusText.textContent = 'Paused';
        break;
      default:
        statusText.textContent = 'Ready';
    }
  }

  /**
   * Start recording timer
   */
  startTimer() {
    this.timerInterval = setInterval(() => {
      if (this.startTime) {
        const elapsed = Date.now() - this.startTime;
        this.elements.timerValue.textContent = this.formatTime(elapsed);
      }
    }, 1000);
  }

  /**
   * Stop recording timer
   */
  stopTimer() {
    if (this.timerInterval) {
      clearInterval(this.timerInterval);
      this.timerInterval = null;
    }
  }

  /**
   * Format time in HH:MM:SS format
   */
  formatTime(milliseconds) {
    const seconds = Math.floor(milliseconds / 1000);
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }

  /**
   * Update file size display
   */
  updateFileSize(sizeInBytes) {
    const sizeInMB = (sizeInBytes / (1024 * 1024)).toFixed(2);
    this.elements.fileSize.textContent = `${sizeInMB} MB`;
  }

  /**
   * Show error message
   */
  showError(message) {
    this.elements.errorMessage.textContent = message;
    this.elements.errorMessage.style.display = message ? 'block' : 'none';
    this.elements.successMessage.style.display = 'none';
  }

  /**
   * Show success message
   */
  showSuccess(message) {
    this.elements.successMessage.textContent = message;
    this.elements.successMessage.style.display = 'block';
    this.elements.errorMessage.style.display = 'none';
    
    // Auto-hide success message after 3 seconds
    setTimeout(() => {
      this.elements.successMessage.style.display = 'none';
    }, 3000);
  }

  /**
   * Get error message from error object
   */
  getErrorMessage(error) {
    if (error.name === 'NotAllowedError') {
      return 'Screen recording permission denied. Please allow screen sharing.';
    } else if (error.name === 'NotFoundError') {
      return 'No screen capture source found.';
    } else if (error.name === 'NotSupportedError') {
      return 'Screen recording is not supported on this device.';
    } else if (error.name === 'NotReadableError') {
      return 'Screen capture source is already in use.';
    } else {
      return error.message || 'An unexpected error occurred.';
    }
  }

  /**
   * Get current settings
   */
  getSettings() {
    const quality = this.elements.videoQuality.value;
    const frameRate = parseInt(this.elements.frameRate.value);

    const qualitySettings = {
      high: { width: 1920, height: 1080 },
      medium: { width: 1280, height: 720 },
      low: { width: 854, height: 480 }
    };

    return {
      ...qualitySettings[quality],
      frameRate: frameRate
    };
  }

  /**
   * Load settings from storage
   */
  async loadSettings() {
    try {
      const result = await chrome.storage.sync.get(['videoQuality', 'frameRate']);
      
      if (result.videoQuality) {
        this.elements.videoQuality.value = result.videoQuality;
      }
      
      if (result.frameRate) {
        this.elements.frameRate.value = result.frameRate;
      }
    } catch (error) {
      console.error('Error loading settings:', error);
    }
  }

  /**
   * Save settings to storage
   */
  async saveSettings() {
    try {
      await chrome.storage.sync.set({
        videoQuality: this.elements.videoQuality.value,
        frameRate: this.elements.frameRate.value
      });
    } catch (error) {
      console.error('Error saving settings:', error);
    }
  }

  /**
   * Check current recording status
   */
  async checkRecordingStatus() {
    try {
      const response = await chrome.runtime.sendMessage({ type: 'get-recording-status' });
      if (response && response.state) {
        this.recordingState = response.state;
        if (response.startTime) {
          this.startTime = response.startTime;
          this.startTimer();
        }
        this.updateUI();
      }
    } catch (error) {
      console.error('Error checking recording status:', error);
    }
  }

  /**
   * Handle file selection for OCR
   */
  handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
      this.selectedFile = file;
      this.elements.ocrSettings.style.display = 'block';
      this.elements.ocrResults.style.display = 'none';
      this.showSuccess(`Video selected: ${file.name}`);
    }
  }

  /**
   * Extract text from video using OCR API
   */
  async extractTextFromVideo() {
    if (!this.selectedFile) {
      this.showError('Please select a video file first');
      return;
    }

    try {
      this.setLoadingState(true);
      this.showError(''); // Clear any previous errors

      const formData = new FormData();
      formData.append('video', this.selectedFile);
      formData.append('frame_interval', this.elements.frameInterval.value);
      formData.append('include_timestamps', 'false');
      formData.append('structured_output', 'true');

      const response = await fetch(`${this.ocrApiUrl}/extract-text`, {
        method: 'POST',
        body: formData
      });

      const result = await response.json();

      if (result.success) {
        this.extractedText = result.text;
        this.displayExtractedText(result);
        this.showSuccess(`Text extracted successfully! ${result.metadata.word_count} words found.`);
      } else {
        throw new Error(result.error || 'Failed to extract text');
      }

    } catch (error) {
      console.error('Error extracting text:', error);
      this.showError(`OCR Error: ${error.message}`);
    } finally {
      this.setLoadingState(false);
    }
  }

  /**
   * Display extracted text in the UI
   */
  displayExtractedText(result) {
    const textPreview = this.elements.textPreview;
    const ocrResults = this.elements.ocrResults;
    
    // Clear previous content
    textPreview.innerHTML = '';
    
    // Display structured data if available
    if (result.structured_data && result.structured_data.events) {
      this.displayStructuredData(result);
    } else {
      // Fallback to plain text display
      textPreview.textContent = result.text;
      
      // Add metadata to the preview
      const metadata = result.metadata;
      const metadataText = `\n\n--- Metadata ---\nWords: ${metadata.word_count}\nFrames processed: ${metadata.processed_frames}\nDuration: ${metadata.duration.toFixed(2)}s\nFPS: ${metadata.fps.toFixed(2)}`;
      textPreview.textContent += metadataText;
    }
    
    // Show the results section
    ocrResults.style.display = 'block';
  }

  displayStructuredData(result) {
    const textPreview = this.elements.textPreview;
    const structuredData = result.structured_data;
    
    // Create structured display
    const container = document.createElement('div');
    container.className = 'structured-text-container';
    
    // Add summary section
    if (structuredData.summary) {
      const summaryDiv = document.createElement('div');
      summaryDiv.className = 'text-summary';
      summaryDiv.innerHTML = `
        <h4>📊 Session Summary</h4>
        <div class="summary-stats">
          <div class="stat-item">
            <span class="stat-label">Total Events:</span>
            <span class="stat-value">${structuredData.summary.total_events}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Unique Products:</span>
            <span class="stat-value">${structuredData.summary.unique_products}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Session Duration:</span>
            <span class="stat-value">${structuredData.summary.session_duration || 'N/A'}</span>
          </div>
        </div>
      `;
      container.appendChild(summaryDiv);
    }
    
    // Add events section with limited display
    const eventsDiv = document.createElement('div');
    eventsDiv.className = 'text-events';
    eventsDiv.innerHTML = '<h4>🎬 Recent Events</h4>';
    
    const eventsList = document.createElement('div');
    eventsList.className = 'events-list';
    
    // Show first 10 events
    const events = structuredData.events.slice(0, 10);
    events.forEach(event => {
      const eventDiv = document.createElement('div');
      eventDiv.className = 'event-item';
      
      const timestamp = new Date(event.timestamp).toLocaleTimeString();
      const eventTypeIcon = this.getEventTypeIcon(event.event_type);
      
      eventDiv.innerHTML = `
        <div class="event-header">
          <span class="event-icon">${eventTypeIcon}</span>
          <span class="event-time">${timestamp}</span>
          <span class="event-product">${event.product_name}</span>
        </div>
        <div class="event-details">
          ${event.price ? `<span class="event-price">💰 ${event.price.currency} ${event.price.value}</span>` : ''}
          ${event.percentages ? event.percentages.map(p => `<span class="event-percentage">🏷️ ${p.value}</span>`).join(' ') : ''}
        </div>
      `;
      
      eventsList.appendChild(eventDiv);
    });
    
    if (structuredData.events.length > 10) {
      const moreDiv = document.createElement('div');
      moreDiv.className = 'more-events';
      moreDiv.textContent = `... and ${structuredData.events.length - 10} more events`;
      eventsList.appendChild(moreDiv);
    }
    
    eventsDiv.appendChild(eventsList);
    container.appendChild(eventsDiv);
    
    // Add raw text toggle
    const rawTextDiv = document.createElement('div');
    rawTextDiv.className = 'raw-text-section';
    rawTextDiv.innerHTML = `
      <button class="toggle-raw-btn btn btn-secondary" style="margin-top: 15px;">
        📄 Show Raw Text
      </button>
      <div class="raw-text-content" style="display: none; margin-top: 10px;">
        <pre style="background: #f8f9fa; padding: 10px; border-radius: 5px; font-size: 12px; max-height: 200px; overflow-y: auto;">${result.text}</pre>
      </div>
    `;
    
    // Add click handler for toggle button
    const toggleBtn = rawTextDiv.querySelector('.toggle-raw-btn');
    const rawContent = rawTextDiv.querySelector('.raw-text-content');
    toggleBtn.addEventListener('click', () => {
      if (rawContent.style.display === 'none') {
        rawContent.style.display = 'block';
        toggleBtn.textContent = '📄 Hide Raw Text';
      } else {
        rawContent.style.display = 'none';
        toggleBtn.textContent = '📄 Show Raw Text';
      }
    });
    
    container.appendChild(rawTextDiv);
    textPreview.appendChild(container);
    
    // Store both structured and raw text for download
    this.extractedText = result.text;
    this.structuredData = structuredData;
    this.workflowUrl = result.workflow_download_url;
    this.workflowSummary = result.workflow_summary;
    
    // Show additional download buttons
    if (result.workflow_download_url) {
      this.elements.downloadWorkflowBtn.style.display = 'inline-block';
    }
    if (result.structured_download_url) {
      this.elements.downloadStructuredBtn.style.display = 'inline-block';
    }
  }
  
  getEventTypeIcon(type) {
    const icons = {
      'add_to_cart': '🛒',
      'purchase_intent': '💳',
      'price_view': '💰',
      'product_view': '👁️',
      'discount_view': '🏷️',
      'comparison': '⚖️',
      'wishlist': '❤️',
      'content_view': '📖'
    };
    return icons[type] || '📄';
  }

  /**
   * Copy extracted text to clipboard
   */
  async copyTextToClipboard() {
    if (!this.extractedText) {
      this.showError('No text to copy');
      return;
    }

    try {
      await navigator.clipboard.writeText(this.extractedText);
      this.showSuccess('Text copied to clipboard!');
    } catch (error) {
      console.error('Error copying text:', error);
      this.showError('Failed to copy text to clipboard');
    }
  }

  /**
   * Download extracted text as file
   */
  downloadText() {
    if (!this.extractedText) {
      this.showError('No text to download');
      return;
    }

    try {
      const blob = new Blob([this.extractedText], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `extracted_text_${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      
      this.showSuccess('Text file downloaded!');
    } catch (error) {
      console.error('Error downloading text:', error);
      this.showError('Failed to download text file');
    }
  }

  /**
   * Download workflow as a file
   */
  downloadWorkflow() {
    if (!this.workflowUrl) {
      this.showError('No workflow available to download');
      return;
    }

    try {
      // Create download link
      const a = document.createElement('a');
      a.href = this.workflowUrl;
      a.download = '';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);

      this.showSuccess('Workflow downloaded successfully!');
    } catch (error) {
      console.error('Error downloading workflow:', error);
      this.showError('Failed to download workflow');
    }
  }

  /**
   * Download structured JSON data as a file
   */
  downloadStructured() {
    if (!this.structuredData) {
      this.showError('No structured data available to download');
      return;
    }

    try {
      const jsonString = JSON.stringify(this.structuredData, null, 2);
      const blob = new Blob([jsonString], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
      const filename = `ocr_structured_data_${timestamp}.json`;

      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      this.showSuccess('JSON data downloaded successfully!');
    } catch (error) {
      console.error('Error downloading JSON:', error);
      this.showError('Failed to download JSON data');
    }
  }



  /**
   * Set loading state for OCR operations
   */
  setLoadingState(loading) {
    const elements = [
      this.elements.extractTextBtn,
      this.elements.uploadVideoBtn
    ];

    elements.forEach(element => {
      if (loading) {
        element.classList.add('loading');
        element.disabled = true;
      } else {
        element.classList.remove('loading');
        element.disabled = false;
      }
    });
  }
}

// Initialize popup when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new ScreenRecorderPopup();
});
