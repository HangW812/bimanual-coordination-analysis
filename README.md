# Bimanual Coordination Analysis

Research scripts and analytical workflows for investigating bodily action, sensorimotor coordination, and mathematical thinking in digital learning environments.

This collection of Python scripts focuses on touchscreen-based hand-tracking data, bimanual coordination, exploration–fluency transitions, and the relationship between movement and mathematical reasoning. It is shared as a methodological resource to support research transparency, adaptation, and further development in embodied learning and mathematics education.

## Related publication

Wei, H., Bos, R., & Drijvers, P. (2026). An embodied approach to covariational reasoning: a hand-tracking study. *Educational Studies in Mathematics, 121*, 119–142. https://doi.org/10.1007/s10649-025-10435-8

## Scope and status

This collection contains research scripts organized by analytical function to facilitate understanding, adaptation, and reuse across datasets. It is intended as a methodological resource for analysing bimanual coordination and sensorimotor interaction in digital learning environments. The related article provides the reference for the published methodology (Sections 3.5.1, 3.6, and 4.1.2). No participant-level data are included.

## Input data and upstream processing

The analysis starts with structured interaction data derived from Numworx logs. For general-purpose log parsing, cleaning, and conversion into structured workbooks, refer to the companion [numworx-log-parser](https://github.com/HangW812/numworx-log-parser) repository. Upstream processing is outside the scope of this collection.

The expected input is a participant-level Excel workbook with task-specific worksheets containing `timestamp` (event time in milliseconds, as assumed by these scripts), `dragging` (dragging status), `evx` (horizontal coordinate), and `evy` (vertical coordinate). `extract_bimanual_trajectories.py` separates the left- and right-hand drag records for subsequent analysis.

## Getting started

Install Python and the dependencies:

```bash
python -m pip install -r requirements.txt
```

The dependency list is based on the script imports. These are standalone scripts, not a package. Read each script and set its input/output paths in a local working copy before execution. Some use `~/Desktop/` paths; the correlation scripts and hand-trajectory plot use paths relative to the current working directory. Use separate output folders and avoid overwriting source data.

For example, after preparing the input workbooks and configuring paths, run:

```bash
python scripts/01_preprocessing/extract_bimanual_trajectories.py
```

The main analysis can then be run with the following commands (default paths are on the Desktop; use `--help` to customize the paths):

```bash
python scripts/02_phase_detection/detect_fluency_phases.py
python scripts/03_metrics/extract_participant_metrics.py
python scripts/05_statistics/correlate_ttf_with_learning.py
python scripts/05_statistics/correlate_fts_with_learning.py
```

Prepare the COV assessment CSV before running the correlation scripts. Participant identifiers must be unique across datasets and match the assessment file. If identifiers overlap, assign consistent unique identifiers before combining workbooks. Run the optional scripts as needed.

## Workflow at a glance

The movement metrics considered here are **Time to Fluency (TTF)** and **Fluency Time Sum (FTS)**.

```mermaid
flowchart TD
    A["Structured interaction workbooks"] --> B["Extract left/right drag events"]
    B --> C["Synchronize and identify phases"]
    C --> D["Extract TTF and FTS"]
    C --> E["Task-level summaries (optional)"]
    D --> F["Apply TTF and FTS exclusions; export CSVs"]
    F --> G["Correlate with assessment scores"]
    C --> H["Reorganize by task"]
    H --> I["Plot hand trajectories (optional)"]
    D --> J["Plot participant metrics (optional)"]
```

The workflow illustrates the relationships between the analytical procedures. Individual scripts can be used or adapted depending on the research objectives and data structure.

## Step-by-step script guide

| Step | Script | Expected input | Output / purpose |
| --- | --- | --- | --- |
| 1. Drag-event extraction | [extract_bimanual_trajectories.py](scripts/01_preprocessing/extract_bimanual_trajectories.py) | `Individual_L2/`: Excel sheets containing `dragging`, `evx`, `evy`, `timestamp` | `Bimanual_p4/`: `lx`, `ly`, `ltime`, `rx`, `ry`, `rtime` |
| 2. Synchronization and phases | [detect_fluency_phases.py](scripts/02_phase_detection/detect_fluency_phases.py) | `Bimanual_p4/`: task sheets `1.1`–`1.7`, `ltime`, `rtime`, `ly`, `ry` | `phase_labelled/`: aligned right-hand values, target positions, deviation, relative time in seconds, smoothed deviation, `phase`, `rephase` |
| 3. Metric extraction and screening | [extract_participant_metrics.py](scripts/03_metrics/extract_participant_metrics.py) | `phase_labelled/` | `participant_metrics.xlsx` (`Detailed Data`): `student_id`, `task`, `time_to_fluency`, `fluency_time_sum`; separate screened `bi_ttf.csv` and `bi_ft.csv` |
| 3a. Task summaries | [summarize_task_metrics.py](scripts/03_metrics/summarize_task_metrics.py) | `phase_labelled/` | `task_metrics.xlsx`: metric-specific counts and means by task, plus unfiltered qualifying-trial detail sheets without participant IDs |
| 4. Assessment associations | [correlate_ttf_with_learning.py](scripts/05_statistics/correlate_ttf_with_learning.py), [correlate_fts_with_learning.py](scripts/05_statistics/correlate_fts_with_learning.py) | `bi_ttf.csv` or `bi_ft.csv`, and `prepost_data_COV.csv` | Participant-level mean movement metrics; Spearman correlations with COV `pretest`, `posttest`, and `overall dif`; printed results and sample sizes |
| 5a. Task-oriented workbooks | [reorganize_data_by_task.py](scripts/01_preprocessing/reorganize_data_by_task.py) | `phase_labelled/` | `task_1.1.xlsx`–`task_1.7.xlsx` (where data exist), one sheet per participant |
| 5b. Hand traces | [plot_hand_trajectories.py](scripts/06_visualization/plot_hand_trajectories.py) | `task_1.7.xlsx` by default, with original hand coordinates/times and normalized deviation | PNGs of left/right trajectories with estimated green feedback |
| 5c. Metric plots | [plot_participant_metrics.py](scripts/06_visualization/plot_participant_metrics.py) | `participant_metrics.xlsx` (`Detailed Data`) | PNGs of participant-level TTF and FTS across tasks, using metric-specific screening limits |

### Data preparation notes

- The code uses `1.1`–`1.7` as worksheet IDs; the article describes seven bimanual tasks in Module 2. Verify the mapping against the original task design.
- The trajectory extraction script takes the first seven sheets and splits drag events by horizontal coordinate 100. It concatenates streams by row index; the phase scripts perform timestamp matching. Separate the output into appropriate NL/CN inputs before proceeding.
- The phase scripts assume input timestamps in milliseconds, convert elapsed time to seconds, match right-hand samples within ±20 ms of left-hand samples, and divide absolute position deviation by 50. Confirm the coordinate calibration and time units for new tasks.
- Prepare the correlation input CSVs separately. Both scripts rename `StudentID` to `student_id` and average task-level metrics per participant. 

## Methodological notes

Task-specific parameters, including target-coordinate mappings, smoothing windows, movement deviation thresholds, minimum fluency durations, and trial-exclusion criteria, should be checked against the task design and research objectives before reuse. Refer to Section 3.6 of the publication when applying the published methodology.

## Implementation considerations

- **Fluency Time Sum (FTS):** the two metric scripts calculate the sum of timestamp differences after selecting fluency rows. This spans the first and last fluency sample and can include intervening exploration intervals. For new analyses, evaluate a sum of separate contiguous fluency episodes with explicit boundary conventions. 
- **Visualization:** the green feedback in the hand-trace script is estimated using a normalized deviation threshold of 0.15. Its time axis uses the original time units. The metric plotting script may need adjustment when a group contains only one participant.

## Data access, citation and reuse

No original participant records, videos, workbooks, or assessment CSVs are distributed. The related article describes the data-access restrictions and availability of analysis code. Use otherwise authorized data when adapting the methods.

Please cite the related article when discussing the study or its methodology, and the specific software release when using the code. Contributions and methodological extensions are welcome subject to the applicable reuse permissions.

## License

Copyright © 2026 Utrecht University.

Developed by Hang Wei at the Freudenthal Institute, Utrecht University.

This software is released under the MIT License. See the [LICENSE](LICENSE) file for details.
