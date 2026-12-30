# public-holiday-collector

Collect public holidays for a few countries and save them to csv.

I made this to get holiday dates for more than one country in one file instead of checking separate pages. It uses the public Nager.Date api so no api key is needed.

## What it saves

Each row has date, country, local name and english name with a global flag, county codes and holiday types. Rows are sorted by date.

## How to use

Run it like this:

```bash
python3 holidays.py --year 2026 --countries BD,US,GB --output holidays.csv
```

You can also keep only holidays with a word in the name:

```bash
python3 holidays.py --year 2026 --countries US,GB --keyword christmas --output christmas.csv
```

Country codes are the two letter codes like BD for Bangladesh and US for United States. If a country code is wrong or the api has no data for it the script prints a warning and keeps going with the other countries. Repeated country codes are collected only once.

Data quality depends on the api. Some countries have full lists and some have only a few dates or no data at all.

## Files

- `holidays.py` is the main script
- `sample_output.csv` is sample output from a real run for 2026

Only Python standard library is used so there is nothing extra to install.
