import os
import re
import json
import argparse
import requests
import subprocess
import tempfile
import shutil
import numpy as np
from typing import Dict, List, Any, Tuple, Optional

class HLSPilotVerifier:
    """
    負責驗證HLS優化代碼的功能正確性
    通過比較原始C/C++代碼和優化後HLS代碼的執行結果
    """
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        初始化驗證器
        
        Args:
            temp_dir: 臨時目錄路徑，用於存放編譯和執行結果
        """
        self.temp_dir = temp_dir or tempfile.mkdtemp(prefix="hlspilot_verify_")
        os.makedirs(self.temp_dir, exist_ok=True)
        
    def cleanup(self):
        """清理臨時目錄"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def compile_and_run_c_code(self, code: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        編譯並執行原始C/C++代碼
        
        Args:
            code: C/C++代碼字符串
            input_data: 測試輸入數據
            
        Returns:
            執行結果字典
        """
        # 創建臨時C++文件
        c_file_path = os.path.join(self.temp_dir, "original.cpp")
        
        # 創建測試主程式
        test_main = self._generate_test_main(code, input_data)
        
        # 寫入完整C++文件（包含測試主程式）
        with open(c_file_path, 'w', encoding='utf-8') as f:
            f.write(test_main)
        
        # 編譯C++文件
        executable_path = os.path.join(self.temp_dir, "original")
        compile_cmd = f"g++ {c_file_path} -I {self.temp_dir} -I C:/Users/bense/Desktop/langchain/HLSPilot-HLSPilot-v0/benchmark/fir -I C:/Users/bense/Desktop/langchain/json-develop/include -o {executable_path}"
        
        try:
            subprocess.run(compile_cmd, shell=True, check=True, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e:
            print(f"編譯原始代碼失敗: {str(e)}")
            try:
                # 嘗試使用 CP950（繁體中文編碼）解碼
                error_details = e.stderr.decode('cp950')
            except UnicodeDecodeError:
                try:
                    # 如果失敗，嘗試使用 UTF-8，但忽略解碼錯誤
                    error_details = e.stderr.decode('utf-8', errors='replace')
                except:
                    # 最後的後備方案
                    error_details = "無法解碼錯誤消息"
            print(f"編譯錯誤詳情: {error_details}")  # 打印詳細錯誤信息
            return {"error": "compilation_error", "details": error_details}
        
        # 執行編譯後的程式
        try:
            output_file = os.path.join(self.temp_dir, "output.txt")
            run_cmd = f"{executable_path}"
            subprocess.run(run_cmd, shell=True, check=True, cwd=self.temp_dir)
            
            # 讀取輸出結果
            if os.path.exists(output_file):
                with open(output_file, 'r') as f:
                    content = f.read().strip()
                    # 解析簡單格式: RESULT=value
                    if content.startswith("RESULT="):
                        value_str = content[7:].strip()
                        try:
                            # 嘗試轉換為數值
                            if '.' in value_str:
                                result = {"result": float(value_str)}
                            else:
                                result = {"result": int(value_str)}
                        except ValueError:
                            # 如果不是數值，保留為字符串
                            result = {"result": value_str}
                        return result
                    else:
                        return {"error": "parsing_error", "details": "Output format incorrect"}
            else:
                return {"error": "execution_error", "details": "Output file not found"}
        except subprocess.CalledProcessError as e:
            error_details = "執行錯誤"
            try:
                error_details = e.stderr.decode('cp950') if e.stderr else "未知錯誤"
            except:
                try:
                    error_details = e.stderr.decode('utf-8', errors='replace') if e.stderr else "未知錯誤"
                except:
                    pass
            return {"error": "execution_error", "details": error_details}
    
    def compile_and_run_hls_code(self, code: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        編譯並執行 HLS 代碼
        """
        # 創建臨時 HLS 文件
        hls_file_path = os.path.join(self.temp_dir, "optimized.cpp")
        
        # 準備代碼
        test_code = self._prepare_hls_for_csim(code)
        test_main = self._generate_test_main(test_code, input_data)
        
        # 寫入完整 C++ 文件
        with open(hls_file_path, 'w', encoding='utf-8') as f:
            f.write(test_main)
        
        # 保存一份測試代碼以便調試
        with open(os.path.join(self.temp_dir, "debug_optimized.cpp"), 'w', encoding='utf-8') as f:
            f.write(test_main)
        
        # 編譯 HLS 文件
        executable_path = os.path.join(self.temp_dir, "optimized")
        compile_cmd = f"g++ {hls_file_path} -std=c++11 -I {self.temp_dir} -I C:/Users/bense/Desktop/langchain/HLSPilot-HLSPilot-v0/benchmark/fir -I C:/Users/bense/Desktop/langchain/json-develop/include -o {executable_path}"
        
        try:
            compile_process = subprocess.run(compile_cmd, shell=True, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
            print(f"編譯輸出: {compile_process.stdout.decode() if compile_process.stdout else '無'}")
        except subprocess.CalledProcessError as e:
            print(f"編譯優化代碼失敗: {e.stderr.decode() if e.stderr else str(e)}")
            return {"error": "compilation_error", "details": e.stderr.decode() if e.stderr else str(e)}
        
        # 執行編譯後的程式
        try:
            output_file = os.path.join(self.temp_dir, "optimized_output.txt")
            run_cmd = f"{executable_path}"
            run_process = subprocess.run(run_cmd, shell=True, check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
            
            # 將輸出寫入文件
            with open(output_file, 'w') as f:
                f.write(run_process.stdout.decode() if run_process.stdout else '')
            
            # 讀取輸出結果
            with open(output_file, 'r') as f:
                content = f.read().strip()
                # 解析簡單格式: RESULT=value
                if content.startswith("RESULT="):
                    value_str = content[7:].strip()
                    try:
                        # 嘗試轉換為數值
                        if '.' in value_str:
                            result = {"result": float(value_str)}
                        else:
                            result = {"result": int(value_str)}
                    except ValueError:
                        # 如果不是數值，保留為字符串
                        result = {"result": value_str}
                    return result
                else:
                    return {"error": "parsing_error", "details": f"無法解析輸出: {content}"}
        except subprocess.CalledProcessError as e:
            return {"error": "execution_error", "details": e.stderr.decode() if e.stderr else str(e)}
    def compare_results(self, original_result: Dict[str, Any], optimized_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        比較原始代碼和優化代碼的執行結果
        
        Args:
            original_result: 原始代碼執行結果
            optimized_result: 優化代碼執行結果
            
        Returns:
            比較結果字典
        """
        # 檢查是否有執行錯誤
        if "error" in original_result:
            return {
                "success": False,
                "reason": f"原始代碼執行失敗: {original_result['error']}",
                "details": original_result.get("details", "")
            }
            
        if "error" in optimized_result:
            return {
                "success": False,
                "reason": f"優化代碼執行失敗: {optimized_result['error']}",
                "details": optimized_result.get("details", "")
            }
        
        # 比較執行結果
        try:
            # 檢查結果鍵是否相同
            if set(original_result.keys()) != set(optimized_result.keys()):
                return {
                    "success": False,
                    "reason": "結果包含不同的輸出變量",
                    "original_keys": list(original_result.keys()),
                    "optimized_keys": list(optimized_result.keys())
                }
            
            # 比較每個輸出值
            for key in original_result:
                original_val = original_result[key]
                optimized_val = optimized_result[key]
                
                # 處理數值型結果（允許微小誤差）
                if isinstance(original_val, (int, float)) and isinstance(optimized_val, (int, float)):
                    if not np.isclose(original_val, optimized_val, rtol=1e-5, atol=1e-8):
                        return {
                            "success": False,
                            "reason": f"數值結果不匹配: {key}",
                            "original_value": original_val,
                            "optimized_value": optimized_val
                        }
                # 處理數組型結果
                elif isinstance(original_val, list) and isinstance(optimized_val, list):
                    if len(original_val) != len(optimized_val):
                        return {
                            "success": False,
                            "reason": f"數組長度不匹配: {key}",
                            "original_length": len(original_val),
                            "optimized_length": len(optimized_val)
                        }
                    
                    for i, (orig_item, opt_item) in enumerate(zip(original_val, optimized_val)):
                        if isinstance(orig_item, (int, float)) and isinstance(opt_item, (int, float)):
                            if not np.isclose(orig_item, opt_item, rtol=1e-5, atol=1e-8):
                                return {
                                    "success": False,
                                    "reason": f"數組元素不匹配: {key}[{i}]",
                                    "original_value": orig_item,
                                    "optimized_value": opt_item
                                }
                        elif orig_item != opt_item:
                            return {
                                "success": False,
                                "reason": f"數組元素不匹配: {key}[{i}]",
                                "original_value": orig_item,
                                "optimized_value": opt_item
                            }
                # 處理其他類型結果
                elif original_val != optimized_val:
                    return {
                        "success": False,
                        "reason": f"結果不匹配: {key}",
                        "original_value": original_val,
                        "optimized_value": optimized_val
                    }
            
            # 所有結果匹配
            return {
                "success": True,
                "message": "原始代碼和優化代碼的執行結果一致"
            }
            
        except Exception as e:
            return {
                "success": False,
                "reason": "比較結果時發生錯誤",
                "details": str(e)
            }
    
    def verify_code_equivalence(self, original_code: str, optimized_code: str, test_inputs: List[Dict[str, Any]]) -> Dict[str, Any]:
            """
            驗證原始代碼和優化代碼的功能等價性
            
            Args:
                original_code: 原始C/C++代碼
                optimized_code: 優化後的HLS代碼
                test_inputs: 測試輸入數據列表
                
            Returns:
                驗證結果字典
            """
            # 複製必要的頭文件到臨時目錄
            # fir.h
            fir_h_path = "C:/Users/bense/Desktop/langchain/HLSPilot-HLSPilot-v0/benchmark/fir/fir.h"
            if os.path.exists(fir_h_path):
                shutil.copy(fir_h_path, os.path.join(self.temp_dir, "fir.h"))
                print(f"已複製 fir.h 到臨時目錄")
            else:
                print(f"警告: 無法找到 fir.h")
            
            # 創建模擬的 hls_stream.h 文件
            hls_stream_h = """
        #ifndef HLS_STREAM_H
        #define HLS_STREAM_H

        #include <queue>

        namespace hls {
            template<typename T>
            class stream {
            private:
                std::queue<T> q;
            public:
                T read() {
                    T val = q.front();
                    q.pop();
                    return val;
                }
                
                void write(const T& val) {
                    q.push(val);
                }
                
                bool empty() const {
                    return q.empty();
                }
                
                bool full() const {
                    return false;  // 簡化實現
                }
            };
        }

        #endif // HLS_STREAM_H
        """
            with open(os.path.join(self.temp_dir, "hls_stream.h"), 'w') as f:
                f.write(hls_stream_h)
            print("已創建模擬的 hls_stream.h 文件")
            
            # 創建模擬的 ap_int.h 文件
            ap_int_h = """
        #ifndef AP_INT_H
        #define AP_INT_H

        #include <cstdint>

        template<int W>
        class ap_uint {
        private:
            uint64_t val;
        public:
            ap_uint() : val(0) {}
            ap_uint(uint64_t v) : val(v) {}
            operator uint64_t() const { return val; }
            
            ap_uint& operator=(uint64_t v) { val = v; return *this; }
            ap_uint& operator+=(const ap_uint& rhs) { val += rhs.val; return *this; }
            ap_uint& operator-=(const ap_uint& rhs) { val -= rhs.val; return *this; }
            ap_uint& operator*=(const ap_uint& rhs) { val *= rhs.val; return *this; }
            ap_uint& operator/=(const ap_uint& rhs) { val /= rhs.val; return *this; }
        };

        template<int W>
        class ap_int {
        private:
            int64_t val;
        public:
            ap_int() : val(0) {}
            ap_int(int64_t v) : val(v) {}
            operator int64_t() const { return val; }
            
            ap_int& operator=(int64_t v) { val = v; return *this; }
            ap_int& operator+=(const ap_int& rhs) { val += rhs.val; return *this; }
            ap_int& operator-=(const ap_int& rhs) { val -= rhs.val; return *this; }
            ap_int& operator*=(const ap_int& rhs) { val *= rhs.val; return *this; }
            ap_int& operator/=(const ap_int& rhs) { val /= rhs.val; return *this; }
        };

        #endif // AP_INT_H
        """
            with open(os.path.join(self.temp_dir, "ap_int.h"), 'w') as f:
                f.write(ap_int_h)
            print("已創建模擬的 ap_int.h 文件")
            
            # 分析原始代碼和優化代碼中的函數簽名
            original_func_match = re.search(r'(\w+)\s+(\w+)\s*\((.*?)\)\s*\{', original_code, re.DOTALL)
            if original_func_match:
                orig_return_type, orig_func_name, orig_params = original_func_match.groups()
                print(f"原始函數簽名: {orig_return_type} {orig_func_name}({orig_params})")
            
            # 修正測試輸入數據以匹配函數簽名
            fixed_test_inputs = []
            for test_input in test_inputs:
                fixed_input = dict(test_input)  # 複製原始輸入
                
                # 確保數據類型正確
                if 'taps' in fixed_input and isinstance(fixed_input['taps'], list):
                    # 假設 taps 應該是 float 類型
                    fixed_input['taps'] = [float(x) for x in fixed_input['taps']]
                
                if 'input' in fixed_input and isinstance(fixed_input['input'], list):
                    # 如果 input 是數組，但函數需要標量，取第一個元素
                    if original_func_match and 'int input,' in orig_params:
                        fixed_input['input'] = fixed_input['input'][0] if fixed_input['input'] else 0
                
                # 添加缺少的輸出參數
                if original_func_match and '*output' in orig_params and 'output' not in fixed_input:
                    fixed_input['output'] = 0  # 預設值，將在測試代碼中轉換為指針
                
                fixed_test_inputs.append(fixed_input)
            
            verification_results = []
            
            for i, test_input in enumerate(fixed_test_inputs):
                print(f"執行測試案例 {i+1}/{len(fixed_test_inputs)}...")
                
                # 執行原始代碼
                original_result = self.compile_and_run_c_code(original_code, test_input)
                
                # 執行優化代碼
                optimized_result = self.compile_and_run_hls_code(optimized_code, test_input)
                
                # 比較結果
                comparison = self.compare_results(original_result, optimized_result)
                comparison["test_case"] = i + 1
                comparison["input"] = test_input
                
                verification_results.append(comparison)
                
                # 如果測試失敗，可以提前退出
                if not comparison["success"]:
                    break
            
            # 整體驗證結果
            overall_success = all(result["success"] for result in verification_results)
            
            return {
                "success": overall_success,
                "message": "所有測試案例通過" if overall_success else "部分測試案例失敗",
                "detailed_results": verification_results
            }
    
    def _prepare_hls_for_csim(self, hls_code: str) -> str:
        """
        準備 HLS 代碼用於 C 模擬
        """
        # 註釋掉 HLS pragma
        code = re.sub(r'(#pragma\s+HLS.*?)$', r'// \1', hls_code, flags=re.MULTILINE)
        
        # 替換 HLS 特定的頭文件引入
        code = re.sub(r'#include\s+"hls_stream\.h"', '// 已移除 hls_stream.h', code)
        code = re.sub(r'#include\s+"fir\.h"', '// 已移除 fir.h', code)
        
        # 檢查代碼中是否存在 write(val) 這樣的調用
        # 如果有，需要定義一個全局的 write 函數
        # 更寬鬆的寫法來檢查是否有 write() 調用
        has_write_call = bool(re.search(r'\bwrite\s*\(', code))
        
        # 在代碼的頂部添加必要的標頭文件和 HLS 模擬實現
        prefix = """
    #include <queue>
    #include <iostream>

    // HLS 模擬代碼
    namespace hls {
        template<typename T>
        class stream {
        private:
            std::queue<T> data;
        public:
            stream() {}
            
            void write(const T& val) { 
                data.push(val); 
            }
            
            T read() { 
                T val = data.front(); 
                data.pop(); 
                return val; 
            }
            
            bool empty() const { 
                return data.empty(); 
            }
            
            bool full() const { 
                return false; 
            }
        };
    }

    // ap_int 模擬
    template<int W>
    class ap_uint {
    private:
        unsigned long long val;
    public:
        ap_uint() : val(0) {}
        ap_uint(unsigned long long v) : val(v) {}
        operator unsigned long long() const { return val; }
    };

    // 確保 NUM_TAPS 已定義
    #ifndef NUM_TAPS
    #define NUM_TAPS 5
    #endif

    """
        
        # 如果存在全局 write 調用，添加全局 write 函數定義
        if has_write_call:
            prefix += """
// 為全局 write 調用提供實現
template<typename T>
void write(const T& val) {
    std::cout << "Global write called with value: " << val << std::endl;
}

"""
    
    # 無條件添加必要的標頭文件和 HLS 模擬實現
        code = prefix + code
        
        return code
        
    def _generate_test_main(self, code: str, input_data: Dict[str, Any]) -> str:
        """
        生成測試主程式，考慮函數參數的正確類型
        """
        # 識別函數簽名
        function_match = re.search(r'(\w+)\s+(\w+)\s*\((.*?)\)\s*\{', code, re.DOTALL)
        if not function_match:
            print("警告: 無法識別代碼中的函數")
            return code
        
        return_type, function_name, params_str = function_match.groups()
        print(f"函數簽名: {return_type} {function_name}({params_str})")
        
        # 分析參數類型
        params = []
        if params_str.strip():
            param_items = [p.strip() for p in params_str.split(',')]
            for param in param_items:
                param_parts = param.strip().split()
                if len(param_parts) >= 2:
                    param_name = param_parts[-1].replace('*', '').replace('[NUM_TAPS]', '').strip()
                    param_type = ' '.join(param_parts[:-1]).strip()
                    is_pointer = '*' in param_parts[-1]
                    is_array = '[' in param_parts[-1]
                    params.append({
                        'name': param_name,
                        'type': param_type,
                        'is_pointer': is_pointer,
                        'is_array': is_array,
                        'full_decl': param.strip()
                    })
                    print(f"參數: {param_name}, 類型: {param_type}, 指針: {is_pointer}, 陣列: {is_array}")
        
        # 顯式處理每個輸入參數的類型
        input_init_code = ""
        
        # 檢查代碼是否定義了 NUM_TAPS
        num_taps_match = re.search(r'#define\s+NUM_TAPS\s+(\d+)', code)
        num_taps = 5  # 預設值
        if num_taps_match:
            num_taps = int(num_taps_match.group(1))
        
        # 為每個參數創建適當的變數
        for param in params:
            param_name = param['name']
            if param_name in input_data:
                value = input_data[param_name]
                
                if param['is_array']:
                    # 陣列參數
                    if isinstance(value, list):
                        # 確保類型匹配 - 如果參數是 float 類型，則使用 float
                        if 'float' in param['type'].lower():
                            input_init_code += f"float {param_name}[{num_taps}] = {{"
                            input_init_code += ", ".join(str(float(x)) for x in value)
                            input_init_code += "};\n"
                        else:
                            input_init_code += f"int {param_name}[{num_taps}] = {{"
                            # 如果原始值是浮點數但目標是整數，則進行轉換
                            if all(isinstance(x, float) for x in value):
                                input_init_code += ", ".join(str(int(x * 100)) for x in value)  # 放大 100 倍
                            else:
                                input_init_code += ", ".join(str(int(x)) for x in value)
                            input_init_code += "};\n"
                    else:
                        # 非列表值給陣列參數
                        print(f"警告: 參數 {param_name} 應為陣列，但提供的是 {type(value)}")
                        if 'float' in param['type'].lower():
                            input_init_code += f"float {param_name}[{num_taps}] = {{0.0}};\n"
                        else:
                            input_init_code += f"int {param_name}[{num_taps}] = {{0}};\n"
                
                elif param['is_pointer']:
                    # 指針參數
                    if 'float' in param['type'].lower():
                        input_init_code += f"float {param_name}_val = {float(value) if isinstance(value, (int, float)) else 0.0};\n"
                        input_init_code += f"float *{param_name} = &{param_name}_val;\n"
                    else:
                        input_init_code += f"int {param_name}_val = {int(value) if isinstance(value, (int, float)) else 0};\n"
                        input_init_code += f"int *{param_name} = &{param_name}_val;\n"
                
                else:
                    # 普通標量參數
                    if isinstance(value, list) and len(value) > 0:
                        # 如果提供了列表但參數是標量，取第一個元素
                        if 'float' in param['type'].lower():
                            input_init_code += f"float {param_name} = {float(value[0])};\n"
                        else:
                            input_init_code += f"int {param_name} = {int(value[0])};\n"
                    else:
                        # 正常標量值
                        if 'float' in param['type'].lower():
                            input_init_code += f"float {param_name} = {float(value) if isinstance(value, (int, float)) else 0.0};\n"
                        else:
                            input_init_code += f"int {param_name} = {int(value) if isinstance(value, (int, float)) else 0};\n"
            
            else:
                # 參數不在輸入數據中，創建默認值
                if param['is_array']:
                    if 'float' in param['type'].lower():
                        input_init_code += f"float {param_name}[{num_taps}] = {{0.0}};\n"
                    else:
                        input_init_code += f"int {param_name}[{num_taps}] = {{0}};\n"
                elif param['is_pointer']:
                    if 'float' in param['type'].lower():
                        input_init_code += f"float {param_name}_val = 0.0;\n"
                        input_init_code += f"float *{param_name} = &{param_name}_val;\n"
                    else:
                        input_init_code += f"int {param_name}_val = 0;\n"
                        input_init_code += f"int *{param_name} = &{param_name}_val;\n"
                else:
                    if 'float' in param['type'].lower():
                        input_init_code += f"float {param_name} = 0.0;\n"
                    else:
                        input_init_code += f"int {param_name} = 0;\n"
        
        # 建立函數調用參數列表
        call_params = [param['name'] for param in params]
        
        # 結果處理方式
        result_code = ""
        if return_type.lower() == "void":
            # 找到第一個輸出參數（指針或陣列）
            output_param = next((p for p in params if p['is_pointer'] or p['is_array']), None)
            if output_param:
                if output_param['is_pointer']:
                    result_code = f"""
            // 輸出結果（指針）
            std::ofstream output_file("output.txt");
            output_file << "RESULT=" << *{output_param['name']} << std::endl;
            output_file.close();
            """
                else:
                    result_code = f"""
            // 輸出結果（陣列第一個元素）
            std::ofstream output_file("output.txt");
            output_file << "RESULT=" << {output_param['name']}[0] << std::endl;
            output_file.close();
            """
            else:
                result_code = """
            // 無輸出參數，返回固定值
            std::ofstream output_file("output.txt");
            output_file << "RESULT=OK" << std::endl;
            output_file.close();
            """
        else:
            result_code = f"""
            // 函數有返回值
            {return_type} result = {function_name}({', '.join(call_params)});
            
            // 輸出結果
            std::ofstream output_file("output.txt");
            output_file << "RESULT=" << result << std::endl;
            output_file.close();
            """
        
        # 生成測試主程式
        test_main = f"""
    #include <iostream>
    #include <fstream>
    #include <vector>
    #include <cmath>

    // 確保 NUM_TAPS 已定義
    #ifndef NUM_TAPS
    #define NUM_TAPS {num_taps}
    #endif

    // 包含原始代碼
    {code}

    int main() {{
        // 初始化測試輸入和輸出參數
    {input_init_code}
        
        // 調用測試函數
        {function_name}({', '.join(call_params)});
        
    {result_code}
        
        return 0;
    }}
    """
        return test_main
class HLSPilotLLM:
    """
    HLSPilot: LLM-based High-Level Synthesis Framework
    
    This implementation uses OpenAI's API to optimize HLS code
    based on identified code patterns.
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4o", temperature: float = 0.1, strategies_file: str = None):
        """
        Initialize the HLSPilot framework with LLM capabilities
        
        Args:
            api_key: OpenAI API key
            model: LLM model to use (default: gpt-4)
            temperature: Creativity level for LLM responses (lower = more deterministic)
            strategies_file: Path to JSON file with optimization strategies
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.strategies_file = strategies_file
        self.optimization_strategies = self._load_optimization_strategies()
        # 初始化驗證器
        self.verifier = HLSPilotVerifier()
        
    def _load_optimization_strategies(self) -> List[Dict[str, str]]:
        """
        載入優化策略知識庫
        
        返回:
            List[Dict[str, str]]: 包含優化策略描述的字典列表
        """
        # 嘗試從命令行指定的策略文件載入
        if self.strategies_file and os.path.exists(self.strategies_file):
            try:
                with open(self.strategies_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    strategies = data.get("strategies", [])
                    print(f"已從 {self.strategies_file} 載入 {len(strategies)} 個優化策略")
                    
                    # 策略快取字典 - 用於快速查詢
                    self._strategy_cache = {strategy["name"]: strategy for strategy in strategies}
                    
                    return strategies
            except Exception as e:
                print(f"載入策略文件時出錯: {str(e)}，將嘗試使用硬編碼路徑")
        
        # 嘗試從硬編碼路徑載入
        hardcoded_path = "C:/Users/bense/Desktop/langchain/optimization_strategies.json"
        if os.path.exists(hardcoded_path):
            try:
                with open(hardcoded_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    strategies = data.get("strategies", [])
                    print(f"已從 {hardcoded_path} 載入 {len(strategies)} 個優化策略")
                    
                    # 策略快取字典 - 用於快速查詢
                    self._strategy_cache = {strategy["name"]: strategy for strategy in strategies}
                    
                    return strategies
            except Exception as e:
                print(f"載入硬編碼策略文件時出錯: {str(e)}，將使用預設策略")
        
        # 如果以上都失敗，使用預設策略
        print("使用內建預設策略")
        strategies = [
            # 在這裡添加你的預設策略
        ]
        
        # 策略快取字典 - 用於快速查詢
        self._strategy_cache = {strategy["name"]: strategy for strategy in strategies}
        
        return strategies
        
    def analyze_c_code(self, code: str) -> Dict[str, Any]:
        """
        Analyze C/C++ code to determine suitable optimization strategies
        
        Args:
            code: C/C++ code string
            
        Returns:
            Dictionary with analysis results
        """
        # Detect patterns in the code to determine suitable optimizations
        loop_patterns = len(re.findall(r'for\s*\(.*\)\s*\{', code))
        array_patterns = len(re.findall(r'\[\s*\w+\s*\]', code))
        function_calls = len(re.findall(r'\w+\s*\(', code))
        nested_loops = len(re.findall(r'for\s*\(.*\).*\{.*for\s*\(', code, re.DOTALL))
        
        print(f"Analysis results:")
        print(f"- Detected {loop_patterns} loops")
        print(f"- Detected {nested_loops} nested loops")
        print(f"- Detected {array_patterns} array accesses")
        print(f"- Detected {function_calls} function calls")
        
        optimization_suggestions = []
        
        # Based on code patterns, suggest optimization strategies
        if loop_patterns > 0:
            optimization_suggestions.append({
                "strategy": "Loop Pipelining",
                "reason": f"Detected {loop_patterns} loops that could benefit from pipelining"
            })
            
            if nested_loops > 0:
                optimization_suggestions.append({
                    "strategy": "Loop Flattening",
                    "reason": f"Detected {nested_loops} nested loops that might benefit from flattening"
                })
            
            if loop_patterns > 1:
                optimization_suggestions.append({
                    "strategy": "Loop Unrolling",
                    "reason": "Multiple loops detected that might benefit from unrolling for increased parallelism"
                })
                
        if array_patterns > 0:
            optimization_suggestions.append({
                "strategy": "Array Partitioning",
                "reason": f"Detected {array_patterns} array accesses that could benefit from partitioning"
            })
            
        if function_calls > 2:
            optimization_suggestions.append({
                "strategy": "Dataflow Optimization",
                "reason": "Multiple function calls detected, suggesting a pipeline of operations"
            })
            
        return {
            "code_patterns": {
                "loops": loop_patterns,
                "nested_loops": nested_loops,
                "arrays": array_patterns,
                "function_calls": function_calls
            },
            "optimization_suggestions": optimization_suggestions
        }
    
    def generate_optimized_code_with_llm(self, code: str, analysis: Dict[str, Any]) -> str:
        """
        Generate optimized HLS code using LLM
        
        Args:
            code: Original C/C++ code
            analysis: Code analysis results
            
        Returns:
            Optimized HLS code
        """
        # Create a prompt for the LLM
        prompt = self._generate_optimization_prompt(code, analysis)
        
        # Call the OpenAI API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert in FPGA design and High-Level Synthesis."},
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                optimized_code = result["choices"][0]["message"]["content"]
                
                # Extract the code from the response if it's wrapped in markdown
                code_pattern = r"```c(?:pp)?\n(.*?)```"
                matches = re.findall(code_pattern, optimized_code, re.DOTALL)
                
                if matches:
                    return matches[0].strip()
                else:
                    return optimized_code
            else:
                print("Error: Unexpected response format from OpenAI API")
                return code
                
        except requests.exceptions.RequestException as e:
            print(f"Error calling OpenAI API: {e}")
            return code
    
    def _generate_optimization_prompt(self, code: str, analysis: Dict[str, Any]) -> str:
        """
        Generate a prompt for LLM-based HLS optimization
        
        Args:
            code: C/C++ code to optimize
            analysis: Code analysis results
            
        Returns:
            Prompt string for LLM
        """
        # Select relevant optimization strategies based on analysis
        suggested_strategies = [suggestion["strategy"] for suggestion in analysis["optimization_suggestions"]]
        selected_strategies = []
        
        for strategy in self.optimization_strategies:
            if strategy["name"] in suggested_strategies:
                selected_strategies.append(strategy)
        
        # Create the strategies section for the prompt
        strategies_text = ""
        for strategy in selected_strategies:
            strategies_text += f"### {strategy['name']}:\n"
            strategies_text += f"Description: {strategy['introduction']}\n"
            strategies_text += f"When to use: {strategy['application_scenes']}\n"
            strategies_text += f"Pragma: {strategy['parameter_description']}\n"
            strategies_text += f"Example:\n{strategy['examples']}\n\n"
        
        # Add a section specifically focused on AXI interfaces
        axi_interface_section = """
        ### Special Focus on AXI Interfaces with Dataflow:

        When using dataflow optimization with multiple functions, special care is needed for AXI interfaces:

        1. AXI interfaces should only be defined in the top-level function
        2. For dataflow structures, prefer m_axi for array parameters:
        - Use #pragma HLS INTERFACE m_axi port=array_param offset=slave bundle=MASTER_BUS
        3. Internal streams between functions do not need interface pragmas
        4. Ensure sub-functions have #pragma HLS INLINE off
        
        
        ### CRITICAL: ALL HLS PRAGMAS MUST BE PLACED INSIDE THE FUNCTION BODY, NOT IN GLOBAL SCOPE.
        
        Incorrect placement (WILL CAUSE COMPILATION ERRORS):
        ```cpp
        #pragma HLS INTERFACE s_axilite port=return  // ERROR: Outside function
        void top_function(...) {
            // function body
        }
        ```
        
        Correct placement:
        ```cpp
        void top_function(...) {
            #pragma HLS INTERFACE s_axilite port=return  // CORRECT: Inside function
            // function body
        }
        ```
        
        1. Analyze each parameter and return value of the top-level function:
        - For return values: Always use #pragma HLS INTERFACE s_axilite port=return
        - For scalar parameters (e.g., int, float): Use #pragma HLS INTERFACE s_axilite port=param_name
        - For arrays or pointers (bulk data): Use #pragma HLS INTERFACE m_axi port=param_name offset=slave bundle=mem0
        - For streaming data processing: Use #pragma HLS INTERFACE axis port=stream_name
        
        2. Ensure each m_axi interface has:
        - Correct port specification (pointing to the parameter name)
        - offset=slave setting
        - Unique bundle name (for different arrays that need parallel access)
        
        3. If using dataflow optimization, ensure:
        - hls::stream communication between internal functions
        - Appropriate INTERFACE pragma configuration
        
        4. Common issues to fix:
        - Avoid transferring large amounts of data on s_axilite interfaces
        - Avoid parallel access to the same bundle
        - Ensure all top-level function parameters have explicit interface directives
        """
        
        # Add a new section for pragma conflicts
        pragma_conflict_section = """
        ### CRITICAL PRAGMA CONFLICT RULES:
        
        *** INLINE AND PIPELINE PRAGMAS CANNOT BE USED TOGETHER IN THE SAME FUNCTION ***
        
        1. ABSOLUTELY FORBIDDEN: Using both INLINE and PIPELINE pragmas in the same function
        2. CHOOSE ONLY ONE: Either INLINE for function inlining OR PIPELINE for loop/function pipelining
        3. For datapath optimization, prefer PIPELINE over INLINE when they conflict
        
        Example of FORBIDDEN code:
        ```cpp
        void compute_func() {
            #pragma HLS INLINE          // ERROR: Cannot use both
            #pragma HLS PIPELINE II=1   // ERROR: Cannot use both
            // ...
        }
        ```
        
        Correct approaches:
        ```cpp
        // Option 1: Use PIPELINE only
        void compute_func() {
            #pragma HLS PIPELINE II=1   // CORRECT: Only pipeline
            // ...
        }
        
        // Option 2: Use INLINE only
        void helper_func() {
            #pragma HLS INLINE         // CORRECT: Only inline
            // ...
        }
        ```
        """
        
        # Add a new section for array-based implementation preference
        array_preference_section = """
        ### STRICT REQUIREMENT: MUST USE ARRAY-BASED IMPLEMENTATION ONLY
        
        *** ABSOLUTE REQUIREMENT - VIOLATION WILL MAKE THE CODE UNACCEPTABLE ***
        
        You MUST maintain the original array-based implementation:
        
        1. ABSOLUTELY FORBIDDEN: Using hls::stream in ANY form
        2. MANDATORY: Keep all array operations exactly as they are
        3. MANDATORY: Preserve the original function signature with array parameters
        4. ABSOLUTELY FORBIDDEN: Changing array parameters to stream parameters
        
        *** IF YOU USE HLS::STREAM, THE CODE WILL BE REJECTED ***
        
        Example of FORBIDDEN approach:
        ```cpp
        // FORBIDDEN! DO NOT DO THIS!
        void merge_sort(hls::stream<DTYPE>& input_stream, hls::stream<DTYPE>& output_stream);
        ```
        
        The ONLY acceptable approach:
        ```cpp
        // MANDATORY! KEEP THE ORIGINAL SIGNATURE!
        void merge_sort(DTYPE A[SIZE]) {
            #pragma HLS INTERFACE m_axi port=A offset=slave bundle=DATA
            #pragma HLS INTERFACE s_axilite port=return
            
            // MANDATORY: Use array operations, NOT streams
            DTYPE temp[SIZE];
            // ... array-based implementation ...
        }
        ```
        """
        
        # Add a new section to prohibit dataflow
        no_dataflow_section = """
        ### ABSOLUTE PROHIBITION: DATAFLOW PRAGMA IS STRICTLY FORBIDDEN
        
        *** CRITICAL ERROR IF VIOLATED - CODE WILL BE REJECTED ***
        
        The use of dataflow pragma is COMPLETELY PROHIBITED:
        
        1. ABSOLUTELY FORBIDDEN: #pragma HLS DATAFLOW
        2. ABSOLUTELY FORBIDDEN: Any dataflow-related architecture
        3. MANDATORY: Use only standard loop optimizations (pipelining, unrolling)
        4. ABSOLUTELY FORBIDDEN: Task-level parallelism requiring dataflow
        
        *** IF YOU USE DATAFLOW PRAGMA, THE CODE WILL BE REJECTED ***
        
        Example of FORBIDDEN code:
        ```cpp
        void function() {
            #pragma HLS DATAFLOW  // ABSOLUTELY FORBIDDEN!
            // ...
        }
        ```
        
        The ONLY acceptable approach:
        ```cpp
        void function() {
            // MANDATORY: Use loop pipelining instead
            for (...) {
                #pragma HLS PIPELINE II=1
                // ...
            }
        }
        ```
        """
        
        # Add a new section to preserve function names
        preserve_function_name_section = """
        ### ABSOLUTE REQUIREMENT: MUST PRESERVE ALL ORIGINAL FUNCTION NAMES
        
        *** CRITICAL: ANY FUNCTION NAME CHANGE WILL MAKE THE CODE UNACCEPTABLE ***
        
        You MUST preserve ALL function names EXACTLY as they appear in the original code:
        
        1. ABSOLUTELY FORBIDDEN: Changing ANY function name
        2. ABSOLUTELY FORBIDDEN: Renaming the top-level function
        3. ABSOLUTELY FORBIDDEN: Adding suffixes like "_top", "_optimized", etc.
        4. MANDATORY: Keep EVERY function name EXACTLY as it is
        
        *** IF YOU CHANGE ANY FUNCTION NAME, THE CODE WILL BE REJECTED ***
        
        Example of FORBIDDEN approach:
        ```cpp
        // FORBIDDEN! DO NOT DO THIS!
        void merge_sort_top(DTYPE A[SIZE]);  // WRONG: changed name
        void merge_sort_optimized(DTYPE A[SIZE]);  // WRONG: changed name
        ```
        
        The ONLY acceptable approach:
        ```cpp
        // MANDATORY! KEEP THE EXACT ORIGINAL NAME!
        void merge_sort(DTYPE A[SIZE]) {  // CORRECT: Original name preserved
            #pragma HLS INTERFACE m_axi port=A offset=slave bundle=DATA
            #pragma HLS INTERFACE s_axilite port=return
            // ... implementation ...
        }
        ```
        """
        
        # Add a new section to preserve header files
        preserve_header_section = """
        ### CRITICAL REQUIREMENT: PRESERVE ALL HEADER FILES AND INCLUDES
        
        *** ABSOLUTE REQUIREMENT - ALL ORIGINAL HEADERS MUST BE MAINTAINED ***
        
        You MUST preserve ALL header files and include statements from the original code:
        
        1. ABSOLUTELY FORBIDDEN: Removing ANY #include statements
        2. ABSOLUTELY FORBIDDEN: Changing the names of included header files
        3. ABSOLUTELY FORBIDDEN: Removing any existing header file
        4. MANDATORY: Keep ALL original #include directives EXACTLY as they are
        5. ALLOWED: Adding ONLY necessary HLS-specific headers (e.g., ap_int.h) IF needed
        
        *** IF YOU REMOVE OR MODIFY ORIGINAL HEADER FILES, THE CODE WILL BE REJECTED ***
        
        Example of FORBIDDEN approach:
        ```cpp
        // FORBIDDEN! DO NOT DO THIS!
        // #include "original_header.h"  // WRONG: Removed original header
        #include "new_header.h"         // WRONG: Changed header name
        ```
        
        The ONLY acceptable approach:
        ```cpp
        // MANDATORY! KEEP ALL ORIGINAL HEADERS!
        #include "original_header.h"    // CORRECT: Original header preserved
        #include "ap_int.h"            // ALLOWED: Adding HLS-specific header if needed
        ```
        """
        
        # Add a new section to preserve I/O compatibility
        io_compatibility_section = """
        ### CRITICAL REQUIREMENT: MAINTAIN IDENTICAL INPUT/OUTPUT SPECIFICATIONS
        
        *** ABSOLUTE REQUIREMENT - I/O COMPATIBILITY MUST BE PRESERVED ***
        
        The optimized code MUST maintain EXACTLY the same input/output specifications as the original:
        
        1. ABSOLUTELY FORBIDDEN: Changing the number of input/output parameters
        2. ABSOLUTELY FORBIDDEN: Changing the data types of any parameters
        3. ABSOLUTELY FORBIDDEN: Changing the array sizes of any parameters
        4. ABSOLUTELY FORBIDDEN: Changing the bit-width of any data types
        5. MANDATORY: Keep the exact same function interface as the original
        6. MANDATORY: Maintain the same data precision (int, float, double, etc.)
        
        *** IF YOU CHANGE ANY I/O SPECIFICATIONS, THE CODE WILL BE REJECTED ***
        
        Example of FORBIDDEN approach:
        ```cpp
        // Original: void function(int data[32]);
        // FORBIDDEN! DO NOT DO THIS!
        void function(short data[32]);     // WRONG: Changed data type
        void function(int data[64]);       // WRONG: Changed array size
        void function(int* data);          // WRONG: Changed parameter specification
        void function(ap_int<16> data[32]); // WRONG: Changed bit-width
        ```
        
        The ONLY acceptable approach:
        ```cpp
        // MANDATORY! KEEP EXACT SAME INTERFACE!
        void function(int data[32]) {     // CORRECT: Exact same signature
            #pragma HLS INTERFACE m_axi port=data offset=slave bundle=DATA
            // ... implementation ...
        }
        ```
        """
        
        # Add final warning section
        final_warning_section = """
        ### FINAL WARNING - STRICT COMPLIANCE REQUIRED
        
        *** YOUR OPTIMIZATION WILL BE REJECTED IF: ***
        1. You change ANY function name (especially the top-level function)
        2. You use hls::stream in ANY way
        3. You use #pragma HLS DATAFLOW
        4. You modify the original function signatures
        5. You remove or rename ANY header files
        6. You change the input/output data types, sizes, or bit-widths
        7. You use both INLINE and PIPELINE pragmas in the same function
        
        *** ONLY ACCEPTABLE MODIFICATIONS: ***
        1. Adding optimization pragmas (pipeline, unroll, array partition)
        2. Adding interface pragmas (m_axi, s_axilite)
        3. Adding helper functions with NEW names (not renaming existing ones)
        4. Adding ONLY necessary HLS-specific headers (e.g., ap_int.h)
        
        REMEMBER: 
        - The goal is to optimize the code while keeping it IDENTICAL in structure, I/O compatibility, and header files.
        - INLINE and PIPELINE pragmas are mutually exclusive - never use them together in the same function.
        """
        
        prompt = f"""You are an expert in FPGA design using High-Level Synthesis. Your task is to analyze and optimize the following C/C++ code for efficient FPGA implementation using Xilinx HLS pragmas.

    *** CRITICAL: YOU MUST FOLLOW ALL REQUIREMENTS EXACTLY. ANY VIOLATION WILL RESULT IN REJECTION ***

    Original C++ code:
    ```cpp
    {code}
    ```

    Based on code analysis, the following optimization strategies are recommended:
    {strategies_text}

    {axi_interface_section}

    {pragma_conflict_section}

    {array_preference_section}

    {no_dataflow_section}

    {preserve_function_name_section}

    {preserve_header_section}

    {io_compatibility_section}

    {final_warning_section}

    MANDATORY REQUIREMENTS (MUST FOLLOW ALL):
    1. DO NOT change ANY function names - keep them EXACTLY as they are
    2. DO NOT use hls::stream - keep the original array implementation
    3. DO NOT use #pragma HLS DATAFLOW
    4. DO NOT modify the original function signatures
    5. DO NOT remove or rename ANY header files
    6. DO NOT change ANY input/output data specifications
    7. ONLY add optimization pragmas to the existing code structure
    8. NEVER use INLINE and PIPELINE pragmas together in the same function

    Please apply these optimization strategies where appropriate:
    {', '.join(suggested_strategies + ['Interface Optimization'])}

    The optimized code must meet these ABSOLUTE requirements:
    1. ALL function names MUST remain UNCHANGED
    2. NO hls::stream usage - MUST use arrays
    3. NO dataflow pragma
    4. Original function signatures MUST be preserved
    5. ALL original header files MUST be maintained
    6. Input/output specifications MUST remain IDENTICAL
    7. Only add pragmas, do not restructure the code
    8. INLINE and PIPELINE pragmas MUST NOT be used together

    Return ONLY the optimized HLS code with pragmas added. Do not include ANY explanation or comments outside the code.
    """
        
        return prompt
            
    def generate_task_pipeline(self, code: str) -> str:
        """
        Generate a task pipeline for the given code
        
        Args:
            code: Original C/C++ code
            
        Returns:
            Pipelined code with dataflow pragmas
        """
        prompt = f"""You are an expert in FPGA design using High-Level Synthesis. Your task is to refactor the following C/C++ code to create a task pipeline suitable for dataflow optimization.

Original C++ code:
```cpp
{code}
```

Please refactor this code to:
1. Break it down into separate tasks/functions that can execute in a pipeline
2. Use HLS streams to pass data between the tasks
3. Add appropriate dataflow pragmas
4. Ensure the functionality remains the same

Follow these guidelines:
- Each stage of the computation should be a separate function
- Use "hls::stream" to pass data between functions
- Add "#pragma HLS DATAFLOW" at the top-level function
- Add "#pragma HLS INTERFACE" pragmas for external interfaces

Return the refactored code with all necessary pragmas and data transfers.
"""
        
        # Call the OpenAI API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert in FPGA design and High-Level Synthesis."},
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                pipelined_code = result["choices"][0]["message"]["content"]
                
                # Extract the code from the response if it's wrapped in markdown
                code_pattern = r"```c(?:pp)?\n(.*?)```"
                matches = re.findall(code_pattern, pipelined_code, re.DOTALL)
                
                if matches:
                    return matches[0].strip()
                else:
                    return pipelined_code
            else:
                print("Error: Unexpected response format from OpenAI API")
                return code
                
        except requests.exceptions.RequestException as e:
            print(f"Error calling OpenAI API: {e}")
            return code
    
    def generate_design_space_exploration(self, code: str) -> str:
        """
        Generate design space exploration parameters for the HLS code
        
        Args:
            code: HLS code with pragmas
            
        Returns:
            JSON string with design space exploration parameters
        """
        prompt = f"""You are an expert in FPGA design and High-Level Synthesis. Your task is to analyze the following HLS code and identify parameters for design space exploration.

HLS code:
```cpp
{code}
```

Please extract all pragma parameters that could be tuned for design space exploration, such as:
1. Initiation intervals (II) for pipeline pragmas
2. Factors for unroll pragmas
3. Partition types and factors for array partitioning

For each parameter, provide:
1. The pragma it belongs to
2. The current value
3. A reasonable range of values to explore
4. The line number in the code

Format your response as a JSON object with the following structure:
{{
  "parameters": [
    {{
      "pragma": "PIPELINE",
      "parameter": "II",
      "current_value": 1,
      "range": [1, 2, 4, 8],
      "line": 42
    }},
    ...
  ]
}}

Only return the JSON object, no other text.
"""
        
        # Call the OpenAI API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert in FPGA design and High-Level Synthesis."},
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            if "choices" in result and len(result["choices"]) > 0:
                dse_params = result["choices"][0]["message"]["content"]
                
                # Try to extract just the JSON part if there's additional text
                try:
                    json_match = re.search(r'({.*})', dse_params, re.DOTALL)
                    if json_match:
                        dse_params = json_match.group(1)
                    
                    # Validate it's proper JSON
                    json.loads(dse_params)
                    return dse_params
                except (json.JSONDecodeError, TypeError):
                    print("Error: Could not parse DSE parameters as JSON")
                    return "{}"
            else:
                print("Error: Unexpected response format from OpenAI API")
                return "{}"
                
        except requests.exceptions.RequestException as e:
            print(f"Error calling OpenAI API: {e}")
            return "{}"
    
    def optimize_hls_code(self, code_path: str) -> Dict[str, Any]:
        """
        Main function to analyze and optimize HLS code
        
        Args:
            code_path: Path to the input C/C++ code file
            
        Returns:
            Dictionary containing the original and optimized code
        """
        with open(code_path, 'r') as f:
            code = f.read()
            
        # Step 1: Analyze the code
        analysis = self.analyze_c_code(code)
        
        # Step 2: Generate task pipeline if appropriate
        pipelined_code = code
        if any(suggestion["strategy"] == "Dataflow Optimization" for suggestion in analysis["optimization_suggestions"]):
            print("\nGenerating task pipeline...")
            pipelined_code = self.generate_task_pipeline(code)
            
            # Re-analyze the pipelined code
            print("\nRe-analyzing pipelined code...")
            analysis = self.analyze_c_code(pipelined_code)
        
        # Step 3: Generate optimized code with specific pragmas
        print("\nGenerating optimized HLS code...")
        optimized_code = self.generate_optimized_code_with_llm(pipelined_code, analysis)
        
        # Step 4: Generate design space exploration parameters
        print("\nGenerating design space exploration parameters...")
        dse_params = self.generate_design_space_exploration(optimized_code)
        
        return {
            "original_code": code,
            "pipelined_code": pipelined_code if pipelined_code != code else None,
            "optimized_code": optimized_code,
            "analysis": analysis,
            "dse_parameters": dse_params
        }
    def optimize_and_verify_hls_code(self, code_path: str, test_inputs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        優化HLS代碼並驗證功能等價性
        
        Args:
            code_path: 源代碼文件路徑
            test_inputs: 測試輸入數據列表
            
        Returns:
            包含優化和驗證結果的字典
        """
        # 先執行標準優化流程
        optimization_results = self.optimize_hls_code(code_path)
    
        original_code = optimization_results["original_code"]
        optimized_code = optimization_results["optimized_code"]
        
        # 保存優化後的代碼以便查看
        debug_path = "debug_optimized.cpp"
        with open(debug_path, 'w') as f:
            f.write(optimized_code)
        print(f"優化代碼已保存至 {debug_path} 以供檢查")
        verification_results = self.verifier.verify_code_equivalence(
            original_code, 
            optimized_code, 
            test_inputs
        )
        
        # 合併結果
        results = {**optimization_results, "verification": verification_results}
        
        # 清理臨時文件
        self.verifier.cleanup()
        
        return results

def main():
    parser = argparse.ArgumentParser(description="HLSPilot: LLM-based High-Level Synthesis")
    parser.add_argument("--code_path", required=True, help="Path to the source code file")
    parser.add_argument("--output", default="optimized_hls.cpp", help="Output file for optimized HLS code")
    parser.add_argument("--api_key", required=True, help="OpenAI API key")
    parser.add_argument("--model", default="gpt-4o", help="OpenAI model to use")
    # 添加策略文件參數
    parser.add_argument("--strategies", default=None, help="Path to JSON file with optimization strategies")
    # 添加驗證相關的參數
    parser.add_argument("--verify", action="store_true", help="Enable functional verification")
    parser.add_argument("--test_inputs", default=None, help="Path to JSON file with test inputs")
    
    args = parser.parse_args()
    
    # Check if the input file exists
    if not os.path.exists(args.code_path):
        print(f"Error: Input file {args.code_path} does not exist")
        return 1
    
    # Initialize HLSPilot with strategies file
    hlspilot = HLSPilotLLM(
        api_key=args.api_key, 
        model=args.model,
        strategies_file=args.strategies  # 傳遞策略文件路徑
    )
    
    # 剩餘代碼保持不變...
    
    # 載入測試輸入數據（如果需要驗證）
    test_inputs = []
    if args.verify:
        if args.test_inputs and os.path.exists(args.test_inputs):
            with open(args.test_inputs, 'r') as f:
                test_inputs = json.load(f)
        else:
            # 生成一些基本測試輸入，實際應根據代碼分析自動生成
            print("沒有提供測試輸入文件，使用默認測試輸入")
            test_inputs = [{"input": [1, 2, 3, 4, 5], "taps": [0.1, 0.2, 0.3, 0.4, 0.5]}]
    
    # 根據是否需要驗證選擇不同的執行路徑
    if args.verify:
        results = hlspilot.optimize_and_verify_hls_code(args.code_path, test_inputs)
        
        # 只有當驗證成功時才寫入優化代碼
        if results["verification"]["success"]:
            with open(args.output, 'w') as f:
                f.write(results["optimized_code"])
            
            print(f"\n優化HLS代碼已寫入 {args.output}")
            
            # 寫入DSE參數到JSON文件
            dse_output = f"{os.path.splitext(args.output)[0]}_dse_params.json"
            with open(dse_output, 'w') as f:
                f.write(results["dse_parameters"])
            
            print(f"設計空間探索參數已寫入 {dse_output}")
            
            # 寫入驗證結果到JSON文件
            verify_output = f"{os.path.splitext(args.output)[0]}_verification.json"
            with open(verify_output, 'w') as f:
                json.dump(results["verification"], f, indent=2)
            
            print(f"驗證結果已寫入 {verify_output}")
            
            return 0
        else:
            print("\n錯誤: 功能驗證失敗，優化代碼未保存")
            
            # 寫入驗證失敗結果
            failure_output = f"{os.path.splitext(args.output)[0]}_verification_failure.json"
            with open(failure_output, 'w') as f:
                json.dump(results["verification"], f, indent=2)
            
            print(f"失敗詳情已寫入 {failure_output}")
            
            return 1
    else:
        # 不需要驗證，執行原有的優化流程
        results = hlspilot.optimize_hls_code(args.code_path)
        
        with open(args.output, 'w') as f:
            f.write(results["optimized_code"])
        
        print(f"\n優化HLS代碼已寫入 {args.output}")
        
        # 寫入DSE參數到JSON文件
        dse_output = f"{os.path.splitext(args.output)[0]}_dse_params.json"
        with open(dse_output, 'w') as f:
            f.write(results["dse_parameters"])
        
        print(f"設計空間探索參數已寫入 {dse_output}")
        
        return 0


if __name__ == "__main__":
    main()