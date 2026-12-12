# Wine Quality ETL Pipeline

## Project Overview

This project implements a containerized ETL (Extract, Transform, Load) pipeline using the UCI Wine Quality dataset. The pipeline combines red and white wine data and calculates the average alcohol content and number of observations for each wine type and quality score.

## Data Source

The Wine Quality dataset was obtained from the UCI Machine Learning Repository.

- Red wine: 1,599 observations
- White wine: 4,898 observations
- Total: 6,497 observations
- Input format: Semicolon-separated CSV files

Both datasets are included in the `data/` directory, allowing the pipeline to run without downloading additional data or requiring an API key.

Dataset: https://archive.ics.uci.edu/dataset/186/wine+quality

## Architecture

![Wine Quality ETL Architecture](assets/architecture.jpg)

The pipeline runs inside a single Docker container. The input and output directories are mounted from the host. The output remains available after the container exits.

## ETL Pipeline

### Extract

- Read the red and white wine CSV files.
- Parse semicolon-separated values into pandas DataFrames.

### Transform

- Standardize column names.
- Add a wine_type column to identify red and white wines.
- Combine both datasets.
- Convert alcohol and quality fields to numeric values.
- Reject missing or invalid alcohol and quality values.
- Group records by wine type and quality score.
- Calculate average alcohol content and observation counts.

Valid alcohol values must be greater than zero and no greater than 100. Quality scores must be integers between 0 and 10.

Identical observations are retained because the dataset does not provide unique wine identifiers.

### Load

Save the resulting summary to `output/wine_summary.csv`.

The output directory is mounted from the host to ensure that results persist after the container finishes.

## Requirements

- Docker
- Git (for cloning the repository)

No Python dependencies need to be installed on the host machine.

The Docker image includes Python 3.12, pandas, pytest, the pipeline, and the input datasets.

## Build the Docker Image

Run the following commands from the repository root:

```bash
mkdir -p output
docker build -t wine-quality-etl:1.0.0 .
```

## Run the Pipeline

```bash
docker run --rm \
  -v "$(pwd)/data:/app/data:ro" \
  -v "$(pwd)/output:/app/output" \
  wine-quality-etl:1.0.0
```

No environment variables, credentials, or additional configuration are required.

## Expected Output

The pipeline generates `output/wine_summary.csv`.

A reference copy is included at `expected/wine_summary.csv`.

Example output:

| wine_type | quality | average_alcohol | wine_count |
|-----------|---------|-----------------|------------|
| red       | 3       | 9.96            | 10         |
| red       | 4       | 10.27           | 53         |
| red       | 5       | 9.90            | 681        |
| white     | 3       | 10.34           | 20         |
| white     | 4       | 10.15           | 163        |

The complete output contains 13 summary records.

## Automated Tests

Run all automated tests inside the Docker container:

```bash
docker run --rm wine-quality-etl:1.0.0 \
  python -m pytest tests/ -v
```

The five automated tests verify:

1. Correct extraction of both CSV files.
2. Correct transformation and aggregation.
3. Rejection of missing and invalid values.
4. Correct loading of the output CSV.
5. Successful execution of the complete ETL pipeline.

Expected test result: 5 passed.

## Run Metrics

The pipeline reports execution metrics for monitoring and verification.

Example from a successful Docker run:

```text
ETL pipeline completed successfully.
Records read: 6497
Records rejected: 0
Records accepted: 6497
Summary records written: 13
Elapsed time: 0.0254 seconds
Output saved to: output/wine_summary.csv
```

Elapsed time varies by execution environment.

## Project Structure

```text
wine-quality-etl/
├── assets/
├── data/
│   ├── winequality-red.csv
│   └── winequality-white.csv
├── expected/
│   └── wine_summary.csv
├── output/
├── tests/
│   └── test_etl.py
├── etl.py
├── Dockerfile
├── requirements.txt
├── .gitignore
├── .dockerignore
├── LICENSE
└── README.md
```

## Credits and License

Dataset: Cortez, P., Cerdeira, A., Almeida, F., Matos, T., and Reis, J. (2009). Wine Quality. UCI Machine Learning Repository.

Dataset DOI: https://doi.org/10.24432/C56S3T

The original dataset is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).

The summary output is derived from the original dataset through validation, grouping, and aggregation.

Project code is licensed under the MIT License.

Development references:
- DS2022 course materials, Class 09 and Lab 09.
- pandas: https://pandas.pydata.org/docs/
- pytest: https://docs.pytest.org/
- Docker: https://docs.docker.com/

AI assistance: ChatGPT was used to assist with pipeline implementation, automated tests, documentation, and development guidance.

## Extra Credit: GitHub Container Registry

The Docker image is publicly available through the GitHub Container Registry with version tag `1.0.0`.

Run the published image without building it locally:

```bash
mkdir -p output

docker run --rm --pull always \
  -v "$(pwd)/output:/app/output" \
  ghcr.io/audreytang02/wine-quality-etl:1.0.0
```

Both input datasets are included in the published image. No GitHub authentication or local Python installation is required.

The published image was successfully tested without authentication. It processed 6,497 records, rejected zero records, and generated 13 summary records. The generated output matched the expected output.

Evidence: [GHCR execution results](assets/ghcr-run.txt).

## Extra Credit: Cloud Execution

The published Docker image was successfully executed on an Amazon EC2 instance using AWS Academy Learner Lab.

Cloud environment:
- Amazon Linux 2023
- EC2 t3.micro instance
- Docker
- GitHub Container Registry image version 1.0.0

The pipeline was executed using:

```bash
mkdir -p output

sudo docker run --rm --pull always \
  -v "$(pwd)/output:/app/output" \
  ghcr.io/audreytang02/wine-quality-etl:1.0.0
```

Cloud execution results:

| Metric | Result |
|--------|--------|
| Records read | 6497 |
| Records rejected | 0 |
| Records accepted | 6497 |
| Summary records written | 13 |
| Elapsed time | 0.0256 seconds |

The output CSV remained available in the mounted host directory after the container exited. The saved file contained 14 lines, including the header, and its values matched the expected output.

### Cloud Execution Evidence

![Successful AWS EC2 execution](assets/cloud-run.png)
