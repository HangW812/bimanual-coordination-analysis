import os
import pandas as pd

# Define the path to the directory containing the Excel files
folder_path = os.path.expanduser("~/Desktop/phase_labelled")

# List of task identifiers
tasks = ["1.1", "1.2", "1.3", "1.4", "1.5", "1.6", "1.7"]

# Dictionary to hold the dataframes for each task
task_data = {}

# Iterate over each file in the directory
for filename in os.listdir(folder_path):
    if filename.endswith(".xlsx"):
        # Extract student ID from the filename
        student_id = os.path.splitext(filename)[0]
        
        # Path to the Excel file
        file_path = os.path.join(folder_path, filename)
        
        # Load the Excel file
        xls = pd.ExcelFile(file_path)
        
        # Iterate over each sheet (task) in the Excel file
        for sheet_name in xls.sheet_names:
            # Check if the sheet_name is one of the tasks
            if sheet_name in tasks:
                # Read the sheet data
                df = pd.read_excel(xls, sheet_name=sheet_name)
                
                # Open a workbook only when the task has data.
                if sheet_name not in task_data:
                    task_data[sheet_name] = pd.ExcelWriter(f"task_{sheet_name}.xlsx", engine="openpyxl")
                df.to_excel(task_data[sheet_name], sheet_name=student_id, index=False)
                
# Save and close all task files
for writer in task_data.values():
    writer.close()

print("Data extraction and organization complete!")
