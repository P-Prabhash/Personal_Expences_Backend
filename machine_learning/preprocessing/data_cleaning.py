import pandas as pd
from machine_learning.preprocessing.text_preprocessing import clean_text

def clean_expense_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=['text', 'category'])
    df['clean_text'] = df['text'].apply(clean_text)
    return df
