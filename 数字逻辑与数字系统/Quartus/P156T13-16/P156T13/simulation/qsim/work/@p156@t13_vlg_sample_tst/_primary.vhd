library verilog;
use verilog.vl_types.all;
entity P156T13_vlg_sample_tst is
    port(
        en              : in     vl_logic_vector(2 downto 0);
        \in\            : in     vl_logic_vector(2 downto 0);
        sampler_tx      : out    vl_logic
    );
end P156T13_vlg_sample_tst;
