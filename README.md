# Google Calendar Appointment Finder

Simple command-line tool that finds overlapping availability between multiple Google Appointment Schedule booking links.

Perfect for finding mutual meeting times when coordinating with multiple people who use Google Calendar booking pages.

## Features

- 🔍 Automatically extracts available time slots from Google Calendar booking pages
- 🌐 Uses Selenium to handle JavaScript-rendered pages
- 🔄 Navigates through multiple weeks to find availability up to 14+ days ahead
- 🌎 Converts all times to your preferred timezone
- 📊 Finds overlapping times across multiple calendars
- ⚡ Headless browser mode for fast, automated operation

## How it works

1. Opens each Google Calendar booking page in a browser
2. Navigates through the calendar to load all available dates
3. Extracts time slots from each calendar
4. Converts all times to the same timezone
5. Finds overlapping availability across all calendars
6. Displays results in a clean, easy-to-read format

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/DaHyper/Google-Calendar-Appointment-Finder.git
   cd Google-Calendar-Appointment-Finder
   ```

2. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Single Calendar
View available times for one person:
```bash
python main.py --links "https://calendar.app.google/YOUR_BOOKING_LINK" --timezone "America/New_York"
```

### Multiple Calendars (Find Overlapping Times)
Find mutual availability between 2+ people:
```bash
python main.py \
  --links "https://calendar.app.google/PERSON1_LINK" \
          "https://calendar.app.google/PERSON2_LINK" \
          "https://calendar.app.google/PERSON3_LINK" \
  --timezone "America/New_York"
```

### Custom Date Range
Search further ahead (up to 30+ days):
```bash
python main.py --links "YOUR_LINK" --days 30 --timezone "America/Los_Angeles"
```

### Debug Mode
See the browser in action:
```bash
python main.py --links "YOUR_LINK" --show-browser
```

## Options

| Option | Description | Default |
|--------|-------------|---------|
| `--links` | One or more Google Calendar booking URLs (required) | - |
| `--days` | Number of days ahead to search | 14 |
| `--timezone` | Timezone for displaying results (e.g., "America/New_York", "Europe/London", "Asia/Tokyo") | UTC |
| `--show-browser` | Show browser window instead of headless mode | False |

## Example Output

```
Searching for availability across 2 calendar(s)...
Looking 14 days ahead

Fetching calendar 1/2...
  Opening browser...
  Loading page...
  Page loaded, parsing slots...
  Found 41 slots on page, 41 new slots added
  Total unique slots found: 41

Fetching calendar 2/2...
  Opening browser...
  Loading page...
  Total unique slots found: 38

Found 12 overlapping time slot(s):

1. 2026-02-13 02:00 PM - 02:30 PM EST
   Duration: 0:30:00

2. 2026-02-13 02:30 PM - 03:00 PM EST
   Duration: 0:30:00

3. 2026-02-16 10:00 AM - 10:30 AM EST
   Duration: 0:30:00
...
```

## Requirements

- Python 3.7+
- Chrome browser (automatically managed by webdriver-manager)
- Internet connection

## Troubleshooting

**"Module not found" errors:**
Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

**Chrome driver issues:**
The script automatically downloads the correct Chrome driver. Ensure you have Chrome browser installed.

**No slots found:**
- Verify the booking link is correct and publicly accessible
- Try using `--show-browser` to see what the page looks like
- The calendar may not have availability in the selected date range

## License

MIT License - See [LICENSE](LICENSE) file for details

## Contributing

Issues and pull requests are welcome!
