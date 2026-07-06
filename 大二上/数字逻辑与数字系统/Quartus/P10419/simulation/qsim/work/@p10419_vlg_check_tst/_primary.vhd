library verilog;
use verilog.vl_types.all;
entity P10419_vlg_check_tst is
    port(
        state           : in     vl_logic_vector(1 downto 0);
        sampler_rx      : in     vl_logic
    );
end P10419_vlg_check_tst;
