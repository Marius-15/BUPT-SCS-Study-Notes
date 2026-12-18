library verilog;
use verilog.vl_types.all;
entity P1043_vlg_sample_tst is
    port(
        CLK             : in     vl_logic;
        J               : in     vl_logic;
        K               : in     vl_logic;
        sampler_tx      : out    vl_logic
    );
end P1043_vlg_sample_tst;
