module P156T20(
	input wire y,
	input wire clk,
	input wire rst_n,
	output reg [2:0] q,
	output wire [2:0] result
);

	always @(posedge clk or negedge rst_n) begin
		if (!rst_n) begin
			q <= 3'b000;
		end
		else begin
			if (y == 1'b1) begin
				if (q == 3'b111) begin
					q <= 3'b000;
				end
				else begin
					q <= q + 1'b1;
				end
			end
			else begin
				if (q == 3'b000) begin
					q <= 3'b111;
				end
				else begin
					q <= q - 1'b1;
				end
			end
		end
	end
	
	assign result = (q >> 1) ^ q;
	
endmodule
				