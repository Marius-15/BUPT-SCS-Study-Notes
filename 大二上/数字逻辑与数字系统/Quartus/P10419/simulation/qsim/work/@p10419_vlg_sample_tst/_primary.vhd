library verilog;
use verilog.vl_types.all;
entity P10419_vlg_sample_tst is
    port(
        clk             : in     vl_logic;
        k               : in     vl_logic;
        rst_n           : in     vl_logic;
        sampler_tx      : out    vl_logic
    );
end P10419_vlg_sample_tst;
