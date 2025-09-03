#!/usr/bin/env python3
"""
Example usage of the structured text parser
Shows how to process OCR text from shopping scenarios
"""

from text_parser import OCRTextParser

def main():
    # Sample OCR text from e-commerce browsing
    sample_ecommerce_text = """
    Apple iPhone 15 Pro Max 256GB $1299 MRP: $1399 Save 7% off
    Add to cart View details Compare
    Customers who bought this also viewed Samsung Galaxy S24 Ultra $1199
    Free shipping on orders over $50
    4.8 stars rating 2847 reviews
    Brightening Face Serum 30ml $25.99 Special offer 40% off
    Buy now Limited time deal
    Wireless Headphones SPF 50 Sunscreen $15.99
    Add to wishlist Compare products
    """
    
    print("🛍️ E-commerce OCR Text Analysis")
    print("=" * 50)
    
    # Initialize parser
    parser = OCRTextParser()
    
    # Parse the text
    events = parser.parse_text(sample_ecommerce_text, frame_interval=30, fps=30.0)
    summary = parser.generate_summary(events)
    
    print(f"\n📊 Session Summary:")
    print(f"   Total Events: {summary['total_events']}")
    print(f"   Unique Products: {summary['unique_products']}")
    print(f"   Price Range: ${summary['price_range']['min']:.2f} - ${summary['price_range']['max']:.2f}")
    print(f"   Event Types: {list(summary['event_types'].keys())}")
    
    print(f"\n🎬 Detected Events:")
    print("-" * 30)
    
    for i, event in enumerate(events[:5], 1):  # Show first 5 events
        print(f"{i}. {event['event_type'].upper()}")
        print(f"   Product: {event['product_name']}")
        
        if 'price' in event:
            print(f"   Price: {event['price']['currency']} {event['price']['value']}")
        
        if 'percentages' in event:
            for pct in event['percentages']:
                print(f"   Discount: {pct['value']} {pct['context']}")
        
        if 'actions' in event:
            print(f"   Actions: {', '.join(event['actions'])}")
        
        print(f"   Raw Text: {event['raw_text'][:60]}...")
        print()
    
    print("\n🎯 Shopping Behavior Analysis:")
    print("-" * 30)
    
    # Analyze shopping patterns
    add_to_cart_events = [e for e in events if e['event_type'] == 'add_to_cart']
    price_view_events = [e for e in events if e['event_type'] == 'price_view']
    
    print(f"• Items added to cart: {len(add_to_cart_events)}")
    print(f"• Price comparisons made: {len(price_view_events)}")
    print(f"• Most expensive item viewed: ${summary['price_range']['max']:.2f}")
    print(f"• Total unique products considered: {summary['unique_products']}")
    
    # Show products with discounts
    discounted_products = []
    for event in events:
        if 'percentages' in event:
            for pct in event['percentages']:
                if 'off' in pct['context'] or 'discount' in pct['context']:
                    discounted_products.append({
                        'product': event['product_name'],
                        'discount': pct['value']
                    })
    
    if discounted_products:
        print(f"\n🏷️ Discount Opportunities Found:")
        for item in discounted_products:
            print(f"   • {item['product']}: {item['discount']} off")

if __name__ == '__main__':
    main()
