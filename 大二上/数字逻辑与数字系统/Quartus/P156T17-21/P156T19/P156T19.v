module P156T19(
	input wire clk,
	input wire rst_n,
	output reg [3:0] q,
	output wire count
);

	always @(posedge clk or negedge rst_n) begin
		if (!rst_n) begin
			q <= 4'b0000;
		end
		else begin
			if (q == 4'b1001) begin
				q <= 4'b0000;
			end
			else begin
				q <= q + 1'b1;
			end
		end
	end
	
	assign count = (q == 4'b1001);
	
endmodule