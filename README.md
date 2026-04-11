# cintel-05-drift-detection

[![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-blue?logo=python)](#)
[![MIT](https://img.shields.io/badge/license-see%20LICENSE-yellow.svg)](./LICENSE)

> Professional Python project for continuous intelligence.

Continuous intelligence systems monitor data streams, detect change, and respond in real time.
This course builds those capabilities through working projects.

In the age of generative AI, durable skills are grounded in real work:
setting up a professional environment,
reading and running code,
understanding the logic,
and pushing work to a shared repository.
Each project follows the structure of professional Python projects.
We learn by doing.

## This Project

This project introduces **drift detection**.

In practice, drift detection often begins with **baseline comparison**,
comparing **current** system behavior to an **earlier reference period**.

The goal is to copy this repository,
set up your environment,
run the example analysis,
and explore how system behavior can change
between an earlier **reference period**
and a more recent **current period**.

Run the example pipeline, read the code,
and make small modifications to understand:

- how average metrics are compared
- how baseline differences can indicate system change
- how simple drift flags can be created

This approach provides a basic foundation
for detecting changes in system behavior.

## Data

The example pipeline reads system metrics from:

`data/reference_metrics_case.csv`
`data/current_metrics_case.csv`

My custom project reads data from:

`data/current_orders_processed.csv`

This custom file includes:

- `orders_processed`
- `failed_orders`
- `fulfillment_time_minutes`

Each row represents one observation of the data.
The custom project splits the file into an earlier reference period
and a later current period.

## Working Files

You'll work with just these areas:

- **data/** - it starts with the data
- **docs/** - tell the story
- **src/cintel/** - where the magic happens
- **pyproject.toml** - update authorship and links
- **zensical.toml** - update authorship and links

## Instructions

Follow the [step-by-step workflow guide](https://denisecase.github.io/pro-analytics-02/workflow-b-apply-example-project/) to complete:

1. Phase 1. **Start & Run**
2. Phase 2. **Change Authorship**
3. Phase 3. **Read & Understand**
4. Phase 4. **Modify**
5. Phase 5. **Apply**

## Challenges

Challenges are expected.
Sometimes instructions may not quite match your operating system.
When issues occur, share screenshots, error messages, and details about what you tried.
Working through issues is part of implementing professional projects.

## Success

After completing the project, the custom pipeline prints out:

```shell
========================
Pipeline executed successfully!
========================
```

And a new file named `project.log` will appear in the project folder.

## Command Reference

The commands below are used in the workflow guide above.
They are provided here for convenience.

Follow the guide for the **full instructions**.

<details>
<summary>Show command reference</summary>

### In a machine terminal (open in your `Repos` folder)

After you get a copy of this repo in your own GitHub account,
open a machine terminal in your `Repos` folder:

```shell
# Replace username with YOUR GitHub username.
git clone https://github.com/Brandon112123/cintel-05-drift-detection

cd cintel-05-drift-detection
code .
```

### In a VS Code terminal

```shell
uv self update
uv python pin 3.14
uv sync --extra dev --extra docs --upgrade

uvx pre-commit install
git add -A
uvx pre-commit run --all-files

uv add matplotlib

uv run python -m cintel.case_drift_detector
uv run python -m cintel.smith_drift_detector
uv run python -m cintel.custom_drift_detector

uv run ruff format .
uv run ruff check . --fix
uv run zensical build

git add -A
git commit -m "update"
git push -u origin main
```

## Custom Project

### Dataset
I used a custom CSV file called `current_orders_processed.csv`. It included three columns: `orders_processed`, `failed_orders`, and `fulfillment_time_minutes`. The data was then split into an earlier reference period and a later current period.

### Signals
The main signals I used were average orders processed, average failed orders, and average fulfillment time. These signals helped show if the current data was drifting away from the earlier baseline.

### Experiments
For my modification, I changed the original example so it worked with my custom dataset instead of the starter system metrics data. I also used one CSV file and split it into two periods. I added a chart artifact too so the comparison was easier to see.

### Results
The project calculated average values for the reference and current periods, measured the differences, and flagged drift when the changes passed the thresholds. It also created CSV artifact files and a chart.

### Interpretation
This means the project can help show when important changes are happening in the data over time. It gives useful information by showing if the current period looks different from the earlier baseline. This could help someone notice trends sooner.

![Custom Drift Chart](docs/images/current_orders_custom_chart.png)
