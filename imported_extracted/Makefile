# Makefile Cocotb para Estresse SHA3-256 e FSM de Sistema
SIM ?= icarus
TOPLEVEL_LANG ?= verilog

# system_pkg.sv deve ser compilado ANTES dos módulos que fazem `import system_pkg::*`
VERILOG_SOURCES := \
  $(PWD)/../../rtl/pkg/system_pkg.sv \
  $(PWD)/../../rtl/accel/sha3_256_miner_pipe.sv \
  $(PWD)/../../rtl/ctrl/system_controller.sv

TOPLEVEL ?= sha3_256_miner_pipe
MODULE   ?= test_stress_sha3

# Paralelismo: blocos de nonces (ex.: 8 jobs em paralelo)
NONCE_START ?= 0
NONCE_BLOCK ?= 5000

include $(shell cocotb-config --makefiles)/Makefile.sim
