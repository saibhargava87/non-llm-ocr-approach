/**
 * Screen Recorder Extension - Background Service Worker
 * Manages offscreen document for persistent recording
 */

class ScreenRecorderBackground {
  constructor() {
    this.offscreenDocumentId = null;
    this.init();
  }

  /**
   * Initialize the background service worker
   */
  init() {
    this.bindEvents();
  }

  /**
   * Bind event listeners
   */
  bindEvents() {
    // Handle extension installation
    chrome.runtime.onInstalled.addListener(() => {
      this.onInstalled();
    });

    // Listen for messages from popup and content scripts
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message, sender, sendResponse);
      return true;
    });
  }

  /**
   * Handle extension installation
   */
  onInstalled() {
    console.log('Screen Recorder extension installed');
    
    // Set default settings
    chrome.storage.sync.set({
      videoQuality: 'medium',
      frameRate: 30
    });
  }

  /**
   * Handle incoming messages
   */
  async handleMessage(message, sender, sendResponse) {
    try {
      switch (message.type) {
        case 'start-recording':
          await this.ensureOffscreenDocument();
          await this.sendToOffscreen(message);
          sendResponse({ success: true });
          break;
        
        case 'pause-recording':
        case 'resume-recording':
        case 'stop-recording':
          await this.sendToOffscreen(message);
          sendResponse({ success: true });
          break;
        
        case 'get-recording-status':
          const status = await this.sendToOffscreen(message);
          sendResponse(status);
          break;
        
        case 'download-recording':
          await this.handleDownload(message);
          sendResponse({ success: true });
          break;
        
        case 'page-unloading':
          // Handle page unload during recording
          console.log('Page unloading during recording');
          break;
        
        default:
          console.log('Unknown message type:', message.type);
          sendResponse({ error: 'Unknown message type' });
      }
    } catch (error) {
      console.error('Error handling message:', error);
      sendResponse({ error: error.message });
    }
  }

  /**
   * Ensure offscreen document exists
   */
  async ensureOffscreenDocument() {
    if (this.offscreenDocumentId) {
      // Check if the offscreen document still exists
      try {
        await chrome.offscreen.hasDocument();
        return;
      } catch (error) {
        // Document doesn't exist, create a new one
        this.offscreenDocumentId = null;
      }
    }

    // Create offscreen document
    try {
      await chrome.offscreen.createDocument({
        url: 'offscreen.html',
        reasons: ['USER_MEDIA'],
        justification: 'Screen recording requires persistent MediaRecorder context'
      });
      
      this.offscreenDocumentId = 'offscreen-document';
      console.log('Offscreen document created');
    } catch (error) {
      console.error('Error creating offscreen document:', error);
      throw error;
    }
  }

  /**
   * Send message to offscreen document
   */
  async sendToOffscreen(message) {
    try {
      const response = await chrome.runtime.sendMessage(message);
      return response;
    } catch (error) {
      console.error('Error sending message to offscreen:', error);
      throw error;
    }
  }

  /**
   * Handle download of recording
   */
  async handleDownload(message) {
    try {
      const { url, filename, size } = message;
      
      // Use chrome.downloads API to save the file
      await chrome.downloads.download({
        url: url,
        filename: filename,
        saveAs: true
      });
      
      console.log(`Recording downloaded: ${filename} (${size} bytes)`);
    } catch (error) {
      console.error('Error downloading recording:', error);
      throw error;
    }
  }

  /**
   * Close offscreen document
   */
  async closeOffscreenDocument() {
    if (this.offscreenDocumentId) {
      try {
        await chrome.offscreen.closeDocument();
        this.offscreenDocumentId = null;
        console.log('Offscreen document closed');
      } catch (error) {
        console.error('Error closing offscreen document:', error);
      }
    }
  }
}

// Initialize background service worker
new ScreenRecorderBackground();
