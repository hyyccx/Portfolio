# Open/Create project
open_project -reset fir_hls_project
set_top fir

# Add implementation files
add_files "C:/Users/bense/Desktop/langchain/HLSPilot-HLSPilot-v0/benchmark/fir/fir.cpp"
add_files C:/Users/bense/Desktop/langchain/hlstest/fir/fir.h
add_files -tb C:/Users/bense/Desktop/langchain/hlstest/fir/fir_test.cpp

# Setup solution
open_solution "solution1" -flow_target vivado
set_part {xcvu9p-flga2104-2-i}
create_clock -period 10 -name default

# Configure interface
config_interface -m_axi_alignment_byte_size 64 -m_axi_latency 64 -m_axi_max_widen_bitwidth 512
config_rtl -register_reset_num 3

# C simulation
csim_design

# High-level synthesis
csynth_design

# RTL verification
cosim_design -trace_level all

# Export design
export_design -format ip_catalog

# Close project
close_project

# Display performance details at the end
puts "\n============================================"
puts "            Module Latency Report            "
puts "============================================"

# 讀取性能與資源估計的詳細報告
set report_file "./fir_hls_project/solution1/syn/report/fir_csynth.rpt"
if {[file exists $report_file]} {
    set f [open $report_file r]
    set content [read $f]
    close $f
    
    # 首先設定預設時鐘週期並嘗試從報告中提取
    set target_clock 10.0
    if {[regexp {Target.*?([0-9.]+) *ns} $content match clock_val]} {
        set target_clock [string trim $clock_val]
    }
    
    # 嘗試尋找模組延遲信息的表格
    puts "模組 & 迴圈詳細資訊:"
    puts "--------------------------------------------------------------"
    puts "模組名稱           Latency(cycles)   Latency(ns)   Interval"
    puts "--------------------------------------------------------------"
    
    # 尋找主模組 (fir) 的延遲
    if {[regexp {fir[^\n]*\n[^\n]*\| *([0-9]+) *\| *([0-9]+) *\|} $content match min_latency max_latency]} {
        # 計算納秒延遲
        set min_ns [expr $min_latency * $target_clock]
        set max_ns [expr $max_latency * $target_clock]
        
        puts [format "%-20s %-15s %-15s %-10s" "fir" $min_latency [format "%.3f" $min_ns] "-"]
    }
    
    # 尋找子模組或函數的延遲
    set lines [split $content "\n"]
    set module_section_start 0
    
    foreach line $lines {
        # 尋找包含 Instance 和 Module 的行作為標記
        if {[string first "Instance" $line] != -1 && [string first "Module" $line] != -1} {
            set module_section_start 1
            continue
        }
        
        # 如果已經進入 Instance 區段並找到模組信息
        if {$module_section_start && [regexp {\| *([^ |]+) *\| *([^ |]+) *\| *([0-9]+) *\| *([0-9]+) *\|} $line match instance module min_lat max_lat]} {
            # 計算納秒延遲
            set min_ns [expr $min_lat * $target_clock]
            set max_ns [expr $max_lat * $target_clock]
            
            puts [format "%-20s %-15s %-15s %-10s" $module $min_lat [format "%.3f" $min_ns] "-"]
        }
        
        # 如果發現空行或其他標記，退出 Instance 區段
        if {$module_section_start && [string trim $line] == ""} {
            break
        }
    }
    
    # 尋找迴圈的延遲
    set loop_section_start 0
    
    foreach line $lines {
        if {[string first "Loop Name" $line] != -1} {
            set loop_section_start 1
            continue
        }
        
        if {$loop_section_start && [regexp {\| *([^ |]+) *\| *([0-9]+) *\| *([0-9]+) *\|} $line match loop_name min_lat max_lat]} {
            # 計算納秒延遲
            set min_ns [expr $min_lat * $target_clock]
            set max_ns [expr $max_lat * $target_clock]
            
            puts [format "%-20s %-15s %-15s %-10s" "Loop: $loop_name" $min_lat [format "%.3f" $min_ns] "-"]
        }
        
        if {$loop_section_start && [string trim $line] == ""} {
            break
        }
    }
    
    # 顯示基本模組信息表格
    puts "\n模組資源使用情況:"
    puts "----------------------------------------------------------------"
    puts "模組名稱           BRAM    DSP     FF      LUT     URAM"
    puts "----------------------------------------------------------------"
    
    # 正則表達式尋找資源使用情況
    if {[regexp {DSP[^\n]*\n[^\n]*\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|} $content match bram dsp ff lut uram]} {
        puts [format "%-20s %-8s %-8s %-8s %-8s %-8s" "fir" [string trim $bram] [string trim $dsp] [string trim $ff] [string trim $lut] [string trim $uram]]
    }
    
    # 顯示時序信息
    puts "\n時序資訊:"
    puts "-----------------------------------"
    
    if {[regexp {Timing:.*?Target.*?Estimated.*?Uncertainty.*?\n[^\n]*\|([^|]+)\|([^|]+)\|([^|]+)\|} $content match target estimated uncertainty]} {
        puts [format "Target:     %s ns" [string trim $target]]
        puts [format "Estimated:  %s ns" [string trim $estimated]]
        puts [format "Uncertainty:%s ns" [string trim $uncertainty]]
    }
    
    # 顯示 Fmax 信息
    if {[regexp {Estimated Fmax: *([0-9.]+) *MHz} $content match fmax]} {
        puts [format "Estimated Fmax: %s MHz" $fmax]
    }
    
} else {
    puts "無法找到報告文件: $report_file"
    puts "請確保綜合已完成並生成了報告文件。"
}