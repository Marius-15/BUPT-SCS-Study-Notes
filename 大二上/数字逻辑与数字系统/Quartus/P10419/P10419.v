module P10419 (
    input wire clk,
    input wire rst_n,
    input wire k,
    output reg [1:0] state // 2位输出
);

    // 二进制编码
    localparam S0 = 2'b00;
    localparam S1 = 2'b01;
    localparam S2 = 2'b10;
    localparam S3 = 2'b11;

    reg [1:0] next_state;

    // 时序逻辑
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            state <= S0;
        else
            state <= next_state;
    end

    // 组合逻辑
    always @(*) begin
        case (state)
            S0: next_state = (k == 1) ? S1 : S0;
            S1: next_state = (k == 1) ? S2 : S1;
            S2: next_state = (k == 0) ? S3 : S2; 
            S3: next_state = (k == 1) ? S0 : S3;
            default: next_state = S0;
        endcase
    end
endmodule