## Portable Data Stack

This application is a containerized Analytics suite for an imaginary e-commerce company.

## Stack

- Bruin
- Superset
- PostgreSQL
- DuckDB
- Docker (Docker Compose)
- Python

## Data Model

OLTP (input data)

![OLTP](resources/oltp_erd.png "OLTP")


OLAP (Data Warehouse)

![OLAP](resources/dw_erd.png "OLAP")

## For other stacks, check the below:

- [portable-data-stack-dagster](https://github.com/cnstlungu/portable-data-stack-dagster)
- [portable-data-stack-mage](https://github.com/cnstlungu/portable-data-stack-mage)
- [portable-data-stack-airflow](https://github.com/cnstlungu/portable-data-stack-airflow)
- [portable-data-stack-sqlmesh](https://github.com/cnstlungu/portable-data-stack-sqlmesh)
- [postcard-company-dataform](https://github.com/cnstlungu/postcard-company-dataform)


### System requirements
* [Docker](https://docs.docker.com/engine/install/)

## Setup

1. Rename `.env.example` file to `.env` and set your desired credentials. Remember to never commit files containing credentials or any other sensitive information.

   The `SUPERSET_SECRET_KEY` in `.env.example` is a placeholder that every fork
   of this repository shares, and Superset signs session cookies with it.
   Generate your own before the stack is reachable by anyone but you:

   ```bash
   openssl rand -base64 42
   ```

2. Rename `shared/db/datamart.duckdb.example` to `shared/db/datamart.duckdb` or init an empty database file there with that name.

3. With **Docker Engine** installed, change directory to the root folder of the project (also the one that contains docker-compose.yml) and run

    `docker compose up --build`

    Note that this may take several minutes to complete. Check out the console to see the progress.

4. When the assets have been materialized, you can open the [Superset interface](http://localhost:8088). Open the dashboard to see the charts.

![Superset](resources/dashboard.jpg "Superset")



### Generated data

The OLTP database is filled by `generator/generate.py` before bruin runs. It is
seeded, so the same settings produce the same dataset:

| Variable | Default | Effect |
|---|---|---|
| `SEED` | `42` | Seeds both `random` and `Faker`, which between them drive every value - including the row ids. |
| `DATA_END_DATE` | now | Last moment the window reaches. Customers and products are created in the year before it, orders within it. |

`SEED` on its own does not make a run repeatable **across days**, because the
window ends at the current time and therefore moves. To reproduce a dataset
exactly, pin both:

```bash
SEED=42 DATA_END_DATE=2026-09-27 docker compose up --build
```

### Demo Credentials

Demo credentials are set in the .env file mentioned above. 

### Ports exposed locally

* Superset: 8088
* OLTP Database: 54320



### General flow

1. Generate dummy data using Python and Faker

> **_NOTE:_**  The data is fictional and automatically generated. Any similarities with existing persons, entities, products or businesses are purely coincidental.

2. Insert the data into the OLTP Postgres database

3. Model data, build fact and dimension tables, load the Data Warehouse using SQL assets

4. Analyze and visually explore the data using [Superset interface](http://localhost:8088) or directly query the DuckDB database file `shared/db/datamart.duckdb`

> **_NOTE:_**  For superset, the default credentials are: user = admin, password = admin

5. You can also run ad-hoc [bruin CLI](https://getbruin.com/docs/bruin/) commands in a one-off container, e.g. `docker compose run --rm --no-deps bruin sh` or `docker compose run --rm --no-deps bruin bruin validate ./ecommerce/pipeline.yml`

## Overview of architecture

The Docker process will begin building the application suite. The suite is made up of the following services, each within its own docker container:
* **generator**: this is a Python script that will generate, insert and export the example data
* **bruin**: the data platform
* **superset**: this contains the web-based Business Intelligence application we will use to explore the data; exposed on port 8088.
* **oltp**: the OLTP database (Postgres)
