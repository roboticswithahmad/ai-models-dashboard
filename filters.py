import os

import numpy as np
import pandas as pd


DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load_data(folder=DATA_FOLDER):
    for file_name in os.listdir(folder):
        if file_name.endswith(".csv"):
            path = os.path.join(folder, file_name)
            raw = pd.read_csv(path, low_memory=False, encoding_errors="replace")
            if len(raw.columns) == 1:
                raw = pd.read_csv(path, sep=";", low_memory=False, encoding_errors="replace")
            return raw, file_name


def text_columns(df):
    return df.select_dtypes(exclude=["number", "datetime", "datetimetz", "bool"]).columns


def tidy_list(value):
    if pd.isna(value):
        return value
    parts = []
    for part in str(value).split(","):
        part = part.strip()
        if part not in parts:
            parts.append(part)
    parts.sort()
    return ", ".join(parts)


def group_list(value):
    if pd.isna(value):
        return "Unknown"
    if "," in value:
        return "Mixed"
    return value


def clean_data(raw):
    df = raw.copy()
    steps = []
    steps.append(["Raw file", len(df), len(df.columns)])

    df.columns = df.columns.str.strip()
    for col in text_columns(df):
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)
    steps.append(["Remove extra spaces", len(df), len(df.columns)])

    df = df.drop_duplicates()
    steps.append(["Remove duplicate rows", len(df), len(df.columns)])

    empty_columns = []
    for col in df.columns:
        if df[col].isna().mean() > 0.9:
            empty_columns.append(col)
    df = df.drop(columns=empty_columns)
    steps.append(["Drop columns that are more than 90% empty", len(df), len(df.columns)])

    for col in text_columns(df):
        numbers = pd.to_numeric(df[col].str.replace(",", ""), errors="coerce")
        if numbers.notna().sum() > 0.9 * df[col].notna().sum():
            df[col] = numbers.astype(float)
    steps.append(["Change numbers stored as text into numbers", len(df), len(df.columns)])

    date_columns = []
    for col in text_columns(df):
        name_says_date = "date" in col.lower() or "time" in col.lower() or "modified" in col.lower()
        values_look_like_dates = df[col].str.contains(r"\d+[-/]\d+", na=False).mean() > 0.8
        if name_says_date or values_look_like_dates:
            dates = pd.to_datetime(df[col], errors="coerce", format="mixed")
            if dates.notna().sum() > 0.8 * df[col].notna().sum():
                df[col] = dates
                date_columns.append(col)
    steps.append(["Change date columns into real dates", len(df), len(df.columns)])

    if len(date_columns) == 0:
        for col in df.columns:
            if col.lower() == "year" and df[col].between(1000, 3000).all():
                df["Date"] = pd.to_datetime(df[col].astype(int).astype(str), format="%Y")
                date_columns.append("Date")
                steps.append(["Make a 'Date' column from the year column", len(df), len(df.columns)])
                break

    first_column = df.columns[0]
    first_is_name = first_column in text_columns(df) and df[first_column].nunique() > 0.9 * len(df)
    if len(date_columns) > 0 and first_is_name:
        df = df.drop_duplicates(subset=[first_column, date_columns[0]])
        steps.append(["Remove rows entered twice (same name and date)", len(df), len(df.columns)])

    for col in text_columns(df):
        has_commas = df[col].str.contains(",", na=False).mean() > 0.05
        parts = df[col].dropna().str.split(",").explode().str.strip()
        if has_commas and parts.nunique() <= 100:
            df[col] = df[col].apply(tidy_list)
            df[col + " (grouped)"] = df[col].apply(group_list)
    steps.append(["Sort lists like 'Vision,Language' and add '(grouped)' columns", len(df), len(df.columns)])

    for col in text_columns(df):
        if df[col].nunique() <= 30:
            df[col] = df[col].fillna("Unknown")
    steps.append(["Fill missing categories with 'Unknown'", len(df), len(df.columns)])

    if len(date_columns) > 0:
        df["Year"] = df[date_columns[0]].dt.year
    for col in df.select_dtypes("number").columns:
        positive = df[col][df[col] > 0]
        if len(positive) > 20 and positive.max() / positive.min() > 10000:
            df[col + " (log10)"] = np.log10(positive)
    steps.append(["Add 'Year' and log10 columns for very large numbers", len(df), len(df.columns)])

    df = df.reset_index(drop=True)
    steps = pd.DataFrame(steps, columns=["Step", "Rows", "Columns"])
    return df, steps


def column_types(df):
    numbers = []
    dates = []
    categories = []
    long_lists = []
    texts = []
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            numbers.append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            dates.append(col)
        elif df[col].nunique() <= 30:
            categories.append(col)
        elif df[col].nunique() <= 300:
            long_lists.append(col)
            texts.append(col)
        else:
            texts.append(col)
    return numbers, categories, long_lists, dates, texts


def pick(options, preferred, number=0):
    for name in preferred:
        if name in options:
            return name
    if len(options) == 0:
        return None
    if number >= len(options):
        number = len(options) - 1
    return options[number]


def filter_years(df, date_col, first_year, last_year):
    years = df[date_col].dt.year
    return df[(years >= first_year) & (years <= last_year)]


def filter_category(df, col, value):
    if value == "All":
        return df
    return df[df[col] == value]


def filter_many(df, col, values):
    if len(values) == 0:
        return df
    return df[df[col].isin(values)]


def filter_range(df, col, low, high):
    return df[(df[col] >= low) & (df[col] <= high)]


def filter_search(df, columns, text):
    if text == "" or len(columns) == 0:
        return df
    found = df[columns[0]].fillna("").astype(str).str.contains(text, case=False, regex=False)
    for col in columns[1:]:
        found = found | df[col].fillna("").astype(str).str.contains(text, case=False, regex=False)
    return df[found]
