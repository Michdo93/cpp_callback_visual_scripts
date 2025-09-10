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
    
    # Load data for mutually exclusive callback groups
    listener_df = load_timing_data('mutuallyexclusive_listener_callback_timings.csv')
    detect_plants_df = load_timing_data('mutuallyexclusive_detect_plants_callback_timings.csv')
    
    if listener_df.empty and detect_plants_df.empty:
        print("No timing data found. Make sure to run the mutually exclusive callback group C++ program first.")
        return
    
    # Prepare data for visualization
    segment_types = []
    ranges_listener = []
    ranges_detect_plants = []
    
    if not listener_df.empty:
        segment_types.append('mutuallyexclusive_listener_callback')
        for _, row in listener_df.iterrows():
            ranges_listener.append((
                row['datetime'], 
                row['end_datetime'], 
                pd.Timedelta(milliseconds=row['duration_ms'])
            ))
        
        print(f"Loaded {len(ranges_listener)} mutuallyexclusive_listener_callback executions")
        print(f"Duration stats: min={listener_df['duration_ms'].min():.2f}ms, "
              f"max={listener_df['duration_ms'].max():.2f}ms, "
              f"avg={listener_df['duration_ms'].mean():.2f}ms")
    
    if not detect_plants_df.empty:
        segment_types.append('mutuallyexclusive_detect_plants_callback')
        for _, row in detect_plants_df.iterrows():
            ranges_detect_plants.append((
                row['datetime'], 
                row['end_datetime'], 
                pd.Timedelta(milliseconds=row['duration_ms'])
            ))
        
        print(f"Loaded {len(ranges_detect_plants)} mutuallyexclusive_detect_plants_callback executions")
        print(f"Duration stats: min={detect_plants_df['duration_ms'].min():.2f}ms, "
              f"max={detect_plants_df['duration_ms'].max():.2f}ms, "
              f"avg={detect_plants_df['duration_ms'].mean():.2f}ms")
    
    if not segment_types:
        print("No valid timing data to visualize")
        return
    
    # Create the figure - save HTML to the centralized directory
    html_output_path = os.path.join(DATA_DIR, "mutuallyexclusive_plant_detector_timing_analysis.html")
    output_file(html_output_path)
    
    fig = figure(
        title='Mutually Exclusive Plant Detector Callback Execution Timeline',
        x_axis_label='time',
        y_range=segment_types,
        width=1800,
        height=600,
        x_axis_type='datetime'
    )
    
    fig.title.align = 'center'
    fig.title.text_font_size = '20px'
    fig.xaxis[0].formatter = DatetimeTickFormatter()
    
    line_width = 10
    
    # Add listener_callback data (blue)
    if ranges_listener:
        listener_y_pos = segment_types.index('mutuallyexclusive_listener_callback')
        for i, duration in enumerate(ranges_listener):
            duration_begin, duration_end, _ = duration
            
            fig.line(
                x=[duration_begin, duration_end],
                y=['mutuallyexclusive_listener_callback', 'mutuallyexclusive_listener_callback'],
                color='blue',
                line_width=line_width,
            )
            
            # Add vertical START line
            fig.line(
                x=[duration_begin, duration_begin],
                y=[listener_y_pos, listener_y_pos + 0.3],
                color='blue',
                line_width=2,
            )
            
            # Add vertical END line
            fig.line(
                x=[duration_end, duration_end],
                y=[listener_y_pos, listener_y_pos - 0.3],
                color='blue',
                line_width=2,
            )
    
    # Add detect_plants_callback data (orange)
    if ranges_detect_plants:
        detect_y_pos = segment_types.index('mutuallyexclusive_detect_plants_callback')
        for duration in ranges_detect_plants:
            duration_begin, duration_end, _ = duration
            
            fig.line(
                x=[duration_begin, duration_end],
                y=['mutuallyexclusive_detect_plants_callback', 'mutuallyexclusive_detect_plants_callback'],
                color='orange',
                line_width=line_width,
            )
            
            # Add vertical START line
            fig.line(
                x=[duration_begin, duration_begin],
                y=[detect_y_pos, detect_y_pos + 0.3],
                color='orange',
                line_width=2,
            )
            
            # Add vertical END line
            fig.line(
                x=[duration_end, duration_end],
                y=[detect_y_pos, detect_y_pos - 0.3],
                color='orange',
                line_width=2,
            )
            
            # Add START/END text for service callbacks
            fig.text(
                x=[duration_begin], y=[detect_y_pos + 0.35],
                text=["START"],
                text_font_size='10pt',
                text_baseline="bottom",
                text_align="center",
                color='orange'
            )
            
            fig.text(
                x=[duration_end], y=[detect_y_pos - 0.35],
                text=["END"],
                text_font_size='10pt',
                text_baseline="top",
                text_align="center",
                color='orange'
            )
    
    show(fig)
    print(f"\nVisualization saved to {html_output_path}")
    print("\nThis visualization shows the mutually exclusive callback group execution behavior:")
    print("- Blue bars: mutuallyexclusive_listener_callback executions (image processing)")
    print("- Orange bars: mutuallyexclusive_detect_plants_callback executions (service calls)")
    print("- Notice how callbacks in DIFFERENT mutually exclusive groups can execute concurrently!")
    print("- This demonstrates that separate MutuallyExclusiveCallbackGroups enable concurrent execution!")
    print("- The key insight: callbacks within the SAME group block each other, but callbacks in DIFFERENT groups can run simultaneously!")

if __name__ == "__main__":
    create_visualization()