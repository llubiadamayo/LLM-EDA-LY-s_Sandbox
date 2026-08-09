# My Digital IC & EDA Automation Workspace

This is LY's personal repository for Digital IC engineering. It serves as both my manual RTL training ground and a sandbox for testing LLM-driven EDA automation. 

To keep things clean, I enforce a strict directory separation (`rtl`, `tb`, `sim`, `syn`, `lint`) across all IPs. By using Makefiles, I trap all VCS/Verdi simulation junk inside local `run/` folders. This clean structure turns out to be a perfect, noise-free environment for LLM agents to read logs.

## 📁 Repository Structure

```text
DIGITAL_IC_PROJECTS/
├── 00_common_env/        # Global environments & scripts
├── 01_ip_cores/          
│   ├── counter/          # [Manual] Basic counter (My baseline environment test)
│   ├── llm_counter/      # [LLM-EDA] Python Agent automated generation (PASS)
│   └── llm_apb_slave/    # [LLM-EDA] APB Slave generation (WIP - Probrobly hitting a IUCC issue)
├── 02_labs/              # Daily practices (HDLBits, etc.)
├── 03_projects/          # Future complex system projects
└── .gitignore            # Blocks *.fsdb, simv, csrc/, etc.

LLM-in-the-loop EDA Sandbox (Experiment Notes)
Recently, I wrote a lightweight Python orchestrator (sim/llm_eda_agent.py) to see if an LLM can close the RTL design loop by itself.
The Flow: LLM generates RTL -> Python overwrites local .v file -> Triggers Make VCS -> Python parses errors from compile.log -> Feeds back to LLM -> Loop until PASS.
1. llm_counter: The First Win
For a simple counter, the basic API integration worked perfectly. The agent successfully caught VCS syntax errors, self-corrected, and generated passing Verdi waveforms without my intervention.
2. llm_apb_slave: The APB Trap & Academic Reflection
I then gave the agent a harder task: writing an APB Slave with a strict 0-wait state read constraint. This time, the agent crashed and got stuck in a 5-round failure loop. The read data always returned 0.
After debugging the VCS waveforms manually, I found the fatal flaw: The LLM stubbornly used PADDR[1:0] for address decoding. It was applying pure software "array indexing" logic instead of hardware "word-alignment" physical rules (which MUST be PADDR[3:2]).
My takeaway: A raw execution loop (just feeding error logs back blindly) is not enough for complex bus protocols. My next step for this sandbox is to implement a lightweight RDR (Rule-based Description Refinement) — injecting hard micro-architecture rules (like APB byte/word alignment constraints) into the agent's system prompt to cure these hardware hallucinations.
Tech Stack
OS: Linux (CentOS7)
EDA Tools: Synopsys VCS & Verdi
Automation: Makefile, Bash, Python 3.10 (OpenAI API)(Now using Deepseek V4 flash)
Languages: Verilog, SystemVerilog