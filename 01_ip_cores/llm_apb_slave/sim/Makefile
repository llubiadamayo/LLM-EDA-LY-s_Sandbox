# ======================================================================
# APB Slave Simulation Makefile for LLM-EDA Agent
# ======================================================================

SIM_DIR := $(PWD)
PROJ_DIR := $(abspath $(SIM_DIR)/..)
RTL_DIR := $(PROJ_DIR)/rtl
TB_DIR  := $(PROJ_DIR)/tb
RUN_DIR := $(SIM_DIR)/run

RTL_SRCS := $(wildcard $(RTL_DIR)/*.sv)
TB_SRCS  := $(wildcard $(TB_DIR)/*.sv)

VCS_FLAGS := -full64 -sverilog -kdb -debug_access+all -timescale=1ns/1ps

.PHONY: all vcs clean

all: vcs

vcs:
	@echo "======================================================="
	@echo "         Starting VCS Compile & Simulate               "
	@echo "======================================================="
	@mkdir -p $(RUN_DIR)
	@cd $(RUN_DIR) && vcs $(VCS_FLAGS) $(RTL_SRCS) $(TB_SRCS) -top tb_apb_slave -l compile.log
	@cd $(RUN_DIR) && ./simv -l sim.log
	@echo "======================================================="
	@echo " Simulation Complete! Check compile.log and sim.log    "
	@echo "======================================================="

clean:
	@echo "Cleaning run directory..."
	@rm -rf $(RUN_DIR)/*
	@echo "Clean complete!"