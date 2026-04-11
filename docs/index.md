# Continuous Intelligence

This site provides documentation for this project.
Use the navigation to explore module-specific materials.

## How-To Guide

Many instructions are common to all our projects.

See
[⭐ **Workflow: Apply Example**](https://denisecase.github.io/pro-analytics-02/workflow-b-apply-example-project/)
to get these projects running on your machine.

## Project Documentation Pages (docs/)

- **Home** - this documentation landing page
- **Project Instructions** - instructions specific to this module
- **Your Files** - how to copy the example and create your version
- **Glossary** - project terms and concepts

## Additional Resources

- [Suggested Datasets](https://denisecase.github.io/pro-analytics-02/reference/datasets/cintel/)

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
