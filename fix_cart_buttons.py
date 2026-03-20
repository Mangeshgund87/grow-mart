#!/usr/bin/env python3
"""
Script to fix all cart buttons in shop.html to use data-product-id instead of onclick
"""

import re

def fix_cart_buttons():
    # Read the shop.html file
    with open('templates/shop.html', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Show how many onclick buttons we have before fixing
    onclick_matches = re.findall(r'onclick="addToCart\(\'(\d+)\'\)"', content)
    print(f"Found {len(onclick_matches)} onclick cart buttons to fix")
    
    # Replace onclick="addToCart('number')" with data-product-id="number"
    pattern = r'onclick="addToCart\(\'(\d+)\'\)"'
    replacement = r'data-product-id="\1"'
    
    updated_content = re.sub(pattern, replacement, content)
    
    # Check how many are left
    remaining_matches = re.findall(r'onclick="addToCart\(\'(\d+)\'\)"', updated_content)
    print(f"Remaining onclick cart buttons: {len(remaining_matches)}")
    
    if remaining_matches:
        print(f"Still need to fix buttons for products: {remaining_matches}")
    
    # Write the updated content back
    with open('templates/shop.html', 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    print("Successfully updated cart buttons!")
    
    # Verify the fix by counting data-product-id attributes
    data_id_matches = re.findall(r'data-product-id="(\d+)"', updated_content)
    print(f"Now have {len(data_id_matches)} cart buttons with data-product-id attributes")

if __name__ == "__main__":
    fix_cart_buttons()