#!/usr/bin/env python3
"""Collect public holidays for a few countries and save them to csv."""

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.request

API = "https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"


def fetch_holidays(year, country):
    url = API.format(year=year, country=country)
    request = urllib.request.Request(url, headers={"User-Agent": "holiday collector"})
    # one small retry, public apis drop a request sometimes
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                body = response.read()
                # some countries answer 204 with an empty body
                if not body.strip():
                    return []
                return json.loads(body.decode("utf-8"))
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 1:
                raise
            time.sleep(2)


def main():
    parser = argparse.ArgumentParser(description="Collect public holidays into a csv file")
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument("--countries", default="BD,US,GB", help="country codes like BD,US,GB")
    parser.add_argument("--keyword", default="", help="only keep holidays with this word in the name")
    parser.add_argument("--output", default="holidays.csv")
    args = parser.parse_args()

    if not 1900 <= args.year <= 2100:
        parser.error("year should be between 1900 and 2100")

    # keep the order the user gave and drop repeated country codes
    countries = []
    for country in args.countries.split(","):
        country = country.strip().upper()
        if country and country not in countries:
            countries.append(country)

    rows = []
    for country in countries:
        try:
            holidays = fetch_holidays(args.year, country)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            print(f"warning: could not get holidays for {country} ({error})", file=sys.stderr)
            continue
        if not holidays:
            print(f"warning: no holiday data for {country}", file=sys.stderr)
            continue
        for item in holidays:
            name = item.get("name", "")
            if args.keyword and args.keyword.lower() not in name.lower():
                continue
            rows.append({
                "date": item.get("date", ""),
                "country": country,
                "local_name": item.get("localName", ""),
                "name": name,
                "global": item.get("global", ""),
                # counties comes back as null for country wide holidays
                "counties": "; ".join(item.get("counties") or []),
                "types": "; ".join(item.get("types") or []),
            })

    if not rows:
        print("no holidays found, nothing saved", file=sys.stderr)
        return 1

    rows.sort(key=lambda row: (row["date"], row["country"], row["name"]))

    with open(args.output, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["date", "country", "local_name", "name", "global", "counties", "types"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"saved {len(rows)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
