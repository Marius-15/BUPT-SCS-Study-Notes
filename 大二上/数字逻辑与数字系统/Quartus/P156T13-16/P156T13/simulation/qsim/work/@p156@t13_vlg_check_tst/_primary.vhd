library verilog;
use verilog.vl_types.all;
entity P156T13_vlg_check_tst is
    port(
        \out\           : in     vl_logic_vector(7 downto 0);
        sampler_rx      : in     vl_logic
    );
end P156T13_vlg_check_tst;
