import os
import re
import subprocess
import sys
from openai import OpenAI

# ================= 配置区（严格对应你的目录结构） =================
RTL_PATH = "../rtl/counter.sv"
# 你的 Makefile 编译日志在 run/compile.log，仿真日志在 run/sim.log
COMPILE_LOG = "run/compile.log"
SIM_LOG = "run/sim.log"
MAX_ITER = 5

C_GREEN = '\033[92m'
C_RED = '\033[91m'
C_YELLOW = '\033[93m'
C_RESET = '\033[0m'

# ================= 1. API 初始化 =================
api_key = os.environ.get("DEEPSEEK_API_KEY")
if not api_key:
    print(f"{C_RED}[FATAL] 未找到 DEEPSEEK_API_KEY 环境变量，请先执行 export DEEPSEEK_API_KEY='sk-xxx'{C_RESET}")
    sys.exit(1)

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# ================= 工具函数 =================
def extract_sv_code(text):
    """提取 Markdown 中的 systemverilog 代码"""
    match = re.search(r'```(?:systemverilog|verilog|sv)\n(.*?)\n```', text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()

def parse_logs():
    """扫描 run/compile.log 和 run/sim.log 中的 Error / Fatal"""
    errors = []
    
    # 检查编译日志与仿真日志
    for log_path in [COMPILE_LOG, SIM_LOG]:
        if os.path.exists(log_path):
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            for i, line in enumerate(lines):
                if re.search(r'(Error-|Fatal-|UVM_ERROR|UVM_FATAL|\*Error\*)', line, re.IGNORECASE):
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    errors.append(f"[{os.path.basename(log_path)}]\n" + "".join(lines[start:end]))
                    errors.append("-" * 40 + "\n")

    return "".join(errors) if errors else None

def main():
    print(f"{C_YELLOW}>>> [INIT] LLM-EDA Auto-Fixing Agent 启动...{C_RESET}")
    
    messages = [
        {"role": "system", "content": "你是一个高级数字IC工程师，精通 SystemVerilog。模块名为 counter，端口必须严格包含 clk, rst_n, out。只输出代码，包裹在 ```systemverilog 代码块中。"},
        {"role": "user", "content": "请用 SystemVerilog 编写一个带有同步低电平复位的 8位 Counter。"}
    ]

    for iteration in range(1, MAX_ITER + 1):
        print(f"\n{C_YELLOW}=== Iteration {iteration}/{MAX_ITER} ==={C_RESET}")
        
        # 1. 请求 LLM
        print("正在呼叫 LLM 生成代码...")
        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                temperature=0.1
            )
            llm_reply = response.choices[0].message.content
            messages.append({"role": "assistant", "content": llm_reply})
        except Exception as e:
            print(f"{C_RED}[API Error] {e}{C_RESET}")
            break

        # 2. 覆盖写入 ../rtl/counter.sv
        sv_code = extract_sv_code(llm_reply)
        os.makedirs(os.path.dirname(RTL_PATH), exist_ok=True)
        with open(RTL_PATH, "w", encoding="utf-8") as f:
            f.write(sv_code)
        print(f"代码已覆盖写入: {RTL_PATH}")

        # 3. 清理旧日志并运行你的 Makefile 目标 (make clean && make vcs)
        print("正在调用 Makefile 执行编译仿真 (make clean vcs)...")
        subprocess.run(['make', 'clean'], cwd='.', capture_output=True, text=True)
        process = subprocess.run(['make', 'vcs'], cwd='.', capture_output=True, text=True)
        
        # 4. 解析日志判定结果
        extracted_errors = parse_logs()

        if not extracted_errors and process.returncode == 0:
            print(f"\n{C_GREEN}=========================================")
            print(f" [SUCCESS] VCS 编译与仿真完美通过！")
            print(f"========================================={C_RESET}\n")
            break
        else:
            if not extracted_errors:
                extracted_errors = f"Make exit code {process.returncode}\n{process.stderr[-500:]}"
            
            print(f"{C_RED}[FAILED] 检测到编译/仿真报错，进入自修复闭环...{C_RESET}")
            print(f"提取报错片断:\n{extracted_errors}")
            
            # 反馈 Prompt
            correction_prompt = f"编译/仿真失败，日志提取如下：\n{extracted_errors}\n请分析错误原因，并重新输出修改后的完整 SystemVerilog 代码，只输出代码。"
            messages.append({"role": "user", "content": correction_prompt})

    else:
        print(f"{C_RED}[TIMEOUT] 达到最大迭代次数 ({MAX_ITER})，修复失败。{C_RESET}")

if __name__ == "__main__":
    main()