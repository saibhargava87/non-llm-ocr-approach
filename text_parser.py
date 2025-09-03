#!/usr/bin/env python3
"""
Advanced Text Parser for OCR Output
Converts unstructured OCR text into structured events with timestamps
"""

import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

class OCRTextParser:
    def __init__(self):
        self.patterns = {
            'price': [
                r'\$\s*(\d+(?:\.\d{2})?)',  # $123.45 or $123
                r'MRP:\s*₹?\s*(\d+)',       # MRP: 379 or MRP: ₹379
                r'₹\s*(\d+)',               # ₹379
                r'(\d+)\s*USD',             # 123 USD
            ],
            'percentage': [
                r'(\d+)%\s*(off|discount|brightening|collagen)',  # 18% off, 20% Brightening
                r'(\d+)%',                  # Any percentage
            ],
            'product_name': [
                r'([A-Z][a-z]+(?:\s+[A-Z0-9%][a-z0-9%]*)*)\s+(?:Face|Serum|Cream|Sunscreen|SPF)',
                r'Minimalist\s+([^$\n]+?)(?:\s+\$|\s+MRP|$)',
                r'([A-Z][a-z]+(?:\s+[A-Za-z0-9%]+)*)\s+(?:tek|time|Add)',
            ],
            'actions': [
                r'add\s+cart',              # Add to cart
                r'buy\s+now',               # Buy now
                r'view\s+details',          # View details
                r'compare',                 # Compare
                r'wishlist',                # Add to wishlist
            ],
            'ratings': [
                r'(\d+(?:\.\d+)?)\s*(?:stars?|rating)',  # 4.5 stars
                r'(\d+(?:\.\d+)?)/5',       # 4.5/5
            ],
            'spf': [
                r'SPF\s*(\d+)',             # SPF 30
                r'PA\+{1,4}',               # PA+++
            ]
        }

    def extract_timestamps_from_frames(self, text: str, frame_interval: int = 30, fps: float = 30.0) -> List[str]:
        """Extract or generate timestamps based on frame information"""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        timestamps = []
        
        base_time = datetime.now()
        
        for i, line in enumerate(lines):
            # Calculate timestamp based on frame position
            frame_number = i * frame_interval
            seconds_elapsed = frame_number / fps
            timestamp = base_time + timedelta(seconds=seconds_elapsed)
            timestamps.append(timestamp.isoformat())
        
        return timestamps

    def extract_price(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract price information from text"""
        for pattern in self.patterns['price']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return {
                    'value': float(match.group(1)),
                    'currency': 'USD' if '$' in text else 'INR' if '₹' in text else 'USD',
                    'raw_text': match.group(0)
                }
        return None

    def extract_percentages(self, text: str) -> List[Dict[str, str]]:
        """Extract percentage information (discounts, ingredients, etc.)"""
        percentages = []
        for pattern in self.patterns['percentage']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                context = match.group(2) if len(match.groups()) > 1 else 'unknown'
                percentages.append({
                    'value': match.group(1) + '%',
                    'context': context,
                    'raw_text': match.group(0)
                })
        return percentages

    def extract_product_name(self, text: str) -> Optional[str]:
        """Extract product name from text"""
        for pattern in self.patterns['product_name']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                product_name = match.group(1).strip()
                # Clean up the product name
                product_name = re.sub(r'\s+', ' ', product_name)
                return product_name
        
        # Fallback: extract first meaningful sequence of words
        words = re.findall(r'[A-Z][a-z]+', text)
        if len(words) >= 2:
            return ' '.join(words[:3])
        
        return "Unknown Product"

    def extract_actions(self, text: str) -> List[str]:
        """Extract user actions from text"""
        actions = []
        for pattern in self.patterns['actions']:
            if re.search(pattern, text, re.IGNORECASE):
                actions.append(pattern.replace(r'\s+', ' ').replace('\\', ''))
        return actions

    def classify_event_type(self, text: str, actions: List[str]) -> str:
        """Classify the type of event based on text content"""
        text_lower = text.lower()
        
        if actions:
            if 'add cart' in ' '.join(actions):
                return 'add_to_cart'
            elif 'buy now' in ' '.join(actions):
                return 'purchase_intent'
            elif 'compare' in ' '.join(actions):
                return 'comparison'
            elif 'wishlist' in ' '.join(actions):
                return 'wishlist'
        
        if 'mrp' in text_lower or '$' in text or '₹' in text:
            return 'price_view'
        elif 'spf' in text_lower or 'sunscreen' in text_lower:
            return 'product_view'
        elif '%' in text and ('off' in text_lower or 'discount' in text_lower):
            return 'discount_view'
        else:
            return 'content_view'

    def parse_line(self, line: str, timestamp: str) -> Dict[str, Any]:
        """Parse a single line of OCR text into a structured event"""
        event = {
            'timestamp': timestamp,
            'raw_text': line,
            'confidence': 0.8  # Default confidence
        }

        # Extract product information
        event['product_name'] = self.extract_product_name(line)
        
        # Extract price information
        price_info = self.extract_price(line)
        if price_info:
            event['price'] = price_info
        
        # Extract percentages
        percentages = self.extract_percentages(line)
        if percentages:
            event['percentages'] = percentages
        
        # Extract actions
        actions = self.extract_actions(line)
        if actions:
            event['actions'] = actions
        
        # Classify event type
        event['event_type'] = self.classify_event_type(line, actions)
        
        # Extract additional metadata
        if 'customers who bought' in line.lower():
            event['recommendation_type'] = 'cross_sell'
        
        if re.search(r'(\d+)\s+United', line):
            match = re.search(r'(\d+)\s+United', line)
            event['quantity_sold'] = int(match.group(1))

        return event

    def parse_text(self, raw_text: str, frame_interval: int = 30, fps: float = 30.0) -> List[Dict[str, Any]]:
        """Parse complete OCR text into structured events"""
        lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
        timestamps = self.extract_timestamps_from_frames(raw_text, frame_interval, fps)
        
        events = []
        
        for i, line in enumerate(lines):
            timestamp = timestamps[i] if i < len(timestamps) else datetime.now().isoformat()
            event = self.parse_line(line, timestamp)
            events.append(event)
        
        return events

    def generate_summary(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics from parsed events"""
        summary = {
            'total_events': len(events),
            'event_types': {},
            'products_viewed': set(),
            'price_range': {'min': None, 'max': None},
            'actions_performed': [],
            'session_duration': None
        }
        
        prices = []
        
        for event in events:
            # Count event types
            event_type = event.get('event_type', 'unknown')
            summary['event_types'][event_type] = summary['event_types'].get(event_type, 0) + 1
            
            # Collect products
            product_name = event.get('product_name')
            if product_name and product_name != "Unknown Product":
                summary['products_viewed'].add(product_name)
            
            # Collect prices
            if 'price' in event:
                prices.append(event['price']['value'])
            
            # Collect actions
            if 'actions' in event:
                summary['actions_performed'].extend(event['actions'])
        
        # Calculate price range
        if prices:
            summary['price_range']['min'] = min(prices)
            summary['price_range']['max'] = max(prices)
        
        # Convert set to list for JSON serialization
        summary['products_viewed'] = list(summary['products_viewed'])
        summary['unique_products'] = len(summary['products_viewed'])
        
        # Calculate session duration
        if events:
            first_time = datetime.fromisoformat(events[0]['timestamp'])
            last_time = datetime.fromisoformat(events[-1]['timestamp'])
            duration = last_time - first_time
            summary['session_duration'] = str(duration)
        
        return summary

def main():
    """Test the parser with sample data"""
    sample_text = """
Hyphen 18% Brightening 20% Collagen Face Serum tek 120 time Add cart
Customers who bought Minimalist Sunscreen SPF 50 PA+++ Clinically Tested 26343 United $379 MRP:
Brightening Face Serum 30ml bottle view details
Compare products wishlist
Buy now $25.99 USD special offer 40% off
"""
    
    parser = OCRTextParser()
    events = parser.parse_text(sample_text)
    summary = parser.generate_summary(events)
    
    print("=== Structured Events ===")
    for event in events:
        print(json.dumps(event, indent=2))
        print("-" * 50)
    
    print("\n=== Summary ===")
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
