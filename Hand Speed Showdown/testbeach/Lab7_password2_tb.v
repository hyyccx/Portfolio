`timescale 1ns / 1ps 
 
//////////////////////////////////////////////////////////////////////////////// 
// Company:  
// Engineer: 
// 
// Create Date:   14:43:31 06/06/2023 
// Design Name:   speed_EasyGo 
// Module Name:   
C:/Users/Rebas/Desktop/FPGA_new_Git/FPGA_3nd2st/Final_project/Final_speed_game/Final_speed_tb.v 
// Project Name:  Final_speed_game 
// Target Device:   
// Tool versions:   
// Description:  
// 
// Verilog Test Fixture created by ISE for module: speed_EasyGo 
// 
// Dependencies: 
//  
// Revision: 
// Revision 0.01 - File Created 
// Additional Comments: 
//  
//////////////////////////////////////////////////////////////////////////////// 
 
module Final_speed_tb; 
 
 // Inputs 
 reg [7:0] in; 
 reg clk; 
 reg rst; 
 
 // Outputs 
 wire [7:0] led_out; 
 wire [7:0] seg7_p1; 
 wire [7:0] seg7_p2; 
 wire [7:0] seg7_t1; 
 wire [7:0] seg7_t2; 
 
 // Instantiate the Unit Under Test (UUT) 
 speed_EasyGo uut ( 
  .in(in),  
  .clk(clk),  
  .rst(rst),  
  .led_out(led_out),  
  .seg7_p1(seg7_p1),  
  .seg7_p2(seg7_p2),  
  .seg7_t1(seg7_t1),  
  .seg7_t2(seg7_t2) 
 ); 
 
 initial forever begin 
  #10 in = 8'd1;#20 in = 8'd0; 
  #10 in = 8'd2;#20 in = 8'd0; 
  #10 in = 8'd4;#20 in = 8'd0; 
  #10 in = 8'd8;#20 in = 8'd0; 
  #10 in = 8'd16;#20 in = 8'd0; 
  #10 in = 8'd32;#20 in = 8'd0; 
  #10 in = 8'd64;#20 in = 8'd0; 
  #10 in = 8'd128;#20 in = 8'd0; 
 end  
  
 initial begin 
  // Initialize Inputs 
  in = 0; 
  clk = 0; 
  rst = 0; 
  #10 rst = 1; 
  #10 rst = 0; 
  // Wait 100 ns for global reset to finish 
  #1000; 
         
  // Add stimulus here 
 
 end 
  
 initial forever #1 clk= ~clk; 
       
endmodule 