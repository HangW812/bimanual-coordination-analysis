import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np
from matplotlib.lines import Line2D  # Import for custom legend

# Define path to the Excel file
file_path = 'task_1.7.xlsx'

# Read the Excel file
xls = pd.ExcelFile(file_path)

# Create a new folder for the graphs
output_folder = 'Figure_2.7'
if not os.path.exists(output_folder):
    os.mkdir(output_folder)

# Loop through each sheet in the Excel file
for sheet_name in xls.sheet_names:
    df = xls.parse(sheet_name)

    # Check for necessary columns in the data
    if all(col in df.columns for col in ['ltime', 'ly', 'ry', 'rtime', 'normalized difference']):
        # Adjust ltime and rtime by subtracting the earliest timestamp
        earliest_time = min(df['ltime'].min(), df['rtime'].min())
        df['ltime'] = (df['ltime'] - earliest_time) / 1000
        df['rtime'] = (df['rtime'] - earliest_time) / 1000
        
        fig, ax1 = plt.subplots(figsize=(14, 8))
        
        # Scatter plot for ly vs adjusted ltime and ry vs adjusted rtime
        ax1.scatter(df['ltime'], df['ly'], color='blue', label='ly', s=10)
        ax1.scatter(df['rtime'], df['ry'], color='red', label='ry', s=10)
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('Height of each hand')
        
        # Define green feedback points
        green_mask = abs(df['normalized difference']) < 0.15
        green_times = df['ltime'][green_mask]
        
        # Position the green feedback bar right above the x-axis
        bar_position = ax1.get_ylim()[0] + 0.05 * (ax1.get_ylim()[1] - ax1.get_ylim()[0])
        ax1.scatter(green_times, [bar_position] * len(green_times), color='green', marker='s', s=100, label='estimated green feedback')
        
        # Create custom legend
        legend_elements = [
            Line2D([0], [0], marker='o', color='w', markerfacecolor='blue', markersize=10, label='ly'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markersize=10, label='ry'),
            Line2D([0], [0], marker='s', color='w', markerfacecolor='green', markersize=10, label='estimated green feedback')
        ]
        ax1.legend(handles=legend_elements, loc='upper left')

        # Set plot title and save the plot
        plt.title(f'Height Trends for student: {sheet_name}')
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f'{sheet_name}.png'))
        plt.close()

print(f"Plots saved in '{output_folder}'")
