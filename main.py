import argparse
import logging
import os
from typing import List, Optional

import requests
from bs4 import BeautifulSoup
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG for more detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)
# Set the root logger level to DEBUG as well
logging.getLogger().setLevel(logging.DEBUG)

# Constants
WIKIPEDIA_URL = "https://en.wikipedia.org/wiki/List_of_FIFA_World_Cup_finals"
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SHEET_RANGE = 'Sheet1!A1'

def fetch_wikipedia_data(url: str) -> Optional[str]:
    """
    Fetch the HTML content from the given Wikipedia URL.
    
    Args:
        url: URL of the Wikipedia page to fetch
        
    Returns:
        str: HTML content if successful, None otherwise
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logger.error(f"Error fetching Wikipedia page: {e}")
        return None

def parse_table_data(html_content: str, num_rows: int = 10) -> List[List[str]]:
    """
    Parse the HTML content and extract the required table data.
    
    Args:
        html_content: HTML content of the Wikipedia page
        num_rows: Number of rows to extract (including header)
        
    Returns:
        List of lists containing the extracted data with headers
    """
    try:
        from lxml import etree
        import lxml.html
        
        # Parse with lxml for better XPath support
        parser = lxml.html.HTMLParser(encoding='utf-8')
        tree = lxml.html.fromstring(html_content, parser=parser)
        
        # Find the table using the provided XPath
        table = tree.xpath('//*[@id="mw-content-text"]/div[1]/table[4]')
        
        if not table:
            logger.error("Could not find table with the specified XPath")
            return []
            
        table = table[0]  # Get the first (and should be only) match
        logger.info("Successfully found table using XPath")
        
        # Initialize result with headers
        data = [['Year', 'Winner', 'Score', 'Runners-up']]
        
        # Get all rows from the table body (skip header row)
        rows = table.xpath('.//tr[position() > 1]')
        
        for row in rows[:num_rows]:  # Limit to requested number of rows
            try:
                # Extract cells, handling both th and td elements
                cells = row.xpath('.//th | .//td')
                if len(cells) >= 5:  # Ensure we have enough columns
                    year = cells[0].text_content().strip()
                    winner = cells[2].text_content().strip()
                    score = cells[3].text_content().strip()
                    runner_up = cells[4].text_content().strip()
                    
                    logger.debug(f"Extracted row: {[year, winner, score, runner_up]}")
                    data.append([year, winner, score, runner_up])
            except Exception as e:
                logger.warning(f"Error processing row: {e}")
                continue
        
        if len(data) <= 1:  # Only header or no data
            logger.error(f"No data rows were extracted. Found {len(rows)} rows but couldn't parse them.")
            # Log the first row's HTML for debugging
            if rows:
                logger.debug(f"First row HTML: {lxml.html.tostring(rows[0], pretty_print=True).decode()}")
        
        return data
    except Exception as e:
        logger.error(f"Error parsing table data: {e}", exc_info=True)
        return []

def append_to_google_sheets(data: List[List[str]], spreadsheet_id: str, credentials_file: str = 'credentials.json') -> bool:
    """
    Append the data to a Google Sheet.
    
    Args:
        data: List of lists containing the data to append
        spreadsheet_id: ID of the Google Sheet
        credentials_file: Path to the service account credentials JSON file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        if not os.path.exists(credentials_file):
            logger.error(f"Credentials file '{credentials_file}' not found.")
            return False
            
        # Authenticate and create the service
        creds = service_account.Credentials.from_service_account_file(
            credentials_file, 
            scopes=SCOPES
        )
        service = build('sheets', 'v4', credentials=creds)
        
        # Prepare the data for the API call
        body = {
            'values': data
        }
        
        # Make the API request
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id,
            range=SHEET_RANGE,
            valueInputOption='RAW',
            body=body,
            insertDataOption='INSERT_ROWS'
        ).execute()
        
        logger.info(f"Successfully updated {result.get('updates').get('updatedCells')} cells.")
        return True
        
    except HttpError as e:
        logger.error(f"Google Sheets API error: {e}")
        return False
    except Exception as e:
        logger.error(f"Error appending to Google Sheet: {e}")
        return False

def main():
    """Main function to execute the script."""
    parser = argparse.ArgumentParser(description='Fetch FIFA World Cup finals data from Wikipedia and save to Google Sheets.')
    parser.add_argument('--rows', type=int, default=10, help='Number of rows to fetch (including header)')
    parser.add_argument('--spreadsheet-id', type=str, required=True, help='Google Spreadsheet ID')
    parser.add_argument('--credentials', type=str, default='credentials.json', 
                       help='Path to service account credentials JSON file')
    
    args = parser.parse_args()
    
    logger.info("Starting FIFA World Cup data extraction...")
    
    # Step 1: Fetch data from Wikipedia
    logger.info(f"Fetching data from {WIKIPEDIA_URL}")
    html_content = fetch_wikipedia_data(WIKIPEDIA_URL)
    
    if not html_content:
        logger.error("Failed to fetch data from Wikipedia. Exiting...")
        return
    
    # Step 2: Parse the table data
    logger.info(f"Parsing table data (first {args.rows} rows)")
    data = parse_table_data(html_content, args.rows)
    
    if not data or len(data) <= 1:  # Only header or no data
        logger.error("No data was extracted from the table. Exiting...")
        return
    
    # Print the extracted data for verification
    logger.info("Extracted data:")
    for row in data:
        logger.info(row)
    
    # Step 3: Append to Google Sheets
    logger.info("Appending data to Google Sheets...")
    success = append_to_google_sheets(data, args.spreadsheet_id, args.credentials)
    
    if success:
        logger.info("Data successfully appended to Google Sheets!")
    else:
        logger.error("Failed to append data to Google Sheets.")

if __name__ == "__main__":
    main()
