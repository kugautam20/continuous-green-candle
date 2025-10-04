# NIFTY 500 Green-Candle Stock Tracker

This project is a Python-based system that tracks stocks in the NIFTY 500 index to find periods of continuous green daily candlesticks. It identifies runs where the overall move from the first candle’s low to the last candle’s high exceeds 20%.

## Features

-   Analyzes all 500 stocks in the NIFTY 500 index.
-   Allows for on-demand analysis of a single stock.
-   Identifies runs of consecutive green candles (where `Close > Open`).
-   Calculates the percentage move for each run and filters for moves >= 20%.
-   Exports the results to a formatted Excel file (`green_candle_runs.xlsx`).
-   Generates an interactive candlestick chart (as an HTML file) when analyzing a single stock, highlighting the identified runs.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd nifty500-green-candle-tracker
    ```

2.  **Install the required dependencies:**
    It is recommended to use a virtual environment.
    ```bash
    pip install -r requirements.txt
    ```

## Usage

The script can be run in two modes:

### 1. Full Scan (All NIFTY 500 Stocks)

To run the analysis on all stocks in the NIFTY 500 index, run the script without any arguments. **Note:** This process can take a significant amount of time as it downloads and analyzes data for 500 stocks.

```bash
python tracker.py
```

### 2. Single Stock Analysis

To analyze a single stock, provide its NSE ticker symbol as a command-line argument. For example, to analyze Reliance Industries, you would use the ticker `RELIANCE`.

```bash
python tracker.py RELIANCE
```

This will perform the same analysis but only for the specified stock.

## Outputs

-   `green_candle_runs.xlsx`: An Excel file containing all the identified green-candle runs that meet the >= 20% movement criteria. The table includes the stock name, start date, end date, percentage movement, and sector.
-   `<STOCK_NAME>_chart.html`: When running a single-stock analysis, an interactive Plotly candlestick chart is generated. This HTML file shows the stock's price history with the identified green runs highlighted.
-   `nifty500.csv`: A local cache of the NIFTY 500 stock list, which is created on the first run to avoid repeated downloads.