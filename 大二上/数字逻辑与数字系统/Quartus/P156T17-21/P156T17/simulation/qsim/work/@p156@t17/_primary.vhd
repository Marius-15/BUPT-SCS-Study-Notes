library verilog;
use verilog.vl_types.all;
entity P156T17 is
    port(
        clk             : in     vl_logic;
        rst             : in     vl_logic;
        en              : in     vl_logic;
        D               : in     vl_logic_vector(3 downto 0);
        Q               : out    vl_logic_vector(3 downto 0)
    );
end P156T17;
