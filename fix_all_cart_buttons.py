import re

def fix_remaining_cart_buttons():
    """Fix all remaining cart buttons to use data-product-id"""
    
    # Read the file
    with open('templates/shop.html', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match onclick="addToCart('number')" 
    pattern = r'onclick="addToCart\(\'(\d+)\'\)"'
    
    # Find all matches to see what we're working with
    matches = re.findall(pattern, content)
    print(f"Found {len(matches)} cart buttons to fix")
    print(f"Product IDs: {matches}")
    
    # Replace with data-product-id
    def replace_func(match):
        product_id = match.group(1)
        return f'data-product-id="{product_id}"'
    
    new_content = re.sub(pattern, replace_func, content)
    
    # Verify the changes
    remaining = re.findall(pattern, new_content)
    print(f"Remaining onclick buttons: {len(remaining)}")
    
    # Write back to file
    with open('templates/shop.html', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("All cart buttons fixed!")

if __name__ == "__main__":
    fix_remaining_cart_buttons()