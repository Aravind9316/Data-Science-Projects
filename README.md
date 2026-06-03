# Data-Science-Projects
Performing ETL process in covid-19 dataset and visualization of the data

## COVID-19 data exploration

The original analysis was written as SQL Server queries against a
`Portfolio_Projects` database (`Covid_D` and `CovidVaccine` tables), which are
subsets of the public [Our World in Data COVID-19 dataset](https://github.com/owid/covid-19-data).

This repo also ships runnable Python ports of those queries (using pandas) so
you can reproduce the analysis without a SQL Server instance:

| SQL file | Python file |
| --- | --- |
| `Data_Exploration_Covid_19.sql` | `data_exploration_covid_19.py` |
| `Tableau_Query_Covid_19.sql` | `tableau_query_covid_19.py` |

`covid_data.py` is a shared helper that downloads the OWID dataset once
(caching it locally as `owid-covid-data.csv`) and exposes the deaths and
vaccination tables as pandas DataFrames.

### Setup

```bash
pip install -r requirements.txt
```

### Run

```bash
python data_exploration_covid_19.py
python tableau_query_covid_19.py
```

The first run downloads the dataset (~70 MB) and caches it locally; subsequent
runs read from the cache.
