library verilog;
use verilog.vl_types.all;
entity P1045_vlg_sample_tst is
    port(
        CLK             : in     vl_logic;
        input1          : in     vl_logic;
        sampler_tx      : out    vl_logic
    );
end P1045_vlg_sample_tst;
