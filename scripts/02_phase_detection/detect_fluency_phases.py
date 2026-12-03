"""Detect exploration and fluency using one task configuration for all participants."""
import argparse
import os
import pandas as pd

# Mapping of sheet names to their respective target calculations
TARGET_CALCULATIONS = {
    '1.1': lambda df: df['ly'] - 50,
    '1.2': lambda df: (df['ly'] - 400) * 3 + 400,
    '1.3': lambda df: df['ly'] + 100,
    '1.4': lambda df: (df['ly'] - 385) * (-1) + 385,
    '1.5': lambda df: (df['ly'] - 350) * (-1) + 350 + 150,
    '1.6': lambda df: (-2) * (df['ly'] - 525) + 525,
    '1.7': lambda df: (560 - df['ly']) * 2 + 560 + 200
}

# Task-specific deviation thresholds (number-line units).
# Worksheet 1.3 is inferred to be f(x)=x-2 from ly+100 and 50 units/step
# with a downward-positive screen y-axis. Verify the task mapping/calibration.
# The remaining values are inherited defaults, not all specified in the article.
# The task 1.7 default is provisional and can be overridden for all datasets.
MIN_FLUENCY_SECONDS = 3.0
TASK_THRESHOLDS = {
    '1.1': 1.0,
    '1.2': 2.5,
    '1.3': 0.2,  # Published example, conditional on the inferred task mapping
    '1.4': 0.5,
    '1.5': 2.0,
    '1.6': 0.8,
    '1.7': 0.8
}

def calculate_accuracy(df):
    df['difference'] = df['target'] - df['new_ry']
    return (df['difference'].abs() < 10).sum() / len(df) * 100

def process_sheet(df, sheet_name, moving_avg_window=3):
    required_columns = ['ltime', 'rtime', 'ly', 'ry']
    if df.empty or not all(column in df.columns for column in required_columns):
        return None

    if len(df) < moving_avg_window:
        print(f"Skipping sheet {sheet_name} due to insufficient data for moving average.")
        return None

    first_row = df.iloc[0].copy()
    df = df.iloc[1:].copy()
    df = df.sort_values(by='ltime').reset_index(drop=True)

    def find_closest_ry(ltime):
        potential_matches = df[(df['rtime'] >= ltime - 20) & (df['rtime'] <= ltime + 20)]
        if not potential_matches.empty:
            return potential_matches.iloc[(potential_matches['rtime'] - ltime).abs().argsort()].iloc[0]['ry']
        return None

    df['new_ry'] = df['ltime'].apply(find_closest_ry)
    df = df.dropna(subset=['new_ry'])

    if df.empty:
        return None

    if sheet_name in TARGET_CALCULATIONS:
        df['target'] = TARGET_CALCULATIONS[sheet_name](df)
    else:
        raise ValueError(f"Unexpected sheet name: {sheet_name}")

    df['difference'] = df['target'] - df['new_ry']
    df['normalized difference'] = abs(df['difference']) / 50

    start_time = first_row['ltime']
    df['timestamp'] = (df['ltime'] - start_time) / 1000
    df['accuracy_percentage'] = (df['difference'].abs() < 5).sum() / len(df) * 100
    df['moving_avg_normalized_diff'] = df['normalized difference'].rolling(window=moving_avg_window, min_periods=1).mean()

    first_row['timestamp'] = 0
    df = pd.concat([first_row.to_frame().T, df], ignore_index=True)

    threshold = TASK_THRESHOLDS[sheet_name]

    phases = ['discovery']
    for i in range(1, len(df)):
        if phases[-1] == 'discovery' and df['moving_avg_normalized_diff'].iloc[i] <= threshold:
            phases.append('fluency')
        elif phases[-1] == 'fluency' and df['moving_avg_normalized_diff'].iloc[i] > threshold:
            phases.append('discovery')
        else:
            phases.append(phases[-1])
    df['phase'] = phases

    df['rephase'] = df['phase']
    fluency_start = None

    for i in range(len(df)):
        if df['phase'].iloc[i] == 'fluency':
            if fluency_start is None:
                fluency_start = i
        else:
            if fluency_start is not None:
                if df['timestamp'].iloc[i - 1] - df['timestamp'].iloc[fluency_start] < MIN_FLUENCY_SECONDS:
                    df.loc[fluency_start:i, 'rephase'] = 'discovery'
                fluency_start = None

    if fluency_start is not None:
        if df['timestamp'].iloc[-1] - df['timestamp'].iloc[fluency_start] < MIN_FLUENCY_SECONDS:
            df.loc[fluency_start:, 'rephase'] = 'discovery'

    df['rephase'] = df['rephase'].where(df['phase'] == 'fluency', other='discovery')

    return df

def process_excel(input_file_path, output_file_path):
    all_sheets = pd.read_excel(input_file_path, sheet_name=None, engine='openpyxl')
    processed_sheets = {}

    for sheet_name, df in all_sheets.items():
        if sheet_name not in TARGET_CALCULATIONS:
            continue
        processed_df = process_sheet(df, sheet_name)
        if processed_df is not None:
            processed_sheets[sheet_name] = processed_df

    # Only save the file if there are processed sheets
    if processed_sheets:
        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            for sheet_name, df in processed_sheets.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)

def process_all_files(input_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for file_name in os.listdir(input_folder):
        if file_name.endswith('.xlsx'):
            input_file_path = os.path.join(input_folder, file_name)
            output_file_path = os.path.join(output_folder, file_name)
            process_excel(input_file_path, output_file_path)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default=os.path.expanduser('~/Desktop/Bimanual_p4'))
    parser.add_argument('--output', default=os.path.expanduser('~/Desktop/phase_labelled'))
    parser.add_argument('--task-17-threshold', type=float, default=TASK_THRESHOLDS['1.7'],
                        help='Shared deviation threshold for task 1.7 (provisional default: 0.8).')
    args = parser.parse_args()
    if not 0 < args.task_17_threshold < float('inf'):
        parser.error('Task threshold must be positive and finite.')
    if os.path.realpath(args.input) == os.path.realpath(args.output):
        parser.error('Input and output folders must differ.')
    TASK_THRESHOLDS['1.7'] = args.task_17_threshold
    process_all_files(args.input, args.output)
