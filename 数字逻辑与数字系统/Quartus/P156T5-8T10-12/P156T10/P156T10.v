module P156T10(
	input IN1, IN2, IN3, IN4, IN5, IN6, IN7, IN8, IN9,
	output OUT1, OUT2, OUT3, OUT4
);

	assign OUT1 = ~(IN1 & IN2 & IN3);
	assign OUT2 = ~(IN4 & IN5 & IN6);
	assign OUT3 = ~(IN7 & IN8 & IN9);
	assign OUT4 = ~OUT1 | ~OUT2 | ~OUT3;
	
endmodule
