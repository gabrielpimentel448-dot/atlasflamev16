"""
Teste Cocotb Power-Aware (CPAS) para o domínio PD_CORE (CPU + SHA3 Miner) e PMU.
"""
try:
    import cocotb
    from cocotb.triggers import Timer
except ImportError:
    cocotb = None

from cpas import PowerAwareSim

if cocotb is not None:
    @cocotb.test()
    async def test_core_power_gating(dut):
        """Valida o gating de energia do acelerador SHA3."""
        pas = PowerAwareSim(dut, upf_file="../../spec/power.upf")

        # Estado inicial: domínio CORE ligado
        pas.set_power_state("PD_CORE", "ON")
        await Timer(20, units="ns")
        assert dut.accel_clk_en.value == 1, "Acelerador deveria estar clockado"

        # Desliga o domínio CORE (simula o PMU em RUN_SLEEP)
        pas.set_power_state("PD_CORE", "OFF")
        await Timer(20, units="ns")

        # Sinais isolados (ex.: irq_o) devem ser clampados para 0
        isolated_irq = pas.get_isolated_value("core_to_aon_iso")
        assert isolated_irq == 0, "IRQ deveria ser isolada para 0 com CORE off"

        # Religa e verifica recuperação
        pas.set_power_state("PD_CORE", "ON")
        await Timer(20, units="ns")
        assert dut.core_rst_n.value == 1, "Reset deveria ser liberado ao religar"
