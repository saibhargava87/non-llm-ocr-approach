#!/usr/bin/env python3
"""
Workflow Parser for OCR Text
Converts unstructured OCR text into structured workflow data with timestamps
"""

import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

def parse_logs_to_workflow(logs, base_timestamp=None):
    """
    Parse unstructured logs into structured workflow data
    
    Args:
        logs (List[str]): List of log entries/text lines
        base_timestamp (datetime): Base timestamp for workflow (defaults to now)
    
    Returns:
        Dict: Structured workflow data with steps and timestamps
    """
    if base_timestamp is None:
        base_timestamp = datetime.now()
    
    workflow = {
        "workflow_id": f"workflow_{base_timestamp.strftime('%Y%m%d_%H%M%S')}",
        "created_at": base_timestamp.isoformat(),
        "total_steps": len(logs),
        "steps": []
    }
    
    # Define action patterns with more comprehensive matching
    action_patterns = {
        "click": r"(click on|clicked|tap|tapped|press|pressed|hit|hitting)",
        "enter": r"(enter|input|type|typing|fill|filling|write|writing)",
        "select": r"(select|choose|pick|picking|option|dropdown)",
        "navigate": r"(navigate|go to|open|visit|browse|browsing)",
        "scroll": r"(scroll|scrolling|swipe|swiping|move|moving)",
        "search": r"(search|searching|find|finding|look|looking)",
        "upload": r"(upload|uploading|attach|attaching|browse|browsing)",
        "download": r"(download|downloading|save|saving|export|exporting)",
        "submit": r"(submit|submitting|send|sending|post|posting)",
        "cancel": r"(cancel|canceling|close|closing|exit|exiting)",
        "confirm": r"(confirm|confirming|accept|accepting|ok|okay)",
        "delete": r"(delete|deleting|remove|removing|clear|clearing)"
    }
    
    # Define target extraction patterns
    target_patterns = [
        r"(on|to|into|open|visit|browse|select|choose|pick)\s+(.*?)(?:\s|$)",
        r"(button|link|field|form|page|menu|tab|option)\s+(.*?)(?:\s|$)",
        r"(click|tap|press|hit)\s+(.*?)(?:\s|$)"
    ]
    
    for i, log in enumerate(logs, start=1):
        if not log.strip():
            continue
            
        log_lower = log.lower().strip()
        
        # Create step with timestamp
        step_timestamp = base_timestamp + timedelta(seconds=i-1)
        
        step = {
            "step_number": i,
            "timestamp": step_timestamp.isoformat(),
            "raw_text": log.strip(),
            "action": "unknown",
            "target": None,
            "confidence": 0.0,
            "context": {}
        }
        
        # Detect action type
        best_match = None
        best_score = 0
        
        for action, pattern in action_patterns.items():
            matches = re.findall(pattern, log_lower)
            if matches:
                # Calculate confidence based on match quality
                confidence = len(matches) * 0.3
                if confidence > best_score:
                    best_score = confidence
                    best_match = action
        
        if best_match:
            step["action"] = best_match
            step["confidence"] = min(best_score, 1.0)
        
        # Extract target using multiple patterns
        target = None
        for pattern in target_patterns:
            match = re.search(pattern, log_lower)
            if match:
                potential_target = match.group(2).strip()
                # Clean up the target
                target = clean_target_text(potential_target)
                if target and len(target) > 2:  # Only use if meaningful
                    break
        
        if target:
            step["target"] = target
        
        # Extract additional context
        step["context"] = extract_context(log_lower)
        
        workflow["steps"].append(step)
    
    # Generate workflow summary
    workflow["summary"] = generate_workflow_summary(workflow)
    
    return workflow

def clean_target_text(target):
    """Clean and format target text"""
    if not target:
        return None
    
    # Remove common stop words and clean up
    stop_words = ["the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"]
    
    # Split and clean
    words = target.split()
    cleaned_words = []
    
    for word in words:
        # Remove punctuation and clean
        clean_word = re.sub(r'[^\w\s]', '', word.lower())
        if clean_word and clean_word not in stop_words and len(clean_word) > 1:
            cleaned_words.append(clean_word.capitalize())
    
    return " ".join(cleaned_words) if cleaned_words else target.strip().capitalize()

def extract_context(log_text):
    """Extract additional context from log text"""
    context = {}
    
    # Extract numbers (could be quantities, IDs, etc.)
    numbers = re.findall(r'\d+', log_text)
    if numbers:
        context["numbers"] = [int(n) for n in numbers]
    
    # Extract URLs or paths
    urls = re.findall(r'(https?://[^\s]+|www\.[^\s]+|[^\s]+\.com|[^\s]+\.org)', log_text)
    if urls:
        context["urls"] = urls
    
    # Extract email addresses
    emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', log_text)
    if emails:
        context["emails"] = emails
    
    # Extract file extensions
    file_exts = re.findall(r'\.[a-zA-Z0-9]+', log_text)
    if file_exts:
        context["file_extensions"] = list(set(file_exts))
    
    return context

