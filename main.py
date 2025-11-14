import gspread
import pandas as pd
import random
import string
import os
from google.oauth2.service_account import Credentials
from google.auth.exceptions import GoogleAuthError

def setup_google_sheets_access():
    """Guide user through setting up Google Sheets access"""
    print("Google Sheets Setup Guide")
    print("=" * 50)
    
    # Check for credentials file
    credentials_file = None
    possible_files = ['credentials.json', 'service_account.json', 'client_secret.json']
    
    for file in possible_files:
        if os.path.exists(file):
            credentials_file = file
            print(f"✓ Found credentials file: {file}")
            break
    
    if not credentials_file:
        print("✗ No credentials file found.")
        print("\nTo create credentials file:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a Service Account")
        print("3. Generate a JSON key")
        print("4. Download and rename to 'credentials.json'")
        print("5. Place it in the same folder as this script")
        return None
    
    return credentials_file

def generate_password(length=12):
    """Generate a secure random password"""
    characters = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(random.choice(characters) for _ in range(length))

def process_spreadsheet(sheet_url_or_name, credentials_file):
    """Process Google Spreadsheet to update emails and generate passwords"""
    
    try:
        # Set up Google Sheets API
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds = Credentials.from_service_account_file(credentials_file, scopes=scope)
        client = gspread.authorize(creds)
        
        # Try to open the spreadsheet
        try:
            sheet = client.open_by_url(sheet_url_or_name)
            print("✓ Opened spreadsheet by URL")
        except:
            sheet = client.open(sheet_url_or_name)
            print("✓ Opened spreadsheet by name")
        
        # Get the first worksheet
        worksheet = sheet.get_worksheet(0)
        print("✓ Accessed worksheet")
        
        # Get all data
        data = worksheet.get_all_records()
        print(f"✓ Found {len(data)} records")
        
        # Process each row
        updated_data = []
        for row in data:
            username = row.get('Username', '').strip()
            
            if username:
                # Create email
                email = f"{username}@sunking.com"
                # Generate password
                password = generate_password()
                
                # Update row
                row['Email'] = email
                row['Password'] = password
            
            updated_data.append(row)
        
        # Convert back to list of lists for updating
        if updated_data:
            headers = list(updated_data[0].keys())
            values = [headers] + [list(row.values()) for row in updated_data]
            
            # Update the worksheet
            worksheet.update(values)
            print("✓ Updated spreadsheet with new emails and passwords")
        
        # Display results
        print("\nProcessed Results:")
        print("-" * 80)
        for row in updated_data[:5]:  # Show first 5 results
            if row.get('Username'):
                print(f"Username: {row['Username']} → Email: {row['Email']} → Password: {row['Password']}")
        
        if len(updated_data) > 5:
            print(f"... and {len(updated_data) - 5} more records")
        
        return updated_data
        
    except GoogleAuthError as e:
        print(f"✗ Authentication failed: {e}")
        print("Please check your credentials file")
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

# Main execution
if __name__ == "__main__":
    print("Sun King Email & Password Generator")
    print("=" * 50)
    
    # Setup credentials
    credentials_file = setup_google_sheets_access()
    if not credentials_file:
        exit()
    
    # Get spreadsheet info
    sheet_url = input("\nEnter your Google Sheet URL or name: ").strip()
    
    if not sheet_url:
        print("✗ No spreadsheet URL provided")
        exit()
    
    # Confirm action
    confirm = input("\nThis will update your Google Sheet. Continue? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Operation cancelled")
        exit()
    
    # Process the spreadsheet
    result = process_spreadsheet(sheet_url, credentials_file)
    
    if result:
        print(f"\n✅ Successfully processed {len(result)} records!")
    else:
        print("\n❌ Failed to process spreadsheet")