"""Spearman correlations of participant-average TTF with COV assessment scores."""
import argparse
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

METRIC = 'time_to_fluency'


def read_table(path):
    # Read IDs as strings to preserve leading zeros and avoid numeric coercion.
    df = pd.read_csv(Path(path).expanduser(), dtype=str)
    df = df.rename(columns={'StudentID': 'student_id'})
    df['student_id'] = df['student_id'].str.strip()
    return df.dropna(subset=['student_id']).loc[lambda d: d['student_id'] != '']


def correlate(metric_path, assessment_path):
    bimanual = read_table(metric_path)
    assessment = read_table(assessment_path)
    bimanual[METRIC] = pd.to_numeric(bimanual[METRIC], errors='coerce')
    # Apply the metric-specific published exclusion before averaging trials.
    bimanual = bimanual.loc[(bimanual[METRIC] >= 0) & (bimanual[METRIC] <= 150)]
    print(f'Eligible TTF trial rows: {len(bimanual)}')
    aggregated = bimanual.groupby('student_id', as_index=False)[METRIC].mean()
    scores = ['pretest', 'posttest', 'overall dif']
    # All score columns must represent the five COV items, not overall FT.
    for column in scores:
        assessment[column] = pd.to_numeric(assessment[column], errors='coerce')
    merged = assessment[['student_id', *scores]].merge(aggregated, on='student_id', validate='one_to_one')
    for score in scores:
        pair = merged[[score, METRIC]].dropna()
        if len(pair) < 2 or pair[score].nunique() < 2 or pair[METRIC].nunique() < 2:
            print(f'{score} vs. {METRIC}: insufficient variation (n={len(pair)})')
            continue
        r, p = spearmanr(pair[score], pair[METRIC])
        print(f'{score} vs. {METRIC}: Spearman r = {r:.3f}, p-value = {p:.3f}, n = {len(pair)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metrics', default='~/Desktop/bi_ttf.csv')
    parser.add_argument('--assessment', default='~/Desktop/prepost_data_COV.csv')
    args = parser.parse_args()
    correlate(args.metrics, args.assessment)
