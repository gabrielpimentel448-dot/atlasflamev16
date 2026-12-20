"""
Testbench Cocotb para `system_controller.sv` (FSM Mestre de 11 Estados).
Adaptações aplicadas:
  - Inicializa Clock e Reset (`rst_n`)
  - Usa `sw_start_mining` (entrada de controle do firmware) em vez de dirigir a saída `miner_run`
  - Valida transições SYS_POR -> SYS_PWR_WAIT -> SYS_SELFTEST -> SYS_INIT -> SYS_CONFIG -> SYS_MINING -> SYS_SOLUTION -> SYS_MINING
"""
try:
    import cocotb
    from cocotb.clock import Clock
    from cocotb.triggers import RisingEdge, Timer
except ImportError:
    cocotb = None


if cocotb is not None:
    @cocotb.test()
    async def test_full_boot_to_mining(dut):
        cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

        # 0. Reset inicial
        dut.rst_n.value = 0
        dut.por_done.value = 0
        dut.vdd_ok.value = 0
        dut.bist_done.value = 0
        dut.bist_pass.value = 0
        dut.puf_ready.value = 0
        dut.trng_ready.value = 0
        dut.trng_alarm.value = 0
        dut.miner_found.value = 0
        dut.miner_busy.value = 0
        dut.sw_start_mining.value = 0
        dut.cpu_idle.value = 0
        dut.jtag_debug_req.value = 0
        await Timer(20, units="ns")
        dut.rst_n.value = 1

        # 1. POR + VDD
        await RisingEdge(dut.clk)
        dut.por_done.value = 1
        await RisingEdge(dut.clk)
        dut.vdd_ok.value = 1

        # 2. Autoteste (BIST + PUF + TRNG)
        await RisingEdge(dut.clk)
        dut.bist_done.value = 1
        dut.bist_pass.value = 1
        dut.puf_ready.value = 1
        dut.trng_ready.value = 1
        dut.trng_alarm.value = 0
        await Timer(30, units="ns")
        assert int(dut.state_o.value) == 4, f"Esperado SYS_INIT (4), obtido {int(dut.state_o.value)}"

        # 3. Firmware inicia mineração (SYS_INIT -> SYS_CONFIG -> SYS_MINING)
        dut.sw_start_mining.value = 1
        dut.miner_busy.value = 1
        await Timer(30, units="ns")
        assert int(dut.state_o.value) == 6, f"Esperado SYS_MINING (6), obtido {int(dut.state_o.value)}"
        assert int(dut.miner_run.value) == 1, "miner_run deveria estar ativo em SYS_MINING"

        # 4. Solução encontrada (SYS_MINING -> SYS_SOLUTION + IRQ)
        dut.miner_found.value = 1
        await Timer(20, units="ns")
        assert int(dut.state_o.value) == 7, f"Esperado SYS_SOLUTION (7), obtido {int(dut.state_o.value)}"
        assert int(dut.cpu_irq.value) == 1, "IRQ deveria estar ativa em SYS_SOLUTION"

        # 5. CPU limpa o evento FOUND -> volta para SYS_MINING
        dut.miner_found.value = 0
        await Timer(20, units="ns")
        assert int(dut.state_o.value) == 6, f"Deveria voltar a SYS_MINING (6), obtido {int(dut.state_o.value)}"