def generate_workflow_summary(workflow):
    """Generate a summary of the workflow"""
    steps = workflow["steps"]
    
    # Count actions
    action_counts = {}
    for step in steps:
        action = step["action"]
        action_counts[action] = action_counts.get(action, 0) + 1
    
    # Find most common actions
    most_common_actions = sorted(action_counts.items(), key=lambda x: x[1], reverse=True)
    
    # Calculate workflow complexity
    unique_actions = len(set(step["action"] for step in steps))
    total_steps = len(steps)
    complexity_score = unique_actions / total_steps if total_steps > 0 else 0
    
    # Estimate duration (assuming 2-5 seconds per step)
    estimated_duration = total_steps * 3  # 3 seconds average per step
    
    summary = {
        "total_steps": total_steps,
        "unique_actions": unique_actions,
        "action_breakdown": action_counts,
        "most_common_action": most_common_actions[0] if most_common_actions else ("unknown", 0),
        "complexity_score": round(complexity_score, 2),
        "estimated_duration_seconds": estimated_duration,
        "estimated_duration_formatted": f"{estimated_duration // 60}:{estimated_duration % 60:02d}",
        "workflow_type": classify_workflow_type(action_counts)
    }
    
    return summary

def classify_workflow_type(action_counts):
    """Classify the type of workflow based on actions"""
    if action_counts.get("navigate", 0) > action_counts.get("click", 0):
        return "navigation"
    elif action_counts.get("enter", 0) > 0 and action_counts.get("submit", 0) > 0:
        return "form_submission"
    elif action_counts.get("search", 0) > 0:
        return "search_workflow"
    elif action_counts.get("upload", 0) > 0 or action_counts.get("download", 0) > 0:
        return "file_operation"
    elif action_counts.get("click", 0) > action_counts.get("navigate", 0):
        return "interaction"
    else:
        return "general"

def workflow_to_text(workflow):
    """Convert workflow to human-readable text format"""
    lines = []
    
    # Header
    lines.append("🔄 Workflow Summary")
    lines.append("=" * 50)
    lines.append(f"Workflow ID: {workflow['workflow_id']}")
    lines.append(f"Created: {workflow['created_at']}")
    lines.append(f"Total Steps: {workflow['total_steps']}")
    lines.append("")
    
    # Steps
    lines.append("📋 Workflow Steps:")
    lines.append("-" * 30)
    
    for step in workflow["steps"]:
        timestamp = datetime.fromisoformat(step["timestamp"]).strftime("%H:%M:%S")
        
        if step["action"] != "unknown" and step["target"]:
            lines.append(f"[{timestamp}] Step {step['step_number']}: {step['action'].title()} {step['target']}")
        elif step["action"] != "unknown":
            lines.append(f"[{timestamp}] Step {step['step_number']}: {step['action'].title()}")
        else:
            lines.append(f"[{timestamp}] Step {step['step_number']}: {step['raw_text']}")
        
        # Add context if available
        if step["context"]:
            context_parts = []
            if step["context"].get("numbers"):
                context_parts.append(f"Numbers: {step['context']['numbers']}")
            if step["context"].get("urls"):
                context_parts.append(f"URLs: {step['context']['urls']}")
            if step["context"].get("emails"):
                context_parts.append(f"Emails: {step['context']['emails']}")
            
            if context_parts:
                lines.append(f"    Context: {', '.join(context_parts)}")
    
    # Summary
    summary = workflow["summary"]
    lines.append("")
    lines.append("📊 Workflow Analysis:")
    lines.append("-" * 30)
    lines.append(f"Workflow Type: {summary['workflow_type'].replace('_', ' ').title()}")
    lines.append(f"Complexity Score: {summary['complexity_score']}")
    lines.append(f"Estimated Duration: {summary['estimated_duration_formatted']}")
    lines.append(f"Most Common Action: {summary['most_common_action'][0].title()} ({summary['most_common_action'][1]} times)")
    
    if summary["action_breakdown"]:
        lines.append("Action Breakdown:")
        for action, count in sorted(summary["action_breakdown"].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {action.title()}: {count}")
    
    return "\n".join(lines)

def parse_text_to_workflow(text, base_timestamp=None):
    """
    Parse raw text into workflow format
    
    Args:
        text (str): Raw text to parse
        base_timestamp (datetime): Base timestamp for workflow
    
    Returns:
        Dict: Structured workflow data
    """
    # Split text into lines and clean
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Filter out very short or meaningless lines
    meaningful_lines = []
    for line in lines:
        if len(line) > 3 and not re.match(r'^[^\w]*$', line):  # Skip lines with no words
            meaningful_lines.append(line)
    
    return parse_logs_to_workflow(meaningful_lines, base_timestamp)

# Example usage
if __name__ == "__main__":
    # Example logs
    logs = [
        "Click on Stream",
        "Click on Events", 
        "Navigate to Home Page",
        "Enter username into Login field",
        "Select English language",
        "Click on Submit button",
        "Upload file document.pdf",
        "Search for user John Doe",
        "Download report.csv"
    ]
    
    # Parse to workflow
    workflow = parse_logs_to_workflow(logs)
    
    # Print JSON structure
    print("JSON Structure:")
    print(json.dumps(workflow, indent=2))
    
    # Print workflow summary
    print("\n" + "="*60)
    print("Human-Readable Format:")
    print(workflow_to_text(workflow))
