"""Python port of ``Tableau_Query_Covid_19.sql``.

These are the four queries that feed the Tableau dashboard. Each function
reproduces one query from the original SQL script using pandas.

    python tableau_query_covid_19.py
"""

from __future__ import annotations

import pandas as pd

from covid_data import load_covid_data

# Aggregate "locations" that appear with a null continent in the OWID data.
NON_COUNTRY_LOCATIONS = ["World", "European Union", "International"]


def global_numbers(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 1: total cases and death percentage globally."""
    df = covid_deaths[covid_deaths["continent"].notna()].copy()
    df["new_deaths"] = pd.to_numeric(df["new_deaths"], errors="coerce")
    total_cases = df["new_cases"].sum()
    total_deaths = df["new_deaths"].sum()
    death_percentage = total_deaths / total_cases * 100
    return pd.DataFrame(
        [
            {
                "total_cases": total_cases,
                "total_deaths": total_deaths,
                "DeathPercentage": death_percentage,
            }
        ]
    )


def death_count_by_continent(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 2: continent-wise split of total death counts.

    In the OWID data the continent rollups have a null ``continent`` value, so
    we filter on that and exclude the non-continent aggregate locations.
    """
    df = covid_deaths[
        covid_deaths["continent"].isna()
        & ~covid_deaths["location"].isin(NON_COUNTRY_LOCATIONS)
    ].copy()
    df["new_deaths"] = pd.to_numeric(df["new_deaths"], errors="coerce")
    grouped = (
        df.groupby("location")["new_deaths"]
        .sum()
        .reset_index(name="TotalDeathCount")
    )
    return grouped.sort_values("TotalDeathCount", ascending=False)


def percent_population_infected(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 3: percentage of population infected, country-wise."""
    df = covid_deaths.copy()
    df["infection_rate"] = df["total_cases"] / df["population"]
    grouped = (
        df.groupby(["location", "population"])
        .agg(
            HighestInfectionCount=("total_cases", "max"),
            PercentPopulationInfected=("infection_rate", "max"),
        )
        .reset_index()
    )
    grouped["PercentPopulationInfected"] *= 100
    return grouped.sort_values("PercentPopulationInfected", ascending=False)


def percent_population_infected_by_date(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 4: percentage of population infected, country-wise over time."""
    df = covid_deaths.copy()
    df["infection_rate"] = df["total_cases"] / df["population"]
    grouped = (
        df.groupby(["location", "population", "date"])
        .agg(
            HighestInfectionCount=("total_cases", "max"),
            PercentPopulationInfected=("infection_rate", "max"),
        )
        .reset_index()
    )
    grouped["PercentPopulationInfected"] *= 100
    return grouped.sort_values("PercentPopulationInfected", ascending=False)


def _show(title: str, df: pd.DataFrame, n: int = 10) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")
    print(df.head(n).to_string(index=False))
    print(f"... ({len(df)} rows total)")


def main() -> None:
    covid_deaths, _ = load_covid_data()

    _show("Usecase 1: Global Numbers", global_numbers(covid_deaths))
    _show("Usecase 2: Death Count by Continent", death_count_by_continent(covid_deaths))
    _show(
        "Usecase 3: Percent Population Infected (by country)",
        percent_population_infected(covid_deaths),
    )
    _show(
        "Usecase 4: Percent Population Infected (by country and date)",
        percent_population_infected_by_date(covid_deaths),
    )


if __name__ == "__main__":
    main()
