<h1 align="center">
  <img src="./lib/gui/icon.png" alt="Tally Icon" width="80" style="vertical-align: middle; margin-right: 10px;">
  Tally
</h1>

<p align="center">
  Desktop analytics tool for ammunition surveillance program metrics
</p>

**Tally** is an internal desktop analytics tool developed to calculate program metrics for an ammunition surveillance and reliability program.

The application processes structured Excel inputs and evaluates testing execution, classification outcomes, deliverable performance, and procurement impact metrics used for operational decision support.

> ⚠️ This repository represents the application architecture and design only.  
> Operational datasets and outputs are intentionally excluded due to sensitive program information.

<p align="center">
  <img src="./docs/gui.png" alt="Tally GUI Screenshot" width="600"/>
</p>

---

## Overview

Tally was created to automate manual metric calculations performed across multiple surveillance reporting processes. The tool consolidates program data into a single evaluation workflow and produces quantitative summaries used for planning and reporting.

Primary goals:

- Reduce manual metric calculations and make available metrics that were not feasible in only Excel calculations
- Normalize data and improve consistency of surveillance reporting
- Provide rapid evaluation of program execution and return on investment for portfolio managers and the Program Manager of Ammunition for the Marine Corp.

---

## Core Capabilities

### Testing Metrics Analysis

Evaluates planned testing requirements against actual execution:

- Planned DODICs scheduled for surveillance testing
- Actual testing performed
- Execution variance tracking

---

### Ammunition Classification Analysis

Processes reclassification outcomes and summarizes condition decisions:

- Maintenance condition codes
- Serviceable condition codes
- Unsafe determinations

Provides aggregate visibility into inventory health decisions.

---

### Deliverable Tracking

Compares expected versus completed program deliverables:

- Report counts by category
- Completion performance metrics
- Delivery variance analysis

---

### Service Life & Reliability Evaluation

Analyzes surveillance reliability decisions and projected service life outcomes to determine operational impact.

Outputs include:

- Service life extension evaluations
- Reliability decision summaries

---

### Procurement Deferral Calculation

Quantifies cost savings achieved by safely extending usable ammunition life.

This represents avoided procurement costs resulting from validated reliability assessments.

---

## Architecture Summary

Tally follows a structured processing workflow:

1. **Excel Input Parsing**
   - Structured ingestion of surveillance datasets
2. **Normalization Layer**
   - Data validation and transformation
3. **Metric Calculation Engine**
   - Rule-based evaluation logic
4. **Metric Generation & Export**
   - Finalized deliverables provided as image artifacts (JPEG) and PDF reports

---

## Data Restrictions

This project operates on controlled program data related to ammunition reliability, inventory condition assessments, and surveillance outcomes.

The following are **intentionally excluded**:

- Input datasets
- Output reports
- Screenshots containing operational data
- Example calculation results

These materials contain sensitive but unclassified program information and cannot be publicly distributed.

The repository is provided solely to demonstrate software design, analytical methodology, and engineering approach.

---
## Procurement Deferment Calculations

<p align="center">
  <a href="docs/procurementCalculation.pdf">
    <img src="docs/procDefPreview.png" alt="Calculation" width="600"/>
  </a>
</p>