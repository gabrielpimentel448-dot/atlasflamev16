"""
Teste de Estresse Cocotb para `sha3_256_miner_pipe.sv` (até 1M nonces em paralelo).
CORREÇÃO/ADAPTAÇÃO:
  - `hashlib.sha3_256(msg)` já aplica o padding FIPS 202 (0x06 .. 0x80) internamente;
    enviar o padding manualmente causaria double-padding.
  - Alinhado com as portas reais do RTL (`clk_i`, `rst_i`, `start_i`, `header_i`, `nonce_i`, `hash_o`, `valid_o`).
"""
import hashlib
import os

try:
    import cocotb
    from cocotb.clock import Clock
    from cocotb.triggers import RisingEdge
except ImportError:
    cocotb = None

TOTAL_NONCES = 1_000_000
BLOCK_SIZE = int(os.environ.get("NONCE_BLOCK", "5000"))


def golden_sha3_256(header_hex: str, nonce: int) -> bytes:
    """Modelo golden byte-exact alinhado ao bloco de 40 bytes do RTL (32B header + 8B nonce).
    `hashlib.sha3_256` aplica automaticamente o padding FIPS 202 (0x06 .. 0x80 no byte 135).
    """
    header_bytes = bytes.fromhex(header_hex)[::-1]  # little-endian (32 bytes)
    msg = header_bytes + nonce.to_bytes(8, "little")  # 32B + 8B = 40B
    return hashlib.sha3_256(msg).digest()


if cocotb is not None:
    @cocotb.test()
    async def stress_nonce_block(dut):
        """Executa um bloco de nonces no pipeline RTL e compara contra o modelo golden."""
        clk = getattr(dut, "clk_i", getattr(dut, "clk_sha3", None))
        cocotb.start_soon(Clock(clk, 10, units="ns").start())

        # Reset síncrono/assíncrono do pipeline
        dut.rst_i.value = 1
        dut.start_i.value = 0
        for _ in range(3):
            await RisingEdge(clk)
        dut.rst_i.value = 0
        await RisingEdge(clk)

        header_hex = "0102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f20"
        header_int = int.from_bytes(bytes.fromhex(header_hex)[::-1], "little")
        nonce_start = int(os.environ.get("NONCE_START", "0"))

        mismatches = 0
        checked = 0

        for i in range(BLOCK_SIZE):
            nonce = nonce_start + i

            dut.start_i.value = 1
            dut.header_i.value = header_int
            dut.nonce_i.value = nonce

            await RisingEdge(clk)
            dut.start_i.value = 0

            # Aguarda valid_o (12 estágios + pad + out = 14 ciclos)
            for _ in range(24):
                await RisingEdge(clk)
                if int(dut.valid_o.value):
                    break

            rtl_hash = int(dut.hash_o.value).to_bytes(32, "little")
            gold = golden_sha3_256(header_hex, nonce)

            if rtl_hash != gold:
                mismatches += 1
                cocotb.log.error(
                    f"MISMATCH nonce={nonce:#x}\n"
                    f"  RTL = {rtl_hash.hex()}\n  GOLD= {gold.hex()}"
                )

            checked += 1

        assert mismatches == 0, f"{mismatches} mismatches em {checked} nonces"
        dut._log.info(f"Bloco validado: {checked} nonces, 0 mismatches")
