
# 打開/創建項目
open_project -reset cordic_hls_project
set_top cordic

# 只保留優化後的實現
add_files "C:/Users/bense/Desktop/langchain/HLSPilot-HLSPilot-v0/benchmark/cordic/optimized_cordic.cpp"
add_files C:/Users/bense/Desktop/langchain/hlstest/cordic/cordic.h
add_files -tb C:/Users/bense/Desktop/langchain/hlstest/cordic/cordic_tb.cpp

# 設置解決方案
open_solution "solution1" -flow_target vivado
set_part {xcvu9p-flga2104-2-i}
create_clock -period 10 -name default

# 配置接口
config_interface -m_axi_alignment_byte_size 64 -m_axi_latency 64 -m_axi_max_widen_bitwidth 512
config_rtl -register_reset_num 3

# 執行C模擬
csim_design

# 進行高層次合成
csynth_design

# 進行RTL驗證
cosim_design -trace_level all

# 導出設計
export_design -format ip_catalog

# 結束專案
close_project

# 確保腳本完成後退出
quit