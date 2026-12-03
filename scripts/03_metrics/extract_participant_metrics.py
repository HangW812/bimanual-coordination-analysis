"""Extract participant-task metrics and prepare separate analysis CSVs."""
import argparse
from pathlib import Path
import pandas as pd

TASKS = tuple(f'1.{i}' for i in range(1, 8))
TTF_MAX_SECONDS = 150
FTS_MIN_SECONDS = 3
FTS_MAX_SECONDS = 400
MIN_FLUENCY_SECONDS = 3
METRIC_COLUMNS = ['student_id', 'task', 'time_to_fluency', 'fluency_time_sum']


def calculate_metrics(df):
    """Return TTF and FTS in seconds, or None if no qualifying fluency exists.

    Use the first and last observed timestamp of each contiguous fluency run.
    Exploration rows separate runs; missing samples within a run are not
    separately gap-thresholded. Timestamps are relative to the trial origin.
    """
    if not {'timestamp', 'rephase'}.issubset(df.columns):
        raise ValueError('Missing timestamp or rephase column')
    df = df[['timestamp', 'rephase']].copy()
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce')
    if df['timestamp'].isna().any() or not df['timestamp'].is_monotonic_increasing:
        raise ValueError('Expected valid, nondecreasing elapsed timestamps')
    fluent = df['rephase'].eq('fluency')
    runs = fluent.ne(fluent.shift(fill_value=False)).cumsum()
    episodes = df.loc[fluent].groupby(runs[fluent], sort=False)['timestamp'].agg(['first', 'last'])
    durations = episodes['last'] - episodes['first']
    valid = durations >= MIN_FLUENCY_SECONDS
    if not valid.any():
        return None
    return float(episodes.loc[valid, 'first'].iloc[0]), float(durations[valid].sum())


def metric_tables(df):
    """Apply the article's metric-specific trial exclusions independently."""
    valid = df['time_to_fluency'].notna() & (df['time_to_fluency'] >= 0)
    ttf = df.loc[valid & (df['time_to_fluency'] <= TTF_MAX_SECONDS)].copy()
    fts = df.loc[valid & df['fluency_time_sum'].between(FTS_MIN_SECONDS, FTS_MAX_SECONDS)].copy()
    return ttf, fts


def extract_info_from_excel(file_path, student_id):
    data = []
    with pd.ExcelFile(file_path, engine='openpyxl') as xl:
        for sheet_name in xl.sheet_names:
            if sheet_name not in TASKS:
                continue
            df = xl.parse(sheet_name)
            if not {'timestamp', 'rephase'}.issubset(df.columns):
                print(f'Skipping {file_path.name}, task {sheet_name}: missing phase data')
                continue
            metrics = calculate_metrics(df)
            if metrics is not None:
                data.append(dict(zip(METRIC_COLUMNS, (student_id, sheet_name, *metrics))))
            else:
                print(f'No qualifying fluency: {student_id}, task {sheet_name}')
    return data


def process_folder(input_folder, output_file_path):
    input_folder = Path(input_folder).expanduser()
    output_file_path = Path(output_file_path).expanduser()
    if output_file_path.parent.resolve() == input_folder.resolve():
        raise ValueError('Use an output directory separate from the phase-labelled input folder')
    all_data = []
    for path in sorted(input_folder.glob('*.xlsx')):
        if not path.name.startswith('~$'):
            all_data.extend(extract_info_from_excel(path, path.stem))
    df = pd.DataFrame(all_data, columns=METRIC_COLUMNS)
    ttf, fts = metric_tables(df)
    output_file_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(output_file_path, sheet_name='Detailed Data', index=False)
    ttf.to_csv(output_file_path.parent / 'bi_ttf.csv', index=False)
    fts.to_csv(output_file_path.parent / 'bi_ft.csv', index=False)
    print(f'Trials with qualifying fluency: {len(df)}; TTF retained: {len(ttf)}; FTS retained: {len(fts)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='~/Desktop/phase_labelled')
    parser.add_argument('--output', default='~/Desktop/participant_metrics.xlsx')
    args = parser.parse_args()
    process_folder(args.input, args.output)
