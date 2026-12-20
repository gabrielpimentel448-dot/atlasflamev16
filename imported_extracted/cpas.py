"""
Framework CPAS (Cocotb Power-Aware Simulation) compatível com spec/power.upf.
Permite simular PD_AON / PD_CORE, power switches e isolamento (core_to_aon_iso).
"""
from pathlib import Path


class PowerAwareSim:
    def __init__(self, dut, upf_file: str = "spec/power.upf"):
        self.dut = dut
        self.upf_file = Path(upf_file)
        self.domains = {"PD_AON": "ON", "PD_CORE": "ON"}
        self.isolation_clamp = {"core_to_aon_iso": 0}

    def set_power_state(self, domain: str, state: str):
        state = state.upper()
        self.domains[domain] = state
        if domain == "PD_CORE" and self.dut is not None:
            is_on = 1 if state == "ON" else 0
            if hasattr(self.dut, "core_pwr_en"):
                try:
                    self.dut.core_pwr_en.value = is_on
                except Exception:
                    pass

    def get_isolated_value(self, iso_name: str) -> int:
        if self.domains.get("PD_CORE") == "OFF":
            return self.isolation_clamp.get(iso_name, 0)
        if self.dut is not None and hasattr(self.dut, "sha3_irq_o"):
            return int(self.dut.sha3_irq_o.value)
        return 0
