library verilog;
use verilog.vl_types.all;
entity P10417_vlg_sample_tst is
    port(
        clk             : in     vl_logic;
        rst_n           : in     vl_logic;
        x               : in     vl_logic;
        sampler_tx      : out    vl_logic
    );
end P10417_vlg_sample_tst;
