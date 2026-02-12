#!/usr/bin/env python3
"""
Google Calendar Appointment Finder
Finds overlapping availability between multiple Google Appointment Schedule booking links
"""

import argparse
import sys
import time
import re
from datetime import datetime, timedelta
from typing import List, Dict, Set, Optional
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from dateutil import parser as date_parser
import pytz


def create_driver(headless: bool = True) -> webdriver.Chrome:
    """Create and configure a Chrome WebDriver."""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver


def parse_slots_from_page(driver) -> List[Dict]:
    """
    Parse time slots from the current page state.
    Returns a list of slot dictionaries with datetime objects.
    """
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    slots = []

    # Google Calendar booking pages store time slots in buttons with data-date-time attributes
    time_buttons = soup.find_all('button', attrs={'data-date-time': True})

    # Default slot duration (30 minutes)
    slot_duration_minutes = 30

    for button in time_buttons:
        try:
            # Extract timestamp (in milliseconds)
            timestamp_ms = int(button.get('data-date-time'))

            # Convert to datetime
            start_time = datetime.fromtimestamp(timestamp_ms / 1000, tz=pytz.UTC)
            end_time = start_time + timedelta(minutes=slot_duration_minutes)

            # Get the aria-label for debugging
            aria_label = button.get('aria-label', 'N/A')

            slots.append({
                'start': start_time,
                'end': end_time,
                'label': aria_label
            })
        except (ValueError, TypeError) as e:
            continue

    return slots


def fetch_and_parse_slots(url: str, days: int = 14, headless: bool = True) -> List[Dict]:
    """
    Fetch a Google Calendar booking page and parse available slots.
    Navigates through multiple weeks if needed to cover the requested days.
    Returns a list of time slot dictionaries with datetime objects.
    """
    driver = None
    try:
        print(f"  Opening browser...", flush=True)
        driver = create_driver(headless=headless)

        print(f"  Loading page...", flush=True)
        driver.get(url)

        # Wait for page to load
        print(f"  Waiting for calendar to load...", flush=True)
        time.sleep(3)

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(@class, 'button') or contains(@role, 'button')]"))
            )
            print(f"  Page loaded, parsing slots...", flush=True)
        except TimeoutException:
            print(f"  Warning: Timeout waiting for elements, attempting to parse anyway...", file=sys.stderr)

        # Calculate cutoff date for filtering
        now = datetime.now(tz=pytz.UTC)
        cutoff_date = now + timedelta(days=days)

        all_slots = []
        seen_timestamps = set()  # Track unique slots to avoid duplicates
        max_clicks = 4  # Limit navigation clicks to avoid infinite loops
        clicks = 0

        while clicks < max_clicks:
            # Parse slots from current page
            current_slots = parse_slots_from_page(driver)
            new_slots_added = 0

            for slot in current_slots:
                # Create unique key based on start time
                slot_key = int(slot['start'].timestamp())

                # Only add if within range and not already seen
                if slot['start'] <= cutoff_date and slot_key not in seen_timestamps:
                    all_slots.append(slot)
                    seen_timestamps.add(slot_key)
                    new_slots_added += 1

            print(f"  Found {len(current_slots)} slots on page, {new_slots_added} new slots added", flush=True)

            # Check if we have slots covering the full date range
            if all_slots:
                latest_slot = max(all_slots, key=lambda x: x['start'])
                if latest_slot['start'] >= cutoff_date:
                    print(f"  Reached target date range", flush=True)
                    break

            # Try to find and click the "next week" button
            try:
                # Look for next button - common patterns
                next_button = None
                try:
                    # Try finding by aria-label
                    next_button = driver.find_element(By.XPATH,
                        "//button[contains(@aria-label, 'Next') or contains(@aria-label, 'next')]")
                except NoSuchElementException:
                    # Try finding by common class patterns or icons
                    try:
                        next_button = driver.find_element(By.XPATH,
                            "//button[contains(@class, 'next') or contains(@class, 'forward')]")
                    except NoSuchElementException:
                        pass

                if next_button:
                    print(f"  Clicking next to load more dates...", flush=True)
                    next_button.click()
                    time.sleep(2)  # Wait for new content to load
                    clicks += 1
                else:
                    print(f"  No next button found, stopping navigation", flush=True)
                    break

            except Exception as e:
                print(f"  Could not navigate forward: {e}", file=sys.stderr)
                break

        # Sort all slots by start time
        all_slots.sort(key=lambda x: x['start'])

        # Filter to only include slots within the date range
        filtered_slots = [s for s in all_slots if s['start'] <= cutoff_date]

        print(f"  Total unique slots found: {len(filtered_slots)}", flush=True)

        return filtered_slots

    except Exception as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return []
    finally:
        if driver:
            driver.quit()


