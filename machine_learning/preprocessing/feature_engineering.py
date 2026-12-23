import pandas as pd

def create_monthly_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    df['prev_month_amount'] = df['amount'].shift(1)
    df['rolling_3m_avg'] = df['amount'].rolling(window=3, min_periods=1).mean()
    return df.fillna(0)
