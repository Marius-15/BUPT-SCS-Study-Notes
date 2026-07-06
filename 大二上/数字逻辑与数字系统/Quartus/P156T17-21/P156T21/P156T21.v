module P156T21(
	input wire clk,
	input wire k,
	input wire rst_n,
	output wire[1:0] state
);

	localparam S0 = 2'b00;
	localparam S1 = 2'b01;
	localparam S2 = 2'b10;
	localparam S3 = 2'b11;
	
	reg [1:0] current, next;
	
	always @(posedge clk or negedge rst_n) begin
		if (!rst_n) begin
			current <= S0;
		end
		else begin
			current <= next;
		end
	end
	
	always @(*) begin
		next = current;
		
		case(current)
			S0: begin
				if (k == 1'b1) begin
					next = S0;
				end
				else begin
					next = S1;
				end
			end
			S1: begin
				if (k == 1'b1) begin
					next = S2;
				end
				else begin
					next = S1;
				end
			end
			S2: begin
				if (k == 1'b1) begin
					next = S2;
				end
				else begin
					next = S3;
				end
			end
			S3: begin
				if (k == 1'b1) begin
					next = S0;
				end
				else begin
					next = S3;
				end
			end
		endcase
	end
	
	assign state = current;
endmodule
				