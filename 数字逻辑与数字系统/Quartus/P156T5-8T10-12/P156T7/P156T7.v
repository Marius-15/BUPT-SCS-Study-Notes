module P156T7(
	input wire A, B, C, D, E, F,
	output wire X
);

	assign X = (A & B) | (C & D) | (E & F);
	
endmodule