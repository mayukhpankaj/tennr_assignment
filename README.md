# FIFA World Cup Finals Data Extractor

This script extracts FIFA World Cup finals data from Wikipedia and appends it to a Google Sheet using the Google Sheets API.

## Prerequisites

- Python 3.8+
- Google Cloud Project with Google Sheets API enabled
- Service account credentials with access to Google Sheets

## Setup

1. Clone this repository
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Google Sheets API Setup

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API
4. Create a service account and download the JSON credentials file
5. Share your Google Sheet with the service account email (found in the credentials JSON file)

## Configuration

1. Place your Google Sheets API credentials JSON file in the project root directory (default: `credentials.json`)
2. Create a new Google Sheet and get its ID from the URL:
   - The ID is the long string in the URL: `https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit`

## Usage

```bash
python main.py --spreadsheet-id YOUR_SHEET_ID [--rows NUM_ROWS] [--credentials PATH_TO_CREDENTIALS]
```

### Arguments

- `--spreadsheet-id`: (Required) The ID of your Google Sheet
- `--rows`: (Optional) Number of rows to fetch (including header). Default: 10
- `--credentials`: (Optional) Path to service account credentials JSON file. Default: 'credentials.json'

### Example

```bash
python main.py --spreadsheet-id 1A2B3C4D5E6F7G8H9I0J1K2L3M4N5O6P7Q8R9S0T1U
```

## Output

The script will:
1. Fetch the latest FIFA World Cup finals data from Wikipedia
2. Parse the first table with class 'wikitable'
3. Extract the specified number of rows (default: 10)
4. Append the data to your Google Sheet
5. Log the process to both console and 'app.log' file

## Error Handling

The script includes comprehensive error handling and logging. Check the console output or 'app.log' for any issues.

## License

This project is licensed under the MIT License.
