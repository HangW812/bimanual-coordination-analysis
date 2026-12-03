"""Summarize qualifying fluency metrics by task (optional descriptive analysis)."""
import argparse
from pathlib import Path
import pandas as pd
from extract_participant_metrics import TASKS, METRIC_COLUMNS, extract_info_from_excel, metric_tables


def process_folder(input_folder, output_file_path):
    input_folder = Path(input_folder).expanduser()
    output_file_path = Path(output_file_path).expanduser()
    if output_file_path.parent.resolve() == input_folder.resolve():
        raise ValueError('Use an output directory separate from the phase-labelled input folder')
    data = []
    for path in sorted(input_folder.glob('*.xlsx')):
        if not path.name.startswith('~$'):
            data.extend(extract_info_from_excel(path, path.stem))
    df = pd.DataFrame(data, columns=METRIC_COLUMNS)
    ttf, fts = metric_tables(df)
    rows = []
    for task in TASKS:
        tt = ttf.loc[ttf['task'] == task, 'time_to_fluency']
        ft = fts.loc[fts['task'] == task, 'fluency_time_sum']
        rows.append({'task': task, 'valid_ttf_count': len(tt), 'valid_fts_count': len(ft),
                     'average_time_to_fluency': tt.mean(), 'average_fluency_time_sum': ft.mean()})
    output_file_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
        pd.DataFrame(rows).to_excel(writer, sheet_name='Summary', index=False)
        for task in TASKS:
            details = df.loc[df['task'] == task].drop(columns='student_id')
            if not details.empty:
                details.to_excel(writer, sheet_name=f'Task {task}', index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='~/Desktop/phase_labelled')
    parser.add_argument('--output', default='~/Desktop/task_metrics.xlsx')
    args = parser.parse_args()
    process_folder(args.input, args.output)
