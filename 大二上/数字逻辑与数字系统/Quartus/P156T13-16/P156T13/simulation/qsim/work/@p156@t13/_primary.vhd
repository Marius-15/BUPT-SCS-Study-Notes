library verilog;
use verilog.vl_types.all;
entity P156T13 is
    port(
        en              : in     vl_logic_vector(2 downto 0);
        \in\            : in     vl_logic_vector(2 downto 0);
        \out\           : out    vl_logic_vector(7 downto 0)
    );
end P156T13;