def convert_to_timezone(slots: List[Dict], target_tz: str = 'UTC') -> List[Dict]:
    """Convert all time slots to the same timezone."""
    tz = pytz.timezone(target_tz)
    converted_slots = []

    for slot in slots:
        if 'start' in slot and 'end' in slot:
            converted_slot = slot.copy()
            if slot['start'].tzinfo is None:
                converted_slot['start'] = tz.localize(slot['start'])
            else:
                converted_slot['start'] = slot['start'].astimezone(tz)

            if slot['end'].tzinfo is None:
                converted_slot['end'] = tz.localize(slot['end'])
            else:
                converted_slot['end'] = slot['end'].astimezone(tz)

            converted_slots.append(converted_slot)

    return converted_slots


def find_overlapping_slots(all_slots: List[List[Dict]]) -> List[Dict]:
    """
    Find time slots that are available across all calendars.
    Takes a list of slot lists (one per person/calendar).
    """
    if not all_slots or len(all_slots) == 0:
        return []

    if len(all_slots) == 1:
        return all_slots[0]

    # Start with the first person's slots
    overlapping = all_slots[0]

    # Intersect with each subsequent person's availability
    for person_slots in all_slots[1:]:
        new_overlapping = []
        for slot1 in overlapping:
            for slot2 in person_slots:
                # Check if slots overlap
                latest_start = max(slot1['start'], slot2['start'])
                earliest_end = min(slot1['end'], slot2['end'])

                if latest_start < earliest_end:
                    # There's an overlap
                    new_overlapping.append({
                        'start': latest_start,
                        'end': earliest_end
                    })
        overlapping = new_overlapping

    return overlapping


def format_slots(slots: List[Dict]) -> None:
    """Print available slots in a readable format."""
    if not slots:
        print("\nNo overlapping availability found.")
        return

    print(f"\nFound {len(slots)} overlapping time slot(s):\n")

    for i, slot in enumerate(slots, 1):
        start = slot['start']
        end = slot['end']
        duration = end - start

        print(f"{i}. {start.strftime('%Y-%m-%d %I:%M %p')} - {end.strftime('%I:%M %p %Z')}")
        print(f"   Duration: {duration}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Find overlapping availability between Google Calendar booking links'
    )
    parser.add_argument(
        '--links',
        nargs='+',
        required=True,
        help='One or more Google Calendar booking URLs'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=14,
        help='Number of days to search (default: 14)'
    )
    parser.add_argument(
        '--timezone',
        default='UTC',
        help='Target timezone for results (default: UTC)'
    )
    parser.add_argument(
        '--show-browser',
        action='store_true',
        help='Show browser window (not headless)'
    )

    args = parser.parse_args()

    print(f"Searching for availability across {len(args.links)} calendar(s)...")
    print(f"Looking {args.days} days ahead\n")

    all_slots = []

    for i, url in enumerate(args.links, 1):
        print(f"Fetching calendar {i}/{len(args.links)}...")
        slots = fetch_and_parse_slots(url, args.days, headless=not args.show_browser)

        if slots:
            slots = convert_to_timezone(slots, args.timezone)
            all_slots.append(slots)
            print(f"  Found {len(slots)} slots\n")
        else:
            print(f"  No slots found (parsing not yet implemented)\n")
            # Don't fail completely, continue with other calendars
            all_slots.append([])

    if any(len(s) > 0 for s in all_slots):
        overlapping = find_overlapping_slots(all_slots)
        format_slots(overlapping)
    else:
        print("\nNote: Slot parsing is not yet fully implemented.")
        print("Check the debug_page_*.html files to inspect the page structure.")
        print("You'll need to implement the parsing logic based on the page structure.")

    return 0


if __name__ == '__main__':
    sys.exit(main())
