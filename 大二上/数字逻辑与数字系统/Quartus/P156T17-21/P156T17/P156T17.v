module P156T17(
	input wire clk,
	input wire rst,
	input wire en,
	input wire [3:0] D,
	output reg [3:0] Q
);

	always @(posedge clk or negedge rst) begin
		if (!rst) begin
			Q <= 4'b0000;
		end
		else begin
			if (en) begin
				Q <= D;
			end
		end
	end

endmodule