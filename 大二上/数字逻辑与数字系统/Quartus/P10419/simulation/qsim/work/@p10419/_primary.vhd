library verilog;
use verilog.vl_types.all;
entity P10419 is
    port(
        clk             : in     vl_logic;
        rst_n           : in     vl_logic;
        k               : in     vl_logic;
        state           : out    vl_logic_vector(1 downto 0)
    );
end P10419;
