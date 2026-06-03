"""Python port of ``Data_Exploration_Covid_19.sql``.

Each function reproduces one query from the original SQL script using pandas.
Run this file directly to execute all of them in order:

    python data_exploration_covid_19.py
"""

from __future__ import annotations

import pandas as pd

from covid_data import load_covid_data


def select_all_deaths(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """SELECT * FROM Covid_D WHERE continent IS NOT NULL ORDER BY 3,4."""
    df = covid_deaths[covid_deaths["continent"].notna()]
    return df.sort_values(["location", "date"])


def select_all_vaccine(covid_vaccine: pd.DataFrame) -> pd.DataFrame:
    """SELECT * FROM CovidVaccine WHERE continent IS NOT NULL ORDER BY 3,4."""
    df = covid_vaccine[covid_vaccine["continent"].notna()]
    return df.sort_values(["location", "date"])


def starting_data(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Select the columns we are going to be starting with."""
    df = covid_deaths[covid_deaths["continent"].notna()]
    cols = ["location", "date", "total_cases", "new_cases", "total_deaths", "population"]
    return df[cols].sort_values(["location", "date"])


def total_cases_vs_total_deaths(
    covid_deaths: pd.DataFrame, country: str = "India"
) -> pd.DataFrame:
    """Usecase 1: likelihood of dying if you contract COVID in a country."""
    df = covid_deaths[
        (covid_deaths["location"] == country) & (covid_deaths["continent"].notna())
    ].copy()
    df["DeathPercentage"] = df["total_deaths"] / df["total_cases"] * 100
    cols = ["location", "date", "total_cases", "total_deaths", "DeathPercentage"]
    return df[cols].sort_values(["location", "date"])


def total_cases_vs_population(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 2: what percentage of population is infected with COVID."""
    df = covid_deaths.copy()
    df["PercentPopulationInfected"] = df["total_cases"] / df["population"] * 100
    cols = ["location", "date", "population", "total_cases", "PercentPopulationInfected"]
    return df[cols].sort_values(["location", "date"])


def highest_death_count_per_country(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 3: countries with the highest death count."""
    df = covid_deaths[covid_deaths["continent"].notna()].copy()
    # cast(Total_deaths as int) -> coerce to numeric, then take the max per location.
    df["total_deaths"] = pd.to_numeric(df["total_deaths"], errors="coerce")
    grouped = (
        df.groupby("location")["total_deaths"]
        .max()
        .reset_index(name="TotalDeathCount")
    )
    return grouped.sort_values("TotalDeathCount", ascending=False)


def highest_infection_rate_per_country(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Usecase 4: countries with the highest infection rate vs population."""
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


def global_numbers(covid_deaths: pd.DataFrame) -> pd.DataFrame:
    """Global totals: total cases, total deaths and death percentage."""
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


def rolling_people_vaccinated(
    covid_deaths: pd.DataFrame, covid_vaccine: pd.DataFrame
) -> pd.DataFrame:
    """CTE PopvsVac: rolling count of people vaccinated per location.

    Mirrors the window function
    ``SUM(new_vaccinations) OVER (PARTITION BY location ORDER BY location, date)``.
    """
    deaths = covid_deaths[covid_deaths["continent"].notna()]
    merged = deaths.merge(
        covid_vaccine[["location", "date", "new_vaccinations"]],
        on=["location", "date"],
        how="inner",
    )
    merged = merged.sort_values(["location", "date"])
    merged["new_vaccinations"] = pd.to_numeric(
        merged["new_vaccinations"], errors="coerce"
    )
    merged["RollingPeopleVaccinated"] = (
        merged.groupby("location")["new_vaccinations"].cumsum()
    )
    merged["PercentPeopleVaccinated"] = (
        merged["RollingPeopleVaccinated"] / merged["population"] * 100
    )
    cols = [
        "continent",
        "location",
        "date",
        "population",
        "new_vaccinations",
        "RollingPeopleVaccinated",
        "PercentPeopleVaccinated",
    ]
    return merged[cols]


def _show(title: str, df: pd.DataFrame, n: int = 10) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")
    print(df.head(n).to_string(index=False))
    print(f"... ({len(df)} rows total)")


def main() -> None:
    covid_deaths, covid_vaccine = load_covid_data()

    _show("SELECT * FROM Covid_D (continent not null)", select_all_deaths(covid_deaths))
    _show(
        "SELECT * FROM CovidVaccine (continent not null)",
        select_all_vaccine(covid_vaccine),
    )
    _show("Starting data", starting_data(covid_deaths))
    _show(
        "Usecase 1: Total Cases vs Total Deaths (India)",
        total_cases_vs_total_deaths(covid_deaths),
    )
    _show(
        "Usecase 2: Total Cases vs Population",
        total_cases_vs_population(covid_deaths),
    )
    _show(
        "Usecase 3: Highest Death Count per Country",
        highest_death_count_per_country(covid_deaths),
    )
    _show(
        "Usecase 4: Highest Infection Rate vs Population",
        highest_infection_rate_per_country(covid_deaths),
    )
    _show("Global Numbers", global_numbers(covid_deaths))
    _show(
        "Rolling People Vaccinated (PopvsVac CTE)",
        rolling_people_vaccinated(covid_deaths, covid_vaccine),
    )


if __name__ == "__main__":
    main()
