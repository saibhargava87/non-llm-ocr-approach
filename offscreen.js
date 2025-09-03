/**
 * Screen Recorder Extension - Offscreen Document
 * Handles persistent recording that survives tab switches
 */

class OffscreenRecorder {
  constructor() {
    this.mediaRecorder = null;
    this.recordedChunks = [];
    this.recordingState = 'ready'; // ready, recording, paused, stopped
    this.recordingStartTime = null;
    this.recordingSettings = null;
    this.stream = null;
    this.timerInterval = null;

    this.init();
  }

  /**
   * Initialize the offscreen recorder
   */
  init() {
    this.bindEvents();
  }

  /**
   * Bind event listeners
   */
  bindEvents() {
    // Listen for messages from popup and background
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message, sender, sendResponse);
      return true; // Keep message channel open for async responses
    });
  }

  /**
   * Handle incoming messages
   */
  async handleMessage(message, sender, sendResponse) {
    try {
      switch (message.type) {
        case 'start-recording':
          await this.startRecording(message.settings);
          sendResponse({ success: true });
          break;
        
        case 'pause-recording':
          this.pauseRecording();
          sendResponse({ success: true });
          break;
        
        case 'resume-recording':
          this.resumeRecording();
          sendResponse({ success: true });
          break;
        
        case 'stop-recording':
          await this.stopRecording();
          sendResponse({ success: true });
          break;
        
        case 'get-recording-status':
          sendResponse({ 
            state: this.recordingState,
            startTime: this.recordingStartTime,
            fileSize: this.getCurrentFileSize()
          });
          break;
        
        default:
          sendResponse({ error: 'Unknown message type' });
      }
    } catch (error) {
      console.error('Error handling message:', error);
      this.notifyPopup('recording-error', { error: error.message });
      sendResponse({ error: error.message });
    }
  }

  /**
   * Start screen recording
   */
  async startRecording(settings) {
    try {
      if (this.recordingState !== 'ready') {
        throw new Error('Recording is already in progress');
      }

      this.recordingSettings = settings;
      this.recordedChunks = [];
      this.recordingStartTime = Date.now();

      // Request screen capture with getDisplayMedia
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          width: settings.width,
          height: settings.height,
          frameRate: settings.frameRate
        },
        audio: true
      });

      this.stream = stream;

      // Configure MediaRecorder options
      const options = {
        mimeType: this.getSupportedMimeType(),
        videoBitsPerSecond: this.getVideoBitrate(settings),
        audioBitsPerSecond: 128000
      };

      // Create MediaRecorder instance
      this.mediaRecorder = new MediaRecorder(stream, options);

      // Set up event handlers
      this.setupMediaRecorderEvents();

      // Start recording
      this.mediaRecorder.start(1000); // Collect data every second
      this.recordingState = 'recording';
      this.startTimer();

      // Notify popup
      this.notifyPopup('recording-started');

      // Handle stream end (user stops sharing)
      stream.getVideoTracks()[0].addEventListener('ended', () => {
        this.handleStreamEnded();
      });

    } catch (error) {
      console.error('Error starting recording:', error);
      this.recordingState = 'ready';
      this.notifyPopup('recording-error', { error: error.message });
      throw error;
    }
  }

  /**
   * Set up MediaRecorder event handlers
   */
  setupMediaRecorderEvents() {
    this.mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        this.recordedChunks.push(event.data);
        
        // Notify popup with current data size
        const totalSize = this.getCurrentFileSize();
        this.notifyPopup('recording-data', { size: totalSize });
      }
    };

    this.mediaRecorder.onstop = async () => {
      await this.processRecording();
    };

    this.mediaRecorder.onerror = (event) => {
      console.error('MediaRecorder error:', event.error);
      this.notifyPopup('recording-error', { error: event.error.message });
    };
  }

  /**
   * Process recorded data and create download
   */
  async processRecording() {
    try {
      if (this.recordedChunks.length === 0) {
        throw new Error('No recording data available');
      }

      // Create blob from recorded chunks
      const blob = new Blob(this.recordedChunks, {
        type: this.getSupportedMimeType()
      });

      // Generate filename with timestamp
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
      const filename = `screen-recording-${timestamp}.webm`;

      // Create download URL
      const url = URL.createObjectURL(blob);
      
      // Send blob data to background script for download
      const response = await chrome.runtime.sendMessage({
        type: 'download-recording',
        url: url,
        filename: filename,
        size: blob.size
      });

      if (!response.success) {
        throw new Error('Failed to download recording');
      }

      // Clean up
      URL.revokeObjectURL(url);
      this.cleanup();

      // Notify popup
      this.notifyPopup('recording-stopped', {
        filename: filename,
        size: blob.size
      });

    } catch (error) {
      console.error('Error processing recording:', error);
      this.notifyPopup('recording-error', { error: error.message });
      this.cleanup();
    }
  }

  /**
   * Handle stream ended (user stopped sharing)
   */
  handleStreamEnded() {
    if (this.recordingState === 'recording' || this.recordingState === 'paused') {
      this.stopRecording();
    }
  }

  /**
   * Clean up resources
   */
  cleanup() {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
    }
    
    this.mediaRecorder = null;
    this.recordedChunks = [];
    this.recordingState = 'ready';
    this.recordingStartTime = null;
    this.recordingSettings = null;
    this.stopTimer();
  }

  /**
   * Get supported MIME type for recording
   */
  getSupportedMimeType() {
    const types = [
      'video/webm;codecs=vp9',
      'video/webm;codecs=vp8',
      'video/webm',
      'video/mp4'
    ];

    for (const type of types) {
      if (MediaRecorder.isTypeSupported(type)) {
        return type;
      }
    }

    return 'video/webm'; // Fallback
  }

  /**
   * Get video bitrate based on quality settings
   */
  getVideoBitrate(settings) {
    const { width, height } = settings;
    const pixels = width * height;
    
    // Bitrate calculation based on resolution
    if (pixels >= 1920 * 1080) {
      return 5000000; // 5 Mbps for 1080p
    } else if (pixels >= 1280 * 720) {
      return 2500000; // 2.5 Mbps for 720p
    } else {
      return 1000000; // 1 Mbps for 480p
    }
  }

  /**
   * Get current file size
   */
  getCurrentFileSize() {
    return this.recordedChunks.reduce((sum, chunk) => sum + chunk.size, 0);
  }

  /**
   * Start recording timer
   */
  startTimer() {
    this.timerInterval = setInterval(() => {
      if (this.recordingStartTime) {
        const elapsed = Date.now() - this.recordingStartTime;
        this.notifyPopup('timer-update', { elapsed });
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
   * Pause recording
   */
  pauseRecording() {
    if (this.mediaRecorder && this.recordingState === 'recording') {
      this.mediaRecorder.pause();
      this.recordingState = 'paused';
      this.stopTimer();
      this.notifyPopup('recording-paused');
    }
  }

  /**
   * Resume recording
   */
  resumeRecording() {
    if (this.mediaRecorder && this.recordingState === 'paused') {
      this.mediaRecorder.resume();
      this.recordingState = 'recording';
      this.startTimer();
      this.notifyPopup('recording-resumed');
    }
  }

  /**
   * Stop recording
   */
  async stopRecording() {
    try {
      if (this.mediaRecorder && this.recordingState !== 'ready') {
        this.mediaRecorder.stop();
        this.recordingState = 'stopped';
      }
    } catch (error) {
      console.error('Error stopping recording:', error);
      this.notifyPopup('recording-error', { error: error.message });
      throw error;
    }
  }

  /**
   * Notify popup with message
   */
  notifyPopup(type, data = {}) {
    try {
      chrome.runtime.sendMessage({
        type: type,
        ...data
      });
    } catch (error) {
      console.error('Error notifying popup:', error);
    }
  }
}

// Initialize offscreen recorder
new OffscreenRecorder();
