import pandas as pd
import os

def process_excel(input_file_path, output_file_path):
    all_sheets = pd.read_excel(input_file_path, sheet_name=None)
    
  
    sheet_names = list(all_sheets.keys())[:7]
    
    with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
        for sheet_name in sheet_names:
            df = all_sheets[sheet_name]
            
            if df.empty:
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                continue  # Skip empty sheets
            
            if not all(col in df.columns for col in ['dragging', 'evx', 'timestamp']):
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                continue  # Skip sheets that don't have the necessary columns
            
            if df['dragging'].dtype == object:
                df = df[df['dragging'].astype(str).str.upper() == 'TRUE']
            else:
                df = df[df['dragging'] == True]
            
            df = df[df['evx'].shift() != df['evx']]
            
            df = df.drop(columns=['dragging'])
            
            left_df = df[df['evx'] < 100].rename(columns={'evx': 'lx', 'evy': 'ly', 'timestamp': 'ltime'})
            right_df = df[df['evx'] > 100].rename(columns={'evx': 'rx', 'evy': 'ry', 'timestamp': 'rtime'})

            merged_df = pd.concat([left_df.reset_index(drop=True), right_df.reset_index(drop=True)], axis=1)

            final_df = merged_df[['lx', 'ly', 'ltime', 'rx', 'ry', 'rtime']]
            
            final_df.to_excel(writer, sheet_name=sheet_name, index=False)

def process_all_files(input_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    for file_name in os.listdir(input_folder):
        if file_name.endswith('.xlsx'):
            input_file_path = os.path.join(input_folder, file_name)
            output_file_path = os.path.join(output_folder, file_name)
            process_excel(input_file_path, output_file_path)

input_folder = os.path.expanduser('~/Desktop/Individual_L2')
output_folder = os.path.expanduser('~/Desktop/Bimanual_p4')

process_all_files(input_folder, output_folder)
