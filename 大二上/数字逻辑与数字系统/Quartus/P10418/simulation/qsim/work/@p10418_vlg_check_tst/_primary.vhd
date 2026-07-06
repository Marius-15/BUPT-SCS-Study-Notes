library verilog;
use verilog.vl_types.all;
entity P10418_vlg_check_tst is
    port(
        state           : in     vl_logic_vector(3 downto 0);
        sampler_rx      : in     vl_logic
    );
end P10418_vlg_check_tst;
