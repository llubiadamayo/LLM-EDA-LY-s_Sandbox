# ============================================================================
# VCS Simulation Makefile for Digital IC Workflow
# ============================================================================

SIM_DIR  := $(PWD)
PROJ_DIR := $(abspath $(SIM_DIR)/..)
RTL_DIR  := $(PROJ_DIR)/rtl
TB_DIR   := $(PROJ_DIR)/tb
RUN_DIR  := $(SIM_DIR)/run

RTL_SRCS := $(wildcard $(RTL_DIR)/*.v $(RTL_DIR)/*.sv)
TB_SRCS  := $(wildcard $(TB_DIR)/*.v $(TB_DIR)/*.sv)

VCS_FLAGS := -full64 -sverilog -kdb -debug_access+all -timescale=1ns/1ps

.PHONY: all vcs verdi clean

all: vcs

vcs:
	@echo "=========================================================="
	@echo "             Starting VCS Compile & Simulate              "
	@echo "=========================================================="
	@mkdir -p $(RUN_DIR)
	@cd $(RUN_DIR) && vcs $(VCS_FLAGS) $(RTL_SRCS) $(TB_SRCS) -top tb_counter -l compile.log
	@cd $(RUN_DIR) && ./simv -l sim.log
	@echo "=========================================================="
	@echo " Simulation Complete! Waveform saved at: sim/run/tb_counter.fsdb"
	@echo " Type 'make verdi' to view waveforms."
	@echo "=========================================================="

verdi:
	@echo "Opening Verdi..."
	@cd $(RUN_DIR) && verdi -ssf tb_counter.fsdb &

clean:
	@echo "Cleaning run directory..."
	@rm -rf $(RUN_DIR)/*
	@echo "Clean complete! Repository is clean."