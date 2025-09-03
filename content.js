/**
 * Screen Recorder Extension - Content Script
 * Provides additional functionality and UI enhancements
 */

class ScreenRecorderContent {
  constructor() {
    this.isRecording = false;
    this.recordingIndicator = null;
    this.init();
  }

  /**
   * Initialize content script
   */
  init() {
    this.bindEvents();
    this.createRecordingIndicator();
  }

  /**
   * Bind event listeners
   */
  bindEvents() {
    // Listen for messages from background script
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message, sender, sendResponse);
    });

    // Handle page visibility changes
    document.addEventListener('visibilitychange', () => {
      this.handleVisibilityChange();
    });

    // Handle page unload
    window.addEventListener('beforeunload', () => {
      this.handlePageUnload();
    });
  }

  /**
   * Handle incoming messages
   */
  handleMessage(message, sender, sendResponse) {
    switch (message.type) {
      case 'recording-started':
        this.showRecordingIndicator();
        break;
      
      case 'recording-stopped':
      case 'recording-error':
        this.hideRecordingIndicator();
        break;
      
      case 'recording-paused':
        this.updateRecordingIndicator('paused');
        break;
      
      case 'recording-resumed':
        this.updateRecordingIndicator('recording');
        break;
    }
  }

  /**
   * Create recording indicator element
   */
  createRecordingIndicator() {
    this.recordingIndicator = document.createElement('div');
    this.recordingIndicator.id = 'screen-recorder-indicator';
    this.recordingIndicator.innerHTML = `
      <div class="recording-indicator-content">
        <div class="recording-dot"></div>
        <span class="recording-text">Recording Screen</span>
        <button class="recording-stop-btn" title="Stop Recording">⏹️</button>
      </div>
    `;

    // Add styles
    const style = document.createElement('style');
    style.textContent = `
      #screen-recorder-indicator {
        position: fixed;
        top: 20px;
        right: 20px;
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 12px 16px;
        border-radius: 8px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 14px;
        z-index: 2147483647;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        display: none;
        transition: all 0.3s ease;
      }

      .recording-indicator-content {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .recording-dot {
        width: 8px;
        height: 8px;
        background: #ef4444;
        border-radius: 50%;
        animation: pulse 1s infinite;
      }

      .recording-dot.paused {
        background: #f59e0b;
        animation: none;
      }

      @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
      }

      .recording-text {
        font-weight: 500;
        white-space: nowrap;
      }

      .recording-stop-btn {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        padding: 4px;
        border-radius: 4px;
        font-size: 16px;
        transition: background-color 0.2s ease;
      }

      .recording-stop-btn:hover {
        background: rgba(255, 255, 255, 0.1);
      }

      #screen-recorder-indicator.show {
        display: block;
        animation: slideIn 0.3s ease;
      }

      #screen-recorder-indicator.hide {
        animation: slideOut 0.3s ease;
      }

      @keyframes slideIn {
        from {
          transform: translateX(100%);
          opacity: 0;
        }
        to {
          transform: translateX(0);
          opacity: 1;
        }
      }

      @keyframes slideOut {
        from {
          transform: translateX(0);
          opacity: 1;
        }
        to {
          transform: translateX(100%);
          opacity: 0;
        }
      }
    `;

    document.head.appendChild(style);
    document.body.appendChild(this.recordingIndicator);

    // Add click handler for stop button
    const stopBtn = this.recordingIndicator.querySelector('.recording-stop-btn');
    stopBtn.addEventListener('click', () => {
      this.stopRecording();
    });
  }

  /**
   * Show recording indicator
   */
  showRecordingIndicator() {
    if (this.recordingIndicator) {
      this.recordingIndicator.classList.remove('hide');
      this.recordingIndicator.classList.add('show');
      this.isRecording = true;
    }
  }

  /**
   * Hide recording indicator
   */
  hideRecordingIndicator() {
    if (this.recordingIndicator) {
      this.recordingIndicator.classList.remove('show');
      this.recordingIndicator.classList.add('hide');
      this.isRecording = false;
      
      // Remove element after animation
      setTimeout(() => {
        if (this.recordingIndicator && this.recordingIndicator.parentNode) {
          this.recordingIndicator.parentNode.removeChild(this.recordingIndicator);
        }
      }, 300);
    }
  }

  /**
   * Update recording indicator state
   */
  updateRecordingIndicator(state) {
    if (this.recordingIndicator) {
      const dot = this.recordingIndicator.querySelector('.recording-dot');
      const text = this.recordingIndicator.querySelector('.recording-text');
      
      if (state === 'paused') {
        dot.classList.add('paused');
        text.textContent = 'Recording Paused';
      } else if (state === 'recording') {
        dot.classList.remove('paused');
        text.textContent = 'Recording Screen';
      }
    }
  }

  /**
   * Stop recording
   */
  stopRecording() {
    chrome.runtime.sendMessage({ type: 'stop-recording' });
  }

  /**
   * Handle page visibility change
   */
  handleVisibilityChange() {
    if (document.hidden && this.isRecording) {
      // Page is hidden, could pause recording or show notification
      console.log('Page hidden during recording');
    } else if (!document.hidden && this.isRecording) {
      // Page is visible again
      console.log('Page visible during recording');
    }
  }

  /**
   * Handle page unload
   */
  handlePageUnload() {
    if (this.isRecording) {
      // Notify background script that page is unloading
      chrome.runtime.sendMessage({ type: 'page-unloading' });
    }
  }

  /**
   * Clean up resources
   */
  cleanup() {
    this.hideRecordingIndicator();
  }
}

// Initialize content script
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    new ScreenRecorderContent();
  });
} else {
  new ScreenRecorderContent();
}
