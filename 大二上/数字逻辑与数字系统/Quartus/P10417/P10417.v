module P10417 (
    input wire clk,
    input wire rst_n,
    input wire x,
    output reg z
);

    // 状态编码
    localparam A = 3'd0, B = 3'd1, C = 3'd2, 
               D = 3'd3, E = 3'd4, F = 3'd5;

    reg [2:0] current_state, next_state;

    // 时序逻辑
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            current_state <= A;
        else
            current_state <= next_state;
    end

    // 组合逻辑
    // 根据表 P3.1 编写
    always @(*) begin
        next_state = current_state;
        z = 0;
        
        case (current_state)
            A: begin
                if (x == 0) begin next_state = C; z = 1; end
                else        begin next_state = D; z = 1; end
            end
            B: begin
                if (x == 0) begin next_state = B; z = 0; end
                else        begin next_state = C; z = 1; end
            end
            C: begin
                if (x == 0) begin next_state = C; z = 1; end
                else        begin next_state = A; z = 0; end
            end
            D: begin
                if (x == 0) begin next_state = D; z = 0; end
                else        begin next_state = C; z = 0; end
            end
            E: begin
                if (x == 0) begin next_state = E; z = 0; end
                else        begin next_state = C; z = 0; end
            end
            F: begin
                if (x == 0) begin next_state = F; z = 0; end
                else        begin next_state = C; z = 1; end
            end
            default: begin next_state = A; z = 0; end
        endcase
    end
endmodule