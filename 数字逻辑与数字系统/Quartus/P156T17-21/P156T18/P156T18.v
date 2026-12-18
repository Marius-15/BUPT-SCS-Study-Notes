module P156T18(
	input wire clk,
	input wire rst_n,
	input wire [3:0] D,
	input wire dir,
	input wire en,
	output reg [3:0] Q
);

	always @(posedge clk or negedge rst_n) begin
		if (!rst_n) begin
			Q <= 4'b0000;
		end
		else if (en) begin
			Q <= D;
		end
		else begin
			if (dir == 1'b1) begin
			//左移
				Q <= {Q[2:0], 1'b0};
			end
			else begin
			//右移
				Q <= {1'b0, Q[3:1]};
			end
		end
	end
endmodule