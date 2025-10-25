`timescale 1ns / 1ps 
////////////////////////////////////////////////////////////////////////////////// 
// Company:  
// Engineer:  
//  
// Create Date:    13:57:57 06/06/2023  
// Design Name:  
// Module Name:    Final_speed_game  
// Project Name:  
// Target Devices:  
// Tool versions:  
// Description:  
// 
// Dependencies:  
// 
// Revision:  
// Revision 0.01 - File Created 
// Additional Comments:  
// 
////////////////////////////////////////////////////////////////////////////////// 
module 
speed_EasyGo(in,clk,rst,led_out,seg7_p1,seg7_p2,seg7_t1,seg7_t2,matrix_row, 
matrix_column); 
//剩下2個bug，1.一秒沒按不變，2.按對亂加分+連續得扣分 
 
input [7:0] in; //8個輸入按鍵 
input clk,rst; 
output [7:0] led_out; //8個LED 
output [7:0] seg7_p1,seg7_p2,seg7_t1,seg7_t2; //七段顯示 
output[7:0] matrix_row, matrix_column; 
 
wire[7:0] time_cnt, point;//看時間、看分數：自己拉出來看 
wire[7:0] btn_out; //按鍵防彈跳，8個LED版本 
wire divclk_1, divclk_2,divclk_3,divclk_btn; //1:其他元件、Random[5]，2:計
時器[11] 
wire cnt_stop; 
wire[3:0] t1,t2; 
wire[2:0] randon_out; 
wire[2:0] compare_out; 
 
div div_1(.divclk_1(divclk_1),.divclk_2(divclk_2),.divclk_3(divclk_3), 
   .divclk_btn(divclk_btn),.clk(clk),.rst(rst)); //除頻[0] 和 [1] 
 
button btn_1(.btn_out(btn_out),.in(in),.clk(divclk_btn),.rst(rst));  //按鍵防彈
跳，8個LED版本 
 
compare Comp_1(.k_value(btn_out),.r_value(led_out),.clk(divclk_1), 
     .rst(rst),.led(compare_out),.cnt_stop(cnt_stop)); //比較按
的對不對 
 
Random Random_1(.Random_value(randon_out),.Rin(compare_out), 
     .clk(divclk_1),.rst(rst)); 
//輸入正確或RST產生亂數 
 
DeCoder_3to8 DeCoder1(.in(randon_out),.out(led_out)); //3對8解碼器 
 
time_down time_1(.clk(divclk_2),.rst(rst),.stop(cnt_stop), //計時器 
     .cnt_1(t1),.cnt_2(t2)); 
      
point_cnt Point_1(.clk(divclk_1),.rst(rst),.cnt_stop(cnt_stop),.cnt_point(point),    
     .comp_in(compare_out));   //計分數，獨立元件與其他
沒關係 
     
      
Light_matrix 
Light_1(.matrix_row(matrix_row),.matrix_column(matrix_column), 
      .FSM_sw(compare_out),.clk(divclk_3),.rst(rst)); 
     
 
seg7 seg7_p1_go(.seg7_out(seg7_p1),.seg7_in(point[3:0]));  //seg_個位數_分 
seg7 seg7_p2_go(.seg7_out(seg7_p2),.seg7_in(point[7:4]));  //seg_十位數_分 
seg7 seg7_t1_go(.seg7_out(seg7_t1),.seg7_in(t1));  //seg_個位數_時間 
seg7 seg7_t2_go(.seg7_out(seg7_t2),.seg7_in(t2));  //seg_十位數_時間 
 
 
endmodule 
 
 
/*------------------除頻率----------------------------*/ 
module div(divclk_1,divclk_2,divclk_3,divclk_btn,clk,rst); //舊版子頻率大約
只能20000 
 output divclk_1,divclk_2,divclk_3,divclk_btn; 
 input clk,rst; 
 reg [27:0]divclkcnt; 
  
 
 assign divclk_1 = divclkcnt[1]; //Simulation，其他元件 
 assign divclk_2 = divclkcnt[4]; //Simulation，計時器，差[3]=8倍 
 assign divclk_3 = divclkcnt[0]; //Simulation，矩陣 
 assign divclk_btn = divclkcnt[0]; //Simulation，矩陣 
 
/*  
 assign divclk_1 = divclkcnt[5]; //FPGA，其他元件  
 assign divclk_2 = divclkcnt[11]; //FPGA，計時器，5000下去除2^(11+1)，
差[6]=64倍 
 assign divclk_3 = divclkcnt[2]; //FPGA，矩陣 
 assign divclk_btn = divclkcnt[3]; //FPGA，矩陣 
*/  
 
 always@(posedge clk or posedge rst)begin 
   if(rst) 
     divclkcnt <= 28'd0; 
   else 
     divclkcnt <= divclkcnt + 28'd1; 
 end 
 
 
endmodule 
 
module button(btn_out,in,clk,rst); //de_jump(Din,Dout,clk,reset); 
 
input [7:0] in; 
input clk,rst; 
output reg [7:0] btn_out; 
 
reg [3:0] as,cs; 
 
always @(*)begin 
 case(cs) 
 4'd0: 
  as<=(in != 8'd0)? 4'd1:4'd0; 
 4'd1: 
  as<=(in != 8'd0)? 4'd2:4'd0; 
 4'd2: 
  as<=(in != 8'd0)? 4'd3:4'd0; 
 4'd3: 
  as<=(in != 8'd0)? 4'd4:4'd0; 
 4'd4: //分界，0-4按下，4-8放開 
  as<=(in != 8'd0)? 4'd4:4'd5; 
 4'd5: 
  as<=(in != 8'd0)? 4'd4:4'd6; 
 4'd6: 
  as<=(in != 8'd0)? 4'd4:4'd7; 
 4'd7: 
  as<=(in != 8'd0)? 4'd4:4'd8; 
 4'd8: 
  as<=(in != 8'd0)? 4'd4:4'd0; 
 default: 
  as<=4'd0; 
 endcase 
end 
 
always@(posedge clk or posedge rst) 
 if(rst) 
  cs <= 4'd0; 
 else 
  cs <=as; 
  
always@(*)begin 
 case(cs) 
 4'd0: 
  btn_out<=8'd0; 
 4'd1: 
  btn_out<=8'd0; 
 4'd2: 
  btn_out<=8'd0; 
 4'd3: 
  btn_out<=8'd0; 
 4'd4: //分界 
  btn_out<=in; 
 4'd5: 
  btn_out<=in; 
 4'd6: 
  btn_out<=in; 
 4'd7: 
  btn_out<=in; 
 4'd8: 
  btn_out<=in; 
 default: 
  btn_out<=8'd0; 
 endcase 
end 
 
endmodule 
 
/*------------------(完)比較器，正確給10，不正確01，沒按
00)----------------------------*/ 
module compare(k_value,r_value,clk,rst,led,cnt_stop); 
 
input [7:0] r_value; //Random值 
input [7:0] k_value; //按下的Led 
input clk,rst,cnt_stop; 
output reg[1:0] led; //led=10，換燈 
 
reg locked; //0:放開，1鎖住 
 
//以下程式，全靠前一個btn防彈跳判斷，無判斷上個led_btn是否一樣功
能 
always@(posedge clk or posedge rst) begin 
    if(rst)begin 
        led <= 2'b00; 
  locked <= 0; 
 end 
 else begin 
  if(cnt_stop) 
   led <= 2'b00; 
  else if(k_value == 0)begin 
   led <= 2'b00; 
   locked <= 0; 
  end 
  else if(locked == 0) begin 
   if (k_value == r_value)begin  //蝯血?? 
    led <= 2'b10; 
    locked <= 1; 
   end 
   else begin //不同 
    led <= 2'b01; 
    locked <= 1; 
   end 
  end 
  else begin //locked==1 
   led <= 2'b00; //回歸0 
  end 
 end 
end 
endmodule 
 
/*------------------亂數4bit,使用與compare同步頻率----------------------------*/ 
module Random(Random_value,Rin,clk,rst); 
 output reg [3:0] Random_value; 
 input [1:0] Rin; //led=>01:不正確，10:正確(切數字) 
 input clk,rst; 
 
 reg [23:0] counter; 
 reg [3:0] s_counter; 
 reg [3:0] spee_cnt; 
 reg [3:0] value; 
 reg [3:0] value_out; 
 reg change_random; 
  
 parameter rate = 24'd8; //模擬[8]，實際[64]  
  
 always@(posedge clk or posedge rst)begin 
  if(rst) spee_cnt<= 4'd0; 
  else spee_cnt<= spee_cnt + 4'd1;   
 end 
 
 always@(posedge clk or posedge rst)begin 
  if(rst)begin 
   Random_value<= 4'd0; 
   value <= 0; 
   value_out <= 0;    
  end   
  else begin 
   value <= spee_cnt; 
   if(Rin == 2'b10)begin 
    Random_value <= value_out; 
   end 
   else if(change_random == 1) begin 
    Random_value <= value_out; 
   end    
   else begin  
 
    value_out[0] <= value[3] ^ value[2]; 
    value_out[1] <= value[2] ^ value[1]; 
    value_out[2] <= value[1] ^ value[0]; 
    value_out[3] <= value[0] ^ value[3];     
   end   
  end   
 end 
  
 always@(posedge clk or posedge rst)begin 
  if(rst)begin 
   counter <= 24'd0; 
   s_counter <= 4'd0; 
  end 
  else if(Rin == 2'b10)begin //comp正確 counter規0 
   counter <= 24'd0; 
   change_random <= 1'b0; 
  end 
  else if(counter < rate) begin //模擬數到8(0~7)，實際數到64 
   change_random <= 1'b0; 
   counter <= counter + 1; 
  end 
  else begin //超過1秒，1:變換Random，這裡要超過1時賣  
   
   s_counter <= 0; 
   counter <= 24'd0; 
   change_random <= 1'b1; 
  end 
 end 
 
endmodule 
 
 
 
/*------------------3to8編碼器----------------------------*/ 
module DeCoder_3to8(in,out); 
 
    input [2:0] in; 
    output reg  [7:0] out; 
 
    always @(in) begin 
        case(in) 
            3'b000: out <= 8'b0000_0001; 
            3'b001: out <= 8'b0000_0010; 
            3'b010: out <= 8'b0000_0100; 
            3'b011: out <= 8'b0000_1000; 
            3'b100: out <= 8'b0001_0000; 
            3'b101: out <= 8'b0010_0000; 
            3'b110: out <= 8'b0100_0000; 
            3'b111: out <= 8'b1000_0000; 
            default:out <= 8'b0000_0000; 
        endcase 
    end 
 
endmodule 
 
 
/*------------------計時器，30秒倒數計時----------------------------*/ 
module time_down(clk,rst,stop,cnt_1,cnt_2); 
 
input clk,rst; 
output reg stop; 
output reg [3:0] cnt_1,cnt_2; 
 
reg [7:0] cnt_time; 
 
always@(posedge clk or posedge rst)begin 
    if(rst)begin 
        cnt_time <= 7'd30; 
  cnt_1 <=0;   //7段顯示器_個位數 
  cnt_2 <=4'd3; //7段顯示器_十位數 
  stop <= 0; 
  end 
    else if(cnt_time!=0)begin 
        cnt_time <= cnt_time - 1; 
  if(cnt_1 != 0) 
   cnt_1 <= cnt_1 - 1; 
  else begin //個位數_數到0 
   cnt_1 <= 4'd9; 
   cnt_2 <= cnt_2 - 1; 
  end 
 end 
 else begin //計時規0 
   cnt_time <= 0; 
   cnt_1 <=0; 
   cnt_2 <=0; 
   stop <= 1'b1; 
 end 
end 
 
endmodule 
 
/*------------------計分數，按對+1分----------------------------*/ 
module point_cnt(clk,rst,cnt_stop,cnt_point,comp_in); 
 
input [1:0] comp_in; 
input clk,rst,cnt_stop; 
output reg [7:0] cnt_point; 
 
always@(posedge clk or posedge rst)begin 
    if(rst)begin 
        cnt_point <= 8'd0; 
 end 
 else if(cnt_stop)begin //時間結束 
  cnt_point <= cnt_point; 
 end 
 else if(comp_in == 2'b10)begin 
  if(cnt_point < 8'd150)  
   cnt_point <= cnt_point + 1; 
  else  
   cnt_point <= 8'd0;   
 end 
 else if(comp_in == 2'b01)begin 
  if(cnt_point > 8'd0)  
   cnt_point <= cnt_point - 1; 
  else  
   cnt_point <= 8'd0; 
 end 
 else //comp_in != 2'b00 
  cnt_point <= cnt_point; 
end 
 
endmodule 
 
/*----------------Light_matrix_給compare，輸出=>01不正確:X，10正確:O，
其餘保持(完)------------------------*/ 
module Light_matrix(matrix_row,matrix_column,FSM_sw,clk,rst); 
 
 output reg [7:0] matrix_row;  
 output reg [7:0] matrix_column; 
 input [1:0] FSM_sw; 
 input clk; 
 input rst; 
   
 parameter nochange = 2'b00; 
 parameter nosame = 2'b01; 
 parameter same = 2'b10;  
 parameter nogood = 2'b11; 
 
 reg lock; //0:正確，1:不正確 
 
 always @(posedge clk or posedge rst) begin 
  if(rst) 
   matrix_row <= 8'b0000_0001; 
  else 
   matrix_row <= {matrix_row[6:0], matrix_row[7]}; 
 end 
  
 always@(posedge clk or posedge rst)begin 
  if(rst) 
   lock = 0; 
  else if(FSM_sw == nochange) 
   lock = lock; 
  else if(FSM_sw == same) 
   lock = 0; 
  else if(FSM_sw == nosame) 
   lock = 1; 
  else 
   lock = lock; 
 end 
  
  
 always@(matrix_row or FSM_sw)begin 
  if(lock==0)begin 
   case(matrix_row) //O 
    8'b0000_0001 : matrix_column <= 8'b00000000; 
    8'b0000_0010 : matrix_column <= 8'b00111100; 
    8'b0000_0100 : matrix_column <= 8'b01000010; 
    8'b0000_1000 : matrix_column <= 8'b01000010; 
    8'b0001_0000 : matrix_column <= 8'b01000010; 
    8'b0010_0000 : matrix_column <= 8'b01000010; 
    8'b0100_0000 : matrix_column <= 8'b00111100; 
    8'b1000_0000 : matrix_column <= 8'b00000000; 
    default : matrix_column <= 8'b00000000; 
   endcase 
  end 
  else begin //lock==1 
   case(matrix_row) //X 
    8'b0000_0001 : matrix_column <= 8'b10000001; 
    8'b0000_0010 : matrix_column <= 8'b01000010; 
    8'b0000_0100 : matrix_column <= 8'b00100100; 
    8'b0000_1000 : matrix_column <= 8'b00011000; 
    8'b0001_0000 : matrix_column <= 8'b00011000; 
    8'b0010_0000 : matrix_column <= 8'b00100100; 
    8'b0100_0000 : matrix_column <= 8'b01000010; 
    8'b1000_0000 : matrix_column <= 8'b10000001; 
    default : matrix_column <= 8'b00000000;  
   endcase 
  end       
 end 
 
endmodule 
 
/*------------------7段顯示器(完)----------------------------*/ 
module seg7(seg7_out, seg7_in); //共陰極7段顯示器，跟之前不一樣 
 
 input[3:0]seg7_in; 
 output reg[7:0]seg7_out; 
 
 always@(*)begin 
  case(seg7_in) 
  4'd0:begin seg7_out=8'b0011_1111;end 
  4'd1:begin seg7_out=8'b0000_0110;end 
  4'd2:begin seg7_out=8'b0101_1011;end 
  4'd3:begin seg7_out=8'b0100_1111;end 
  4'd4:begin seg7_out=8'b0110_0110;end 
  4'd5:begin seg7_out=8'b0110_1101;end 
  4'd6:begin seg7_out=8'b0111_1101;end 
  4'd7:begin seg7_out=8'b0010_0111;end 
  4'd8:begin seg7_out=8'b0111_1111;end 
  4'd9:begin seg7_out=8'b0110_0111;end 
  4'd10:begin seg7_out=8'b0111_0111;end 
4'd11:begin seg7_out=8'b0111_1100;end 
4'd12:begin seg7_out=8'b0011_1001;end 
4'd13:begin seg7_out=8'b0101_1110;end 
4'd14:begin seg7_out=8'b0111_1001;end 
4'd15:begin seg7_out=8'b0111_0001;end 
default:begin seg7_out=8'b0000_0000;end 
endcase 
end 
endmodule