module P156T6(
	input wire A, B, C, D,
	output wire X
);

	assign X = A | B | C | D;
	
endmodule