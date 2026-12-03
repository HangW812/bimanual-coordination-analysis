import os
import pandas as pd
import matplotlib.pyplot as plt
# Load your data from an Excel file
file_path = '~/Desktop/participant_metrics.xlsx'
filtered_new_data = pd.read_excel(file_path)

# Apply metric-specific exclusions independently; retain gaps in each trace.
filtered_new_data['time_to_fluency'] = pd.to_numeric(filtered_new_data['time_to_fluency'], errors='coerce')
filtered_new_data['fluency_time_sum'] = pd.to_numeric(filtered_new_data['fluency_time_sum'], errors='coerce')
valid_trial = filtered_new_data['time_to_fluency'].notna() & (filtered_new_data['time_to_fluency'] >= 0)
filtered_new_data = filtered_new_data.loc[valid_trial].copy()
filtered_new_data['time_to_fluency'] = filtered_new_data['time_to_fluency'].where(filtered_new_data['time_to_fluency'].between(0, 150))
filtered_new_data['fluency_time_sum'] = filtered_new_data['fluency_time_sum'].where(filtered_new_data['fluency_time_sum'].between(3, 400))
filtered_new_data = filtered_new_data.dropna(subset=['time_to_fluency', 'fluency_time_sum'], how='all')
# Assuming your data is loaded into a DataFrame called filtered_new_data
# Get the path to the desktop and create the 'FG' folder if it doesn't exist
desktop_path = os.path.join(os.path.expanduser("~"), "Desktop", "FG")
os.makedirs(desktop_path, exist_ok=True)

students = filtered_new_data['student_id'].unique()

# Group students in sets of 10
group_size = 10
for group_start in range(0, len(students), group_size):
    group_students = students[group_start:group_start + group_size]
    
    fig, axs = plt.subplots(len(group_students), 2, figsize=(14, 4 * len(group_students)), sharex=True, squeeze=False)
    
    for i, student in enumerate(group_students):
        student_data = filtered_new_data[filtered_new_data['student_id'] == student]
        
        # Plot Time to Fluency for this student
        axs[i, 0].plot(student_data['task'], student_data['time_to_fluency'], marker='o', color='skyblue')
        axs[i, 0].set_title(f'Student {student} - Time to Fluency')
        axs[i, 0].set_ylabel('Time to Fluency (seconds)')
        axs[i, 0].set_ylim(0, 150)
        
        # Plot Fluency Time Sum for this student
        axs[i, 1].plot(student_data['task'], student_data['fluency_time_sum'], marker='o', color='lightgreen')
        axs[i, 1].set_title(f'Student {student} - Fluency Time Sum')
        axs[i, 1].set_ylabel('Fluency Time Sum (seconds)')
        axs[i, 1].set_ylim(0, 400)
    
    # Label x-axis for the last row of plots
    for ax in axs[-1, :]:
        ax.set_xlabel('Task')

    plt.tight_layout()
    
    # Save the figure
    figure_filename = f"Student_Group_{group_start+1}_to_{group_start + len(group_students)}.png"
    plt.savefig(os.path.join(desktop_path, figure_filename))
    plt.close(fig)  # Close the figure to free up memory

print(f"Figures saved in {desktop_path}")