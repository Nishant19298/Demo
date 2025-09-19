import pandas as pd
import numpy as np
import plotly.graph_objects as go
import pandas_ta as ta

def generate_synthetic_ohlcv(start_price=100, num_days=90):
    """
    Generates a DataFrame with synthetic OHLCV data.
    """
    dates = pd.to_datetime(pd.date_range(end=pd.Timestamp.now(), periods=num_days, freq='D'))
    data = []
    price = start_price
    for date in dates:
        open_price = price
        high_price = open_price + np.random.uniform(0, 10)
        low_price = open_price - np.random.uniform(0, 10)
        close_price = np.random.uniform(low_price, high_price)
        volume = np.random.randint(100, 1000)
        data.append([date, open_price, high_price, low_price, close_price, volume])
        price = close_price # Next day's open is this day's close

    df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    return df

def combine_data(ce_df, pe_df):
    """
    Combines the OHLCV data of a call and put option.
    """
    combined_df = pd.DataFrame()
    combined_df['timestamp'] = ce_df['timestamp']
    combined_df['open'] = ce_df['open'] + pe_df['open']
    combined_df['high'] = ce_df['high'] + pe_df['high']
    combined_df['low'] = ce_df['low'] + pe_df['low']
    combined_df['close'] = ce_df['close'] + pe_df['close']
    combined_df['volume'] = ce_df['volume'] + pe_df['volume']

    # Set and sort the index as required by pandas-ta
    combined_df.set_index('timestamp', inplace=True)
    combined_df.sort_index(inplace=True)

    return combined_df

def calculate_vwap(df):
    """
    Calculates the VWAP for the given DataFrame.
    """
    df.ta.vwap(high='high', low='low', close='close', volume='volume', append=True)
    return df

def create_chart(df):
    """
    Creates an interactive candlestick chart with VWAP overlay and trading signals.
    """
    fig = go.Figure()

    # Add Candlestick trace
    fig.add_trace(go.Candlestick(x=df.index,
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close'],
                    name='Combined Premium'))

    # Add VWAP trace
    fig.add_trace(go.Scatter(x=df.index, y=df['VWAP_D'],
                        mode='lines',
                        name='VWAP',
                        line=dict(color='blue', width=1)))

    # --- Add Trading Signals ---
    # Sell signal: combined premium < VWAP
    sell_signals = df[df['close'] < df['VWAP_D']]
    # Cover signal: combined premium > VWAP
    cover_signals = df[df['close'] > df['VWAP_D']]

    fig.add_trace(go.Scatter(
        x=sell_signals.index,
        y=sell_signals['high'] + 2,  # Place marker above the high
        mode='markers',
        marker=dict(color='red', symbol='triangle-down', size=10),
        name='Sell Signal'
    ))

    fig.add_trace(go.Scatter(
        x=cover_signals.index,
        y=cover_signals['low'] - 2,  # Place marker below the low
        mode='markers',
        marker=dict(color='green', symbol='triangle-up', size=10),
        name='Cover Signal'
    ))
    # --- End Trading Signals ---

    # Update layout
    fig.update_layout(
        title='Combined Straddle Premium with VWAP & Trading Signals',
        yaxis_title='Price',
        xaxis_title='Date',
        xaxis_rangeslider_visible=True
    )

    # Save chart to HTML file
    fig.write_html('combined_chart.html')
    print("\nChart saved to combined_chart.html")


if __name__ == "__main__":
    # Generate synthetic data for a Call and a Put option
    ce_df = generate_synthetic_ohlcv(start_price=100, num_days=90)
    pe_df = generate_synthetic_ohlcv(start_price=105, num_days=90)

    # Combine the data
    combined_df = combine_data(ce_df, pe_df)

    # Calculate VWAP
    combined_df = calculate_vwap(combined_df)

    # Create and save the chart
    create_chart(combined_df)
