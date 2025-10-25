# Create a project
open_project -reset merge_sort_proj

# Add design files
add_files C:/Users/bense/Desktop/langchain/hlstest/merge_sort/optimized_merge_sort.cpp
add_files C:/Users/bense/Desktop/langchain/hlstest/merge_sort/merge_sort.h

# Add testbench files
add_files -tb C:/Users/bense/Desktop/langchain/hlstest/merge_sort/merge_tb.cpp

# Set the top-level function
set_top merge_sort

# Create solution
open_solution "solution1"

# Set the target FPGA device
set_part {xczu7ev-ffvc1156-2-e}

# Set the clock period (ns)
create_clock -period 10 -name default

# Configure interface
config_interface -m_axi_latency 64
config_interface -m_axi_offset off
config_interface -register_io off

# Configure compile settings
config_compile -name_max_length 256
config_compile -pipeline_loops 64

# Configure export settings
config_export -format ip_catalog
config_export -rtl verilog
config_export -vivado_optimization_level 2
config_export -vivado_phys_opt place

# Run C simulation
csim_design

# Run C synthesis
csynth_design

# Run C/RTL co-simulation
cosim_design

# Export RTL design
export_design -rtl verilog -format ip_catalog

# Exit
exit