"""
custom_drift_detector.py - Custom drift detection project.

Author: Brandon D. Smith
Date: 2026-04

Warehouse Metrics Data

- Data is taken from a warehouse system measured during two different periods.
- The reference data represents earlier, expected warehouse behavior.
- The current data represents more recent warehouse behavior.
- Each row represents one observation of warehouse metrics.

- The CSV file includes these columns:
  - orders_processed: number of orders handled
  - failed_orders: number of orders that failed
  - fulfillment_time_minutes: total fulfillment time in minutes

Purpose

- Read warehouse metrics from a CSV file.
- Split the dataset into a reference period and a current period.
- Compare the two periods using simple summary statistics.
- Detect meaningful changes in average warehouse behavior.
- Provide a simple baseline comparison approach that supports drift detection.
- Save the comparison summary as a CSV artifact.
- Log the pipeline process to assist with debugging and transparency.
- Create a chart to visualize the comparison.

Questions to Consider

- What does "normal" warehouse behavior look like?
- How can we compare current warehouse measurements to an earlier baseline?
- When does a difference become large enough to indicate meaningful change?

Paths (relative to repo root)

    INPUT FILE: data/current_orders_processed.csv
    OUTPUT FILE: artifacts/drift_warehouse_custom.csv

Terminal command to run this file from the root project folder

    uv run python -m cintel.custom_drift_detector
"""

# === DECLARE IMPORTS ===

import logging
from pathlib import Path
from typing import Final

import matplotlib.pyplot as plt
import polars as pl
from datafun_toolkit.logger import get_logger, log_header, log_path

# === CONFIGURE LOGGER ===

LOG: logging.Logger = get_logger("P5", level="DEBUG")

# === DEFINE GLOBAL PATHS ===

ROOT_DIR: Final[Path] = Path.cwd()
DATA_DIR: Final[Path] = ROOT_DIR / "data"
ARTIFACTS_DIR: Final[Path] = ROOT_DIR / "artifacts"

CURRENT_FILE: Final[Path] = DATA_DIR / "current_orders_processed.csv"

OUTPUT_FILE: Final[Path] = ARTIFACTS_DIR / "current_orders_custom.csv"
SUMMARY_LONG_FILE: Final[Path] = ARTIFACTS_DIR / "current_orders_custom_long.csv"
CHART_FILE: Final[Path] = ARTIFACTS_DIR / "current_orders_custom_chart.png"

# === DEFINE THRESHOLDS ===

ORDERS_DRIFT_THRESHOLD: Final[float] = 20.0
FAILED_ORDERS_DRIFT_THRESHOLD: Final[float] = 2.0
FULFILLMENT_TIME_DRIFT_THRESHOLD: Final[float] = 8.0

# === DEFINE THE MAIN FUNCTION ===


def main() -> None:
    """Run the pipeline.

    log_header() logs a standard run header.
    log_path() logs repo-relative paths (privacy-safe).
    """
    log_header(LOG, "CINTEL")

    LOG.info("========================")
    LOG.info("START main()")
    LOG.info("========================")

    log_path(LOG, "ROOT_DIR", ROOT_DIR)
    log_path(LOG, "CURRENT_FILE", CURRENT_FILE)
    log_path(LOG, "OUTPUT_FILE", OUTPUT_FILE)

    # Ensure the artifacts folder exists.
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    log_path(LOG, "ARTIFACTS_DIR", ARTIFACTS_DIR)

    # ----------------------------------------------------
    # STEP 1: READ CURRENT CSV INTO A DATAFRAME
    # ----------------------------------------------------
    current_df = pl.read_csv(CURRENT_FILE)

    LOG.info(f"Loaded {current_df.height} total records")

    # ----------------------------------------------------
    # STEP 2: SPLIT INTO REFERENCE AND CURRENT PERIODS
    # ----------------------------------------------------
    midpoint = current_df.height // 2
    reference_df = current_df.slice(0, midpoint)
    current_period_df = current_df.slice(midpoint, current_df.height - midpoint)

    LOG.info(f"Created {reference_df.height} reference records")
    LOG.info(f"Created {current_period_df.height} current records")

    # ----------------------------------------------------
    # STEP 3: CALCULATE AVERAGE METRICS FOR EACH PERIOD
    # ----------------------------------------------------
    reference_summary_df = reference_df.select(
        [
            pl.col("orders_processed").mean().alias("reference_avg_orders_processed"),
            pl.col("failed_orders").mean().alias("reference_avg_failed_orders"),
            pl.col("fulfillment_time_minutes")
            .mean()
            .alias("reference_avg_fulfillment_time_minutes"),
        ]
    )

    current_summary_df = current_period_df.select(
        [
            pl.col("orders_processed").mean().alias("current_avg_orders_processed"),
            pl.col("failed_orders").mean().alias("current_avg_failed_orders"),
            pl.col("fulfillment_time_minutes")
            .mean()
            .alias("current_avg_fulfillment_time_minutes"),
        ]
    )

    # ----------------------------------------------------
    # STEP 4: COMBINE THE TWO ONE-ROW SUMMARY TABLES
    # ----------------------------------------------------
    combined_df: pl.DataFrame = pl.concat(
        [reference_summary_df, current_summary_df],
        how="horizontal",
    )

    # ----------------------------------------------------
    # STEP 5: DEFINE DIFFERENCE RECIPES
    # ----------------------------------------------------
    orders_mean_difference_recipe: pl.Expr = (
        (
            pl.col("current_avg_orders_processed")
            - pl.col("reference_avg_orders_processed")
        )
        .round(2)
        .alias("orders_mean_difference")
    )

    failed_orders_mean_difference_recipe: pl.Expr = (
        (pl.col("current_avg_failed_orders") - pl.col("reference_avg_failed_orders"))
        .round(2)
        .alias("failed_orders_mean_difference")
    )

    fulfillment_time_mean_difference_recipe: pl.Expr = (
        (
            pl.col("current_avg_fulfillment_time_minutes")
            - pl.col("reference_avg_fulfillment_time_minutes")
        )
        .round(2)
        .alias("fulfillment_time_mean_difference")
    )

    # ----------------------------------------------------
    # STEP 5.1: APPLY THE DIFFERENCE RECIPES TO EXPAND THE DATAFRAME
    # ----------------------------------------------------
    drift_df: pl.DataFrame = combined_df.with_columns(
        [
            orders_mean_difference_recipe,
            failed_orders_mean_difference_recipe,
            fulfillment_time_mean_difference_recipe,
        ]
    )

    # ----------------------------------------------------
    # STEP 6: DEFINE DRIFT FLAG RECIPES
    # ----------------------------------------------------
    orders_is_drifting_flag_recipe: pl.Expr = (
        pl.col("orders_mean_difference").abs() > ORDERS_DRIFT_THRESHOLD
    ).alias("orders_is_drifting_flag")

    failed_orders_is_drifting_flag_recipe: pl.Expr = (
        pl.col("failed_orders_mean_difference").abs() > FAILED_ORDERS_DRIFT_THRESHOLD
    ).alias("failed_orders_is_drifting_flag")

    fulfillment_time_is_drifting_flag_recipe: pl.Expr = (
        pl.col("fulfillment_time_mean_difference").abs()
        > FULFILLMENT_TIME_DRIFT_THRESHOLD
    ).alias("fulfillment_time_is_drifting_flag")

    # ----------------------------------------------------
    # STEP 6.1: APPLY THE DRIFT FLAG RECIPES TO EXPAND THE DATAFRAME
    # ----------------------------------------------------
    drift_df = drift_df.with_columns(
        [
            orders_is_drifting_flag_recipe,
            failed_orders_is_drifting_flag_recipe,
            fulfillment_time_is_drifting_flag_recipe,
        ]
    )

    LOG.info("Calculated summary differences and drift flags")

    # ----------------------------------------------------
    # STEP 7: SAVE THE FLAT DRIFT SUMMARY AS AN ARTIFACT
    # ----------------------------------------------------
    drift_df.write_csv(OUTPUT_FILE)
    LOG.info(f"Wrote drift summary file: {OUTPUT_FILE}")

    # Take a look at the summary dataframe.
    LOG.info("Drift summary dataframe:")
    LOG.info(drift_df)
    LOG.info("Let's make that a bit nicer to read...")
    LOG.info("All remaining steps are about creating a nicer display.")

    # ----------------------------------------------------
    # OPTIONAL STEP 7.1: LOG THE SUMMARY ONE FIELD PER LINE
    # ----------------------------------------------------
    drift_summary_dict = drift_df.to_dicts()[0]

    LOG.info("========================")
    LOG.info("Drift Detection Process: ")
    LOG.info("========================")
    LOG.info("1. Summarize each period with means.")
    LOG.info("2. Compute difference of means.")
    LOG.info("3. Flag drift if absolute difference of means exceeds a threshold.")
    LOG.info("========================")

    LOG.info("Drift summary (one field per line):")
    for field_name, field_value in drift_summary_dict.items():
        LOG.info(f"{field_name}: {field_value}")

    # ----------------------------------------------------
    # OPTIONAL STEP 8: CREATE A LONG-FORM ARTIFACT FOR DISPLAY
    # ----------------------------------------------------
    drift_summary_long_df = pl.DataFrame(
        {
            "field_name": list(drift_summary_dict.keys()),
            "field_value": [str(value) for value in drift_summary_dict.values()],
        }
    )

    # ----------------------------------------------------
    # OPTIONAL STEP 8.1: SAVE THE LONG-FORM DRIFT SUMMARY AS AN ARTIFACT
    # ----------------------------------------------------
    drift_summary_long_df.write_csv(SUMMARY_LONG_FILE)
    LOG.info(f"Wrote long summary file: {SUMMARY_LONG_FILE}")

    # ----------------------------------------------------
    # OPTIONAL STEP 9: CREATE A SIMPLE CHART
    # ----------------------------------------------------
    create_chart(drift_df)

    LOG.info("========================")
    LOG.info("Pipeline executed successfully!")
    LOG.info("========================")
    LOG.info("END main()")


def create_chart(drift_df: pl.DataFrame) -> None:
    """Create a simple chart comparing reference and current averages."""
    row = drift_df.to_dicts()[0]

    metrics = ["Orders", "Failed Orders", "Fulfillment Time"]
    reference_values = [
        row["reference_avg_orders_processed"],
        row["reference_avg_failed_orders"],
        row["reference_avg_fulfillment_time_minutes"],
    ]
    current_values = [
        row["current_avg_orders_processed"],
        row["current_avg_failed_orders"],
        row["current_avg_fulfillment_time_minutes"],
    ]

    x = range(len(metrics))
    width = 0.35

    plt.figure(figsize=(10, 6))
    plt.bar(
        [i - width / 2 for i in x], reference_values, width=width, label="Reference"
    )
    plt.bar([i + width / 2 for i in x], current_values, width=width, label="Current")
    plt.xticks(list(x), metrics)
    plt.ylabel("Average Value")
    plt.title("Warehouse Drift Detection Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_FILE)
    plt.close()

    LOG.info(f"Wrote chart file: {CHART_FILE}")


# === CONDITIONAL EXECUTION GUARD ===

if __name__ == "__main__":
    main()
