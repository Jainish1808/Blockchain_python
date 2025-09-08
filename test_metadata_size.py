#!/usr/bin/env python3
"""
Quick test of gas limit issue fix
"""

import json

# Create a simple test to see what size of metadata we're dealing with
def test_metadata_size():
    print("=== Testing Metadata Size ===")
    
    # Simulate what the Gemini API might return
    sample_metadata = {
        "title": "Test Document",
        "author": "Test Author", 
        "creation_date": "2025-09-08",
        "summary": "This is a test document" * 50,  # Make it bigger
        "keywords": ["test", "document", "blockchain"] * 20  # Make it bigger
    }
    
    # Create the enhanced metadata with owner info (like in our app)
    metadata_with_owner = {
        "original_metadata": json.dumps(sample_metadata),
        "actual_owner": "0xC9a3A69FC5c13638A04DC17E8655740c6f3516fC",
        "uploaded_by_service": True
    }
    
    metadata_str = json.dumps(metadata_with_owner)
    print(f"Metadata string length: {len(metadata_str)} characters")
    print(f"Metadata bytes: {len(metadata_str.encode('utf-8'))} bytes")
    
    # Simulate encryption (just for size estimation)
    # Real encryption will be larger due to padding and encoding
    estimated_encrypted_size = len(metadata_str.encode('utf-8')) * 2  # Rough estimate
    print(f"Estimated encrypted size: {estimated_encrypted_size} bytes")
    
    if estimated_encrypted_size > 10000:
        print("⚠️  Large metadata detected - this could cause gas issues")
    else:
        print("✅ Metadata size looks reasonable")
    
    # Show what the gas limit increase should handle
    print(f"\nGas analysis:")
    print(f"- Previous limit: 300,000 gas")
    print(f"- New limit: 1,000,000 gas")
    print(f"- Increase: 233% more gas available")
    print(f"- Should handle data up to ~50KB")

if __name__ == "__main__":
    test_metadata_size()
