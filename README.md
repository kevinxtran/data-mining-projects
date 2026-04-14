# Data Mining Projects

Data mining projects centered on glucose time-series analysis, feature extraction, and clustering-based pattern discovery.

## Overview

These projects work with continuous glucose monitoring and insulin data using Python, pandas, NumPy, and scikit-learn. The included work focuses on extracting summary metrics from artificial pancreas data and applying clustering methods to meal-related glucose patterns.

Project 1 compares glucose range metrics between manual and auto mode. Project 3 builds meal-based feature matrices and evaluates clustering results with KMeans, DBSCAN, entropy, purity, and SSE.

## Contents

- `Project 1`
  - Time-series analysis of glucose measurements before and after auto mode activation, using CGM and insulin data with exported summary metrics.
- `Project 3`
  - Clustering-based analysis of meal data using engineered features, KMeans, DBSCAN, and evaluation metrics for cluster quality.

## Review

- `Project 1` includes an overview PDF that clarifies the assignment prompt and scope: extracting time-series properties of glucose levels in an artificial pancreas setting.
- `main.py` in each included project shows the core processing flow and feature or metric calculations.
- CSV files and `Result.csv` outputs are included to show the input data and produced results.
- `Project 1` still reflects local file paths from the original course environment, references may require adjustment before rerunning.

## Context

CSE 572 - Data Mining (ASU)

The repository contains Project 1 and Project 3 from an ASU data mining course. Project 2 is being kept separate for the later `meal-detection-ml` repo, where its meal-versus-no-meal model training workflow with `train.py` and `test.py` can stand on its own.
