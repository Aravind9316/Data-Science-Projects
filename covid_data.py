"""Shared data loader for the COVID-19 data exploration scripts.

The original project ran SQL against a SQL Server database (``Portfolio_Projects``)
that held two tables, ``Covid_D`` (deaths) and ``CovidVaccine`` (vaccinations).
Both tables are subsets of the public "Our World in Data" COVID-19 dataset.

This module downloads that dataset once (caching it locally) and exposes it as
two pandas DataFrames so the Python scripts can reproduce the SQL queries
without needing a SQL Server instance.
"""

from __future__ import annotations

import os

import pandas as pd

OWID_URL = (
    "https://raw.githubusercontent.com/owid/covid-19-data/"
    "master/public/data/owid-covid-data.csv"
)

# Local cache so we only download the (large) CSV once.
CACHE_PATH = os.path.join(os.path.dirname(__file__), "owid-covid-data.csv")

# Columns used by the deaths table (Covid_D in the SQL).
DEATHS_COLUMNS = [
    "iso_code",
    "continent",
    "location",
    "date",
    "population",
    "total_cases",
    "new_cases",
    "total_deaths",
    "new_deaths",
]

# Columns used by the vaccinations table (CovidVaccine in the SQL).
VACCINE_COLUMNS = [
    "iso_code",
    "continent",
    "location",
    "date",
    "new_vaccinations",
]


def _load_raw() -> pd.DataFrame:
    """Load the full OWID dataset, downloading and caching it on first use."""
    source = CACHE_PATH if os.path.exists(CACHE_PATH) else OWID_URL
    print(f"Loading COVID-19 dataset from: {source}")
    df = pd.read_csv(source, parse_dates=["date"])
    if not os.path.exists(CACHE_PATH):
        df.to_csv(CACHE_PATH, index=False)
        print(f"Cached dataset to: {CACHE_PATH}")
    return df


def load_covid_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return ``(covid_deaths, covid_vaccine)`` DataFrames.

    These mirror the ``Portfolio_Projects..Covid_D`` and
    ``Portfolio_Projects..CovidVaccine`` tables from the original SQL.
    """
    raw = _load_raw()
    covid_deaths = raw[DEATHS_COLUMNS].copy()
    covid_vaccine = raw[VACCINE_COLUMNS].copy()
    return covid_deaths, covid_vaccine


if __name__ == "__main__":
    deaths, vaccine = load_covid_data()
    print("\nCovid_D (deaths) sample:")
    print(deaths.head())
    print("\nCovidVaccine sample:")
    print(vaccine.head())
