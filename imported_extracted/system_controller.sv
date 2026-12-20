// virtual_asic/rtl/ctrl/system_controller.sv
// Controlador Mestre de 11 Estados (POR -> SelfTest -> Init -> Mining -> Solution/Sleep/Fault)
// CORREÇÕES/EVOLUÇÕES:
//  - Adicionada entrada `sw_start_mining` para transição SYS_CONFIG -> SYS_MINING
//    (antes dependia da própria saída `miner_run`, que era 0 em SYS_CONFIG)
//  - Transição SYS_SOLUTION -> SYS_MINING agora usa `!miner_found` (limpo pelo firmware)
//  - Inicialização explícita de `last_event_q <= EV_NONE` no reset
module system_controller
  import system_pkg::*;
(
  input  logic clk,              // clock always-on (32 kHz ou ring osc)
  input  logic rst_n,

  // ---- Entradas de sensores de sistema ----
  input  logic por_done,         // Power-On Reset concluído
  input  logic vdd_ok,           // Tensão estável (comparador analógico)

  // ---- Resultados de autoteste ----
  input  logic bist_done,
  input  logic bist_pass,
  input  logic puf_ready,
  input  logic trng_ready,
  input  logic trng_alarm,       // do trng_top

  // ---- Interface com o SHA3 Miner ----
  input  logic miner_found,      // Sinal de solução encontrada (IRQ do minerador)
  input  logic miner_busy,
  input  logic sw_start_mining,  // Firmware sinaliza início da mineração
  output logic miner_run,        // CTL.RUN enviado ao wrapper WB
  output logic miner_clk_en,     // Clock gating do acelerador

  // ---- Interface com a CPU (Ibex) ----
  output logic       cpu_rst_n,    // Reset do domínio CORE
  output logic [2:0] cpu_irq_src,  // Origem da IRQ
  output logic       cpu_irq,      // IRQ externa para o Ibex
  input  logic       cpu_idle,     // CPU em WFI (core_sleep_o)

  // ---- Interface JTAG/debug ----
  input  logic jtag_debug_req,

  // ---- Interface PMU (domínios de energia) ----
  output logic core_pwr_en,      // Switch de energia do PD_CORE
  output logic aon_pwr_en,

  // ---- Status exposto ----
  output sys_state_t state_o,
  output op_mode_t   mode_o
);

  sys_state_t state_q, state_d;
  event_t     last_event_q;

  // ============================================================
  // Próximo estado (combinacional)
  // ============================================================
  always_comb begin
    state_d = state_q;

    case (state_q)
      SYS_POR:      if (por_done) state_d = SYS_PWR_WAIT;
      SYS_PWR_WAIT: if (vdd_ok)   state_d = SYS_SELFTEST;

      SYS_SELFTEST: begin
        if (bist_done) begin
          if (bist_pass && puf_ready && trng_ready && !trng_alarm)
            state_d = SYS_INIT;
          else
            state_d = SYS_FAULT;
        end
      end

      SYS_FAULT: begin
        if (jtag_debug_req) state_d = SYS_JTAG_OVERRIDE;
      end

      SYS_INIT: begin
        if (miner_busy || sw_start_mining) state_d = SYS_CONFIG;
        else if (jtag_debug_req)           state_d = SYS_JTAG_OVERRIDE;
      end

      SYS_CONFIG: begin
        if (sw_start_mining || miner_busy) state_d = SYS_MINING;
        else if (jtag_debug_req)           state_d = SYS_JTAG_OVERRIDE;
      end

      SYS_MINING: begin
        if (miner_found)                   state_d = SYS_SOLUTION;
        else if (trng_alarm)               state_d = SYS_FAULT;
        else if (cpu_idle && !miner_busy)  state_d = SYS_SLEEP;
        else if (jtag_debug_req)           state_d = SYS_JTAG_OVERRIDE;
      end

      SYS_SOLUTION: begin
        // Permanece até o firmware limpar FOUND no minerador
        if (!miner_found) state_d = SYS_MINING;
      end

      SYS_SLEEP: begin
        if (miner_found || trng_alarm) state_d = SYS_MINING;
        else if (jtag_debug_req)       state_d = SYS_JTAG_OVERRIDE;
      end

      SYS_JTAG_OVERRIDE: begin
        if (!jtag_debug_req) state_d = SYS_INIT;
      end

      SYS_SHUTDOWN: ; // Terminal (só reset sai)

      default: state_d = SYS_POR;
    endcase
  end

  // ============================================================
  // Registrador de estado e eventos
  // ============================================================
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      state_q      <= SYS_POR;
      last_event_q <= EV_NONE;
    end else begin
      state_q <= state_d;
      if (state_q == SYS_MINING && miner_found)                    last_event_q <= EV_SOLUTION;
      else if (state_q == SYS_MINING && trng_alarm)                last_event_q <= EV_TRNG_ALM;
      else if (state_q == SYS_SELFTEST && !bist_pass && bist_done) last_event_q <= EV_BIST_FAIL;
      else if (jtag_debug_req && state_q != SYS_JTAG_OVERRIDE)     last_event_q <= EV_JTAG;
    end
  end

  // ============================================================
  // Saídas (Moore)
  // ============================================================
  always_comb begin
    cpu_rst_n    = 1'b0;
    cpu_irq      = 1'b0;
    cpu_irq_src  = last_event_q;
    miner_run    = 1'b0;
    miner_clk_en = 1'b0;
    core_pwr_en  = 1'b0;
    aon_pwr_en   = 1'b1;
    mode_o       = MODE_IDLE;

    case (state_q)
      SYS_POR, SYS_PWR_WAIT: begin
      end
      SYS_SELFTEST: begin
        cpu_rst_n   = 1'b0;
        core_pwr_en = 1'b1;
        mode_o      = MODE_SELFTEST;
      end
      SYS_FAULT: begin
        cpu_rst_n   = 1'b1;
        core_pwr_en = 1'b1;
        mode_o      = MODE_SAFE;
      end
      SYS_INIT, SYS_CONFIG: begin
        cpu_rst_n   = 1'b1;
        core_pwr_en = 1'b1;
        mode_o      = MODE_IDLE;
      end
      SYS_MINING: begin
        cpu_rst_n    = 1'b1;
        core_pwr_en  = 1'b1;
        miner_clk_en = 1'b1;
        miner_run    = 1'b1;
        mode_o       = MODE_MINING;
      end
      SYS_SOLUTION: begin
        cpu_rst_n    = 1'b1;
        core_pwr_en  = 1'b1;
        miner_clk_en = 1'b1;
        miner_run    = 1'b1;
        cpu_irq      = 1'b1;
        mode_o       = MODE_MINING;
      end
      SYS_SLEEP: begin
        cpu_rst_n    = 1'b1;
        core_pwr_en  = 1'b1;
        miner_clk_en = 1'b0;
        mode_o       = MODE_IDLE;
      end
      SYS_JTAG_OVERRIDE: begin
        cpu_rst_n    = 1'b0;
        core_pwr_en  = 1'b1;
        miner_clk_en = 1'b0;
        mode_o       = MODE_SAFE;
      end
      SYS_SHUTDOWN: begin
        cpu_rst_n   = 1'b0;
        core_pwr_en = 1'b0;
      end
      default: ;
    endcase
  end

  assign state_o = state_q;

endmodule
