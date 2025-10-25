`timescale 1ns / 1ps
 ////////////////////////////////////////////////////////////////////////////////
 // Company: 
// Engineer:
 //
 // Create Date:   19:06:13 06/11/2022
 // Design Name:   RGB
 // Module Name:   C:/C109112192/C/tb.v
 // Project Name:  C
 // Target Device:  
// Tool versions:  
// Description: 
//
 // Verilog Test Fixture created by ISE for module: RGB
 //
 // Dependencies:
 // 
// Revision:
 // Revision 0.01 - File Created
 // Additional Comments:
 // 
////////////////////////////////////////////////////////////////////////////////
 module tb;
// Inputs
 reg clk;
 reg rst;
 reg plus;
 // Outputs
 wire [7:0] row;
 wire [7:0] column;
 wire [3:0] seg7_outselect;
 wire [7:0] seg7_out;
 wire [2:0] cnt;
 // Instantiate the Unit Under Test (UUT)
 RGB uut (
 .row(row), 
.column(column), 
.seg7_outselect(seg7_outselect), 
.seg7_out(seg7_out), 
.clk(clk), 
.rst(rst), 
.cnt(cnt), 
.plus(plus)
 );
initial begin
 clk = 0;
 forever #1 clk = ~clk;
 end
 initial begin
        rst = 0;
        #10 rst = 1;
          plus=1;
         #150 plus=0;
 #10 plus=1;
 #300 plus=0;
 #10 plus=1;
 end
      
endmodule
