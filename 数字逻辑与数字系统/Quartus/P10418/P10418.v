module P10418 (
    input wire clk,
    input wire rst_n,
    input wire k,
    output reg [3:0] state // 输出当前状态以便观察波形
);

    // S0=0001, S1=0010, S2=0100, S3=1000
    localparam S0 = 4'b0001;
    localparam S1 = 4'b0010;
    localparam S2 = 4'b0100;
    localparam S3 = 4'b1000;

    reg [3:0] next_state;

    // 时序逻辑
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            state <= S0; // 复位到 S0
        else
            state <= next_state;
    end

    // 组合逻辑：根据图 P3.13
    always @(*) begin
        next_state = 4'b0000;
        case (state)
            S0: begin
                if (k == 0) next_state = S0; // 自身循环
                else        next_state = S1; // k=1 跳转
            end
            S1: begin
                if (k == 0) next_state = S1; // 自身循环
                else        next_state = S2; // k=1 跳转
            end
            S2: begin
                if (k == 1) next_state = S2; // k=1 自身循环 (注意图)
                else        next_state = S3; // k=0 跳转
            end
            S3: begin
                if (k == 0) next_state = S3; // 自身循环
                else        next_state = S0; // k=1 跳转回 S0
            end
            default: next_state = S0;
        endcase
    end
endmodule