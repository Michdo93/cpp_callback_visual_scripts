#!/usr/bin/env python3

import pandas as pd
import numpy as np
from bokeh.plotting import figure, output_file, show
from bokeh.models import DatetimeTickFormatter
from datetime import datetime
import os

# Define the data directory as an absolute path
DATA_DIR = "/home/simulations/ros2_sims_ws/src/cpp_callback_visual_scripts/"

def load_timing_data(csv_file):
    """Load timing data from CSV file"""
    # Use absolute path by joining with DATA_DIR
    full_path = os.path.join(DATA_DIR, csv_file)
    
    if not os.path.exists(full_path):
        print(f"Warning: {full_path} not found")
        return pd.DataFrame()
    
    df = pd.read_csv(full_path)
    if df.empty:
        print(f"Warning: {full_path} is empty")
        return df
    
    # Convert timestamp from microseconds to datetime
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='us')
    df['end_datetime'] = df['datetime'] + pd.to_timedelta(df['duration_ms'], unit='ms')
    
    return df

def create_visualization():
    """Create Bokeh visualization from CSV timing data"""
    
    print(f"Looking for data files in: {DATA_DIR}")
    
    # Load data
    timer_counter_df = load_timing_data('timer_counter_timings.csv')
    main_task_df = load_timing_data('main_task_timings.csv')
    
    if timer_counter_df.empty and main_task_df.empty:
        print("No timing data found. Make sure to run the C++ program first.")
        return
    
    # Prepare data for visualization
    segment_types = []
    ranges_timer_counter = []
    ranges_main_task = []
    
    if not timer_counter_df.empty:
        segment_types.append('callback timer_counter')
        for _, row in timer_counter_df.iterrows():
            ranges_timer_counter.append((
                row['datetime'], 
                row['end_datetime'], 
                pd.Timedelta(milliseconds=row['duration_ms'])
            ))
        
        print(f"Loaded {len(ranges_timer_counter)} timer_counter executions")
        print(f"Duration stats: min={timer_counter_df['duration_ms'].min():.2f}ms, "
              f"max={timer_counter_df['duration_ms'].max():.2f}ms, "
              f"avg={timer_counter_df['duration_ms'].mean():.2f}ms")
    
    if not main_task_df.empty:
        segment_types.append('callback main_task')
        for _, row in main_task_df.iterrows():
            ranges_main_task.append((
                row['datetime'], 
                row['end_datetime'], 
                pd.Timedelta(milliseconds=row['duration_ms'])
            ))
        
        print(f"Loaded {len(ranges_main_task)} main_task executions")
        print(f"Duration stats: min={main_task_df['duration_ms'].min():.2f}ms, "
              f"max={main_task_df['duration_ms'].max():.2f}ms, "
              f"avg={main_task_df['duration_ms'].mean():.2f}ms")
    
    if not segment_types:
        print("No valid timing data to visualize")
        return
    
    # Create the figure - save HTML to the centralized directory
    html_output_path = os.path.join(DATA_DIR, "robot_status_timing_analysis.html")
    output_file(html_output_path)
    
    fig = figure(
        title='Robot Status callbacks and publications',
        x_axis_label='time',
        y_range=segment_types,
        width=1800,
        height=900,
        x_axis_type='datetime'
    )
    
    fig.title.align = 'center'
    fig.title.text_font_size = '40px'
    fig.xaxis[0].formatter = DatetimeTickFormatter()
    fig.xaxis[0].axis_label_text_font_size = '30px'
    fig.yaxis[0].major_label_text_font_size = '25px'
    
    line_width = 60
    
    # Add timer_counter data (red)
    if ranges_timer_counter:
        timer_counter_y_pos = segment_types.index('callback timer_counter')
        for i, duration in enumerate(ranges_timer_counter):
            duration_begin, duration_end, _ = duration
            
            fig.line(
                x=[duration_begin, duration_end],
                y=['callback timer_counter', 'callback timer_counter'],
                color='red',
                line_width=line_width,
            )
            
            # Add vertical START line
            fig.line(
                x=[duration_begin, duration_begin],
                y=[timer_counter_y_pos, timer_counter_y_pos + 0.4],
                color='red',
                line_width=3,
            )
            
            # Add vertical END line
            fig.line(
                x=[duration_end, duration_end],
                y=[timer_counter_y_pos, timer_counter_y_pos - 0.4],
                color='red',
                line_width=3,
            )
            
            # Only show START/END text for every 3rd callback to reduce clutter
            if i % 3 == 0:
                fig.text(
                    x=[duration_begin], y=[timer_counter_y_pos + 0.45],
                    text=["START"],
                    text_font_size='8pt',
                    text_baseline="bottom",
                    text_align="center",
                    color='red'
                )
                
                fig.text(
                    x=[duration_end], y=[timer_counter_y_pos - 0.45],
                    text=["END"],
                    text_font_size='8pt',
                    text_baseline="top",
                    text_align="center",
                    color='red'
                )
    
    # Add main_task data (blue)
    if ranges_main_task:
        main_task_y_pos = segment_types.index('callback main_task')
        for duration in ranges_main_task:
            duration_begin, duration_end, _ = duration
            
            fig.line(
                x=[duration_begin, duration_end],
                y=['callback main_task', 'callback main_task'],
                color='blue',
                line_width=line_width,
            )
            
            # Add vertical START line
            fig.line(
                x=[duration_begin, duration_begin],
                y=[main_task_y_pos, main_task_y_pos + 0.4],
                color='blue',
                line_width=3,
            )
            
            # Add vertical END line
            fig.line(
                x=[duration_end, duration_end],
                y=[main_task_y_pos, main_task_y_pos - 0.4],
                color='blue',
                line_width=3,
            )
            
            fig.text(
                x=[duration_begin], y=[main_task_y_pos + 0.45],
                text=["START"],
                text_font_size='10pt',
                text_baseline="bottom",
                text_align="center",
                color='blue'
            )
            
            fig.text(
                x=[duration_end], y=[main_task_y_pos - 0.45],
                text=["END"],
                text_font_size='10pt',
                text_baseline="top",
                text_align="center",
                color='blue'
            )
    
    show(fig)
    print(f"\nVisualization saved to {html_output_path}")

if __name__ == "__main__":
    create_visualization()