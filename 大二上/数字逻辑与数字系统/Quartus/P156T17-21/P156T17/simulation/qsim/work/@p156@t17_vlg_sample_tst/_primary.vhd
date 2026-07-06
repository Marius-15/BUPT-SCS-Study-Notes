library verilog;
use verilog.vl_types.all;
entity P156T17_vlg_sample_tst is
    port(
        D               : in     vl_logic_vector(3 downto 0);
        clk             : in     vl_logic;
        en              : in     vl_logic;
        rst             : in     vl_logic;
        sampler_tx      : out    vl_logic
    );
end P156T17_vlg_sample_tst;
