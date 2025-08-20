#!/usr/bin/env python3
"""
Example Runner

This script runs all examples and generates JSON files that can be 
imported directly into Node-RED.

Usage:
    python run_all_examples.py

All generated JSON files will be saved in the current directory.
"""

import os
import sys
import subprocess
import time

def run_example(script_name, description):
    """Run a single example script."""
    print(f"\n{'='*60}")
    print(f"🚀 Running: {description}")
    print(f"📄 Script: {script_name}")
    print('='*60)
    
    try:
        start_time = time.time()
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, 
                              text=True, 
                              cwd=os.path.dirname(__file__))
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(result.stdout)
            print(f"✅ Success! Generated in {duration:.2f} seconds")
            return True
        else:
            print(f"❌ Error running {script_name}:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Exception running {script_name}: {e}")
        return False

def main():
    """Run all example scripts."""
    print("🎯 NodeRED Flow Generator - Example Runner")
    print("=" * 60)
    print("This will generate Node-RED compatible JSON files from all examples.")
    
    # List of examples to run
    examples = [
        ("01_basic_mqtt_http.py", "Basic MQTT to HTTP Bridge"),
        ("02_data_processing_pipeline.py", "IoT Data Processing Pipeline"),  
        ("03_subflow_example.py", "Reusable Subflow Components"),
        ("04_iot_dashboard.py", "Complete IoT Monitoring Dashboard")
    ]
    
    successful = 0
    failed = 0
    
    # Run each example
    for script, description in examples:
        if run_example(script, description):
            successful += 1
        else:
            failed += 1
    
    # Summary
    print(f"\n{'='*60}")
    print(f"📊 EXECUTION SUMMARY")
    print(f"{'='*60}")
    print(f"✅ Successful: {successful}/{len(examples)}")
    print(f"❌ Failed: {failed}/{len(examples)}")
    
    if successful > 0:
        print(f"\n📁 Generated JSON Files:")
        json_files = [f for f in os.listdir('.') if f.endswith('.json')]
        for json_file in sorted(json_files):
            file_size = os.path.getsize(json_file)
            print(f"   • {json_file} ({file_size:,} bytes)")
        
        print(f"\n🚀 Ready to Import:")
        print(f"   1. Open Node-RED in your browser")
        print(f"   2. Go to Menu → Import")
        print(f"   3. Select 'select a file to import'")
        print(f"   4. Choose any of the generated .json files")
        print(f"   5. Click 'Import' to add the flow to your workspace")
        
        print(f"\n💡 Tips:")
        print(f"   • Each example demonstrates different concepts")
        print(f"   • Start with 01_basic_mqtt_http.json for simple flows")
        print(f"   • Use 04_iot_dashboard.json for complex real-world patterns")
        print(f"   • Customize the flows by editing the Python scripts")
    
    if failed > 0:
        print(f"\n⚠️  Some examples failed. Check error messages above.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)