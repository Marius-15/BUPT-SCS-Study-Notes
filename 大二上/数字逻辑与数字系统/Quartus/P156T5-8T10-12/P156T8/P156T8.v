module P156T8(
	input wire A, B, C,
	output wire F
);

	assign F = (A | ~B | C) & (A | B | ~C) & (~A | ~B | ~C);
	
endmodule
