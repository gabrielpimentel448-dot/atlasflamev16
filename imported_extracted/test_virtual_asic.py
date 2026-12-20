"""
Testbench Cocotb (Python) para simulação RTL do virtual_asic_top.
Compatível com Verilator / Icarus Verilog via Cocotb.
"""
try:
    import cocotb
    from cocotb.clock import Clock
    from cocotb.triggers import RisingEdge
except ImportError:
    cocotb = None


if cocotb is not None:
    @cocotb.test()
    async def test_soc_boot_and_xnor(dut):
        cocotb.start_soon(Clock(dut.clk, 2, units="ns").start())
        dut.rst_n.value = 0
        dut.fault_sensor.value = 0
        dut.cpu_req.value = 0
        dut.cpu_wr_en.value = 0
        for _ in range(5):
            await RisingEdge(dut.clk)
        dut.rst_n.value = 1
        await RisingEdge(dut.clk)

        # 1. Lê PUF em 0x40000000
        dut.cpu_req.value = 1
        dut.cpu_addr.value = 0x40000000
        await RisingEdge(dut.clk)
        assert dut.sec_lockdown.value == 0

        # 2. Dispara BIST em 0x40002000
        dut.cpu_wr_en.value = 1
        dut.cpu_addr.value = 0x40002000
        dut.cpu_wdata.value = 1
        await RisingEdge(dut.clk)
        dut.cpu_wr_en.value = 0
        dut.cpu_req.value = 0
