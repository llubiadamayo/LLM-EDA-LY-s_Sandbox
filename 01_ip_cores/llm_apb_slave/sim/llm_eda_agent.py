import os
import re
import subprocess
import sys
from openai import OpenAI

# ================= 路径配置区 =================
RTL_PATH = "../rtl/apb_slave.sv"
COMPILE_LOG = "run/compile.log"
SIM_LOG = "run/sim.log"
MAX_ITER = 5

C_GREEN = '\033[92m'
C_RED = '\033[91m'
C_YELLOW = '\033[93m'
C_RESET = '\033[0m'

# ================= API 初始化 =================
api_key = os.environ.get("DEEPSEEK_API_KEY")
if not api_key:
    print(f"{C_RED}[FATAL] 未找到 DEEPSEEK_API_KEY 环境变量，请检查。{C_RESET}")
    sys.exit(1)

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# ================= 工具函数 =================
def extract_sv_code(text):
    match = re.search(r'```(?:systemverilog|verilog|sv)\n(.*?)\n```', text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()

def parse_logs():
    errors = []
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

# ================= 核心逻辑 =================
def main():
    print(f"{C_YELLOW}>>> [INIT] LLM-EDA Agent (APB Protocol) 启动...{C_RESET}")
    
    messages = [
        {
            "role": "system", 
            "content": "你是一个数字逻辑设计专家，精通 AMBA 协议栈与 SystemVerilog。生成的模块名为 apb_slave。只输出完整代码，必须包裹在 ```systemverilog 代码块中，不要任何解释。"
        },
        {
            "role": "user", 
            "content": """请用 SystemVerilog 实现一个 APB3 从机接口 (无 PSTRB 信号)。
包含以下端口：PCLK, PRESETn, PADDR (32位), PSEL, PENABLE, PWRITE, PWDATA (32位), PRDATA (32位), PREADY, PSLVERR。

规格要求：
1. 内部实现 4 个 32位 的通用读写寄存器，地址偏移严格定义为 0x0, 0x4, 0x8, 0xC。
2. 支持零等待状态响应 (当被选中时，PREADY 始终拉高)。
3. 当主机访问超过 0xC 的未定义地址时，将 PSLVERR 标志位拉高，合法地址访问时保持为 0。
4. 【微架构核心约束 1】直接组合 PSEL, PENABLE, PWRITE 信号进行读写判断！**绝对不要在内部手写 IDLE/SETUP/ACCESS 状态机寄存器**，否则会导致控制滞后 1 拍！
5. 【微架构核心约束 2】由于是零等待，读数据 PRDATA 必须使用纯组合逻辑 (always_comb/assign) 直接输出。写操作在 PSEL && PENABLE && PWRITE 且时钟上升沿时进行。
"""
        }
    ]

    for iteration in range(1, MAX_ITER + 1):
        print(f"\n{C_YELLOW}=== Iteration {iteration}/{MAX_ITER} ==={C_RESET}")
        
        print("正在呼叫 LLM 生成 RTL 代码...")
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

        sv_code = extract_sv_code(llm_reply)
        os.makedirs(os.path.dirname(RTL_PATH), exist_ok=True)
        with open(RTL_PATH, "w", encoding="utf-8") as f:
            f.write(sv_code)
        print(f"代码已保存至: {RTL_PATH}")

        print("正在触发 VCS 编译与仿真 (make clean vcs)...")
        subprocess.run(['make', 'clean'], cwd='.', capture_output=True, text=True)
        process = subprocess.run(['make', 'vcs'], cwd='.', capture_output=True, text=True)
        
        extracted_errors = parse_logs()

        if not extracted_errors and process.returncode == 0:
            print(f"\n{C_GREEN}=========================================")
            print(f" [SUCCESS] APB 从机验证完美通过！")
            print(f"========================================={C_RESET}\n")
            break
        else:
            if not extracted_errors:
                extracted_errors = f"Make exit code {process.returncode}\n{process.stderr[-500:]}"
            
            print(f"{C_RED}[FAILED] 检测到 VCS 报错，触发大模型自修复闭环...{C_RESET}")
            print(f"提取报错片断:\n{extracted_errors}")
            
            correction_prompt = f"编译或仿真时序验证失败，报错日志如下：\n{extracted_errors}\n请深度分析总线时序或语法错误，并重新输出修改后的完整 SystemVerilog 代码，只输出代码。"
            messages.append({"role": "user", "content": correction_prompt})

    else:
        print(f"{C_RED}[TIMEOUT] 达到最大迭代次数 ({MAX_ITER})，修复失败。{C_RESET}")

if __name__ == "__main__":
    main()