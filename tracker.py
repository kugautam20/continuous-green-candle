# NIFTY 500 Green-Candle Stock Tracker
# This script will contain the main logic for the project.
import pandas as pd
import yfinance as yf
import sys
import os
import requests
import plotly.graph_objects as go

from io import StringIO

def plot_candlestick(df, runs, stock_name):
    """
    Generates and saves a candlestick chart with green runs highlighted.
    """
    fig = go.Figure(data=[go.Candlestick(x=df.index,
                                           open=df['Open'],
                                           high=df['High'],
                                           low=df['Low'],
                                           close=df['Close'])])

    for run in runs:
        start_date = pd.to_datetime(run['Start Date'])
        end_date = pd.to_datetime(run['End Date'])
        fig.add_vrect(x0=start_date, x1=end_date,
                      fillcolor="green", opacity=0.2,
                      annotation_text=f"{run['% Movement']}%", annotation_position="top left")

    fig.update_layout(
        title=f'Green Candle Runs for {stock_name}',
        xaxis_title='Date',
        yaxis_title='Price',
        xaxis_rangeslider_visible=False
    )

    chart_filename = f"{stock_name.replace(' ', '_')}_chart.html"
    fig.write_html(chart_filename)
    print(f"Candlestick chart saved to {chart_filename}")

def get_nifty500_list():
    """
    Fetches the NIFTY 500 stock list from the NSE website and saves it to a CSV file.
    """
    url = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
    print("Fetching NIFTY 500 list from", url)

    # Set a user-agent to mimic a browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }

    # Use requests to get the content
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    # Use StringIO to read the csv content
    csv_file = StringIO(response.text)

    nifty500_df = pd.read_csv(csv_file)

    # The columns are 'Company Name', 'Industry', 'Symbol', 'Series', 'ISIN Code'
    # We need 'Company Name', 'Industry' (as Sector), and 'Symbol'.

    nifty500_df.rename(columns={'Company Name': 'Stock', 'Industry': 'Sector', 'Symbol': 'Ticker'}, inplace=True)

    # The Yahoo Finance ticker format is TICKER.NS for NSE stocks
    nifty500_df['yfinance_symbol'] = nifty500_df['Ticker'].apply(lambda x: x + ".NS")

    # Select and rename columns
    nifty500_df = nifty500_df[['Stock', 'yfinance_symbol', 'Sector']]

    # Save to CSV
    output_path = "nifty500.csv"
    nifty500_df.to_csv(output_path, index=False)
    print(f"NIFTY 500 list saved to {output_path}")

    return nifty500_df

def analyze_stock(stock_info):
    """
    Analyzes a single stock for continuous green candle runs.
    Returns the raw data and the list of valid runs.
    """
    symbol = stock_info['yfinance_symbol']
    stock_name = stock_info['Stock']
    sector = stock_info['Sector']

    print(f"Analyzing {stock_name} ({symbol})...")

    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="5y")

        if data.empty:
            print(f"No data for {symbol}, skipping.")
            return None, []

        data['GreenCandle'] = data['Close'] > data['Open']
        data['RunID'] = (data['GreenCandle'] != data['GreenCandle'].shift()).cumsum()
        green_runs = data[data['GreenCandle']].copy()

        if green_runs.empty:
            return data, []

        valid_runs = []
        for run_id in green_runs['RunID'].unique():
            run_df = green_runs[green_runs['RunID'] == run_id]
            if not run_df.empty:
                start_date = run_df.index.min()
                end_date = run_df.index.max()
                first_low = run_df['Low'].iloc[0]
                last_high = run_df['High'].iloc[-1]

                if first_low > 0:
                    percentage_move = ((last_high - first_low) / first_low) * 100
                    if percentage_move >= 20:
                        valid_runs.append({
                            "Stock": stock_name,
                            "Start Date": start_date.strftime('%Y-%m-%d'),
                            "End Date": end_date.strftime('%Y-%m-%d'),
                            "% Movement": round(percentage_move, 2),
                            "Sector": sector
                        })

        return data, valid_runs

    except Exception as e:
        print(f"Could not analyze {symbol}. Error: {e}")
        return None, []

def main():
    """
    Main function to run the NIFTY 500 green-candle stock tracker.
    """
    if not os.path.exists("nifty500.csv"):
        get_nifty500_list()

    nifty500 = pd.read_csv("nifty500.csv")

    all_valid_runs = []

    # Check for a command-line argument for a single stock
    if len(sys.argv) > 1:
        stock_symbol = sys.argv[1].upper()
        stock_info = nifty500[nifty500['yfinance_symbol'] == f"{stock_symbol}.NS"]

        if stock_info.empty:
            print(f"Stock symbol '{stock_symbol}' not found in NIFTY 500 list.")
            return

        stock_info = stock_info.iloc[0]
        data, runs = analyze_stock(stock_info)
        if runs:
            all_valid_runs.extend(runs)
            if data is not None:
                plot_candlestick(data, runs, stock_info['Stock'])

    else: # Run for all NIFTY 500 stocks
        print("Analyzing all NIFTY 500 stocks. This may take a while...")
        for index, row in nifty500.iterrows():
            _, runs = analyze_stock(row)
            if runs:
                all_valid_runs.extend(runs)

    if all_valid_runs:
        results_df = pd.DataFrame(all_valid_runs)
        results_df.to_excel("green_candle_runs.xlsx", index=False)
        print("\n--- Analysis Complete ---")
        print(f"Found {len(results_df)} significant green candle runs.")
        print("Results saved to green_candle_runs.xlsx")
        print(results_df)
    else:
        print("\n--- No significant green candle runs found. ---")


if __name__ == "__main__":
    main()