Simple command-line tool that finds overlapping availability between multiple Google Appointment Schedule booking links

## How it works
1. Fetch booking pages
2. Parse available time slots
3. Convert times to the same timezone
4. Compare everyone’s availability
5. Print shared availability


## How to install it
1. Clone the repository:
   ```
   git clone https://github.com/DaHyper/Google-Calendar-Appointment-Finder.git
   cd Google-Calendar-Appointment-Finder
2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate
3. Install dependencies:
   ```
   pip install -r requirements.txt
## Usage:
Basic example:
```
python main.py --links LINK1 LINK2 --days 7
```
### Options:
- --links - One or more Google booking URLs
- --days - Number of days to search (default: 7)
