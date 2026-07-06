library verilog;
use verilog.vl_types.all;
entity P156T17_vlg_check_tst is
    port(
        Q               : in     vl_logic_vector(3 downto 0);
        sampler_rx      : in     vl_logic
    );
end P156T17_vlg_check_tst;
