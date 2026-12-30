#!/usr/bin/env python3
"""Collect public holidays for a few countries and save them to csv."""

import argparse
import csv
import json
import sys
import urllib.request

API = "https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"


def fetch_holidays(year, country):
    url = API.format(year=year, country=country)
    request = urllib.request.Request(url, headers={"User-Agent": "holiday collector"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description="Collect public holidays into a csv file")
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument("--countries", default="BD,US,IN", help="country codes like BD,US,IN")
    parser.add_argument("--keyword", default="", help="only keep holidays with this word in the name")
    parser.add_argument("--output", default="holidays.csv")
    args = parser.parse_args()

    rows = []
    for country in args.countries.split(","):
        country = country.strip().upper()
        if not country:
            continue
        for item in fetch_holidays(args.year, country):
            name = item.get("name", "")
            if args.keyword and args.keyword.lower() not in name.lower():
                continue
            rows.append({
                "date": item.get("date", ""),
                "country": country,
                "local_name": item.get("localName", ""),
                "name": name,
                "global": item.get("global", ""),
                "counties": "; ".join(item.get("counties")),
                "types": "; ".join(item.get("types", [])),
            })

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
