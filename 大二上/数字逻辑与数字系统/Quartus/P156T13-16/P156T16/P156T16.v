module P156T16(
	input wire [7:0] in,
	output wire [6:0] out
);

	wire [3:0] ten = in[7:4];
	wire [3:0] one = in[3:0];
	
	assign out = (ten * 10) + one;
	
endmodule