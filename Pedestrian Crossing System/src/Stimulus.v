`timescale 1ns / 1ps
 module RGB(row,column,seg7_outselect,seg7_out,clk,rst,cnt,plus);
 output [7:0]row,column;
 output [3:0]seg7_outselect;
 output [7:0]seg7_out;
 output [2:0]cnt;
 input clk,rst,plus;
 wire divclk_1,divclk_2;
 wire [2:0]state;
 wire [3:0]sec;
 div         div1(divclk_1,divclk_2,clk,rst);  //(divclk_1,divclk_2,clk,rst);
 FSM         FSM1(state,sec,divclk_1,rst,plus);//(state,sec,clk,rst);
 led_matrix  led_matrix1(row,column,state,divclk_2,rst);//(row,column,state,clk,rst);
 seg7        seg7_1(seg7_out,seg7_outselect,sec); //(seg7_out,seg7_outselect,in);
 cnt4        cnt4_1 (cnt,divclk_1,/*rst,*/state);
 endmodule
 module div(divclk_1,divclk_2,clk,rst);
 output divclk_1,divclk_2;
 input clk,rst;
 reg [25:0]divclkcnt;
//assign divclk_1 = divclkcnt[24]; //2^i+1
 //assign divclk_2 = divclkcnt[11];
 assign divclk_1 = divclkcnt[0]; //2^i+1
 assign divclk_2 = divclkcnt[0];
 always@(posedge clk or negedge rst)begin
    if(~rst)
        divclkcnt = 0;
    else
        divclkcnt = divclkcnt + 1;
 end
 endmodule
 module seg7(seg7_out,seg7_outselect,in);
 input [3:0] in;
 output reg [7:0] seg7_out;
 output [3:0] seg7_outselect;
 assign seg7_outselect=4'b0111;
 always@(*) begin
   case (in)
      4'd0: begin seg7_out=8'b00000011; end
      4'd1: begin seg7_out=8'b10011111; end
      4'd2: begin seg7_out=8'b00100101; end
      4'd3: begin seg7_out=8'b00001101; end
      4'd4: begin seg7_out=8'b10011001; end
      4'd5: begin seg7_out=8'b01001001; end
      4'd6: begin seg7_out=8'b01000001; end
      4'd7: begin seg7_out=8'b00011111; end
      4'd8: begin seg7_out=8'b00000001; end
      4'd9: begin seg7_out=8'b00001001; end
      4'd10: begin seg7_out=8'b00010001; end
      4'd11: begin seg7_out=8'b11000001; end
      4'd12: begin seg7_out=8'b01100011; end
      4'd13: begin seg7_out=8'b10000101; end
      4'd14: begin seg7_out=8'b01100001; end
      4'd15: begin seg7_out=8'b01110001; end
      default:;
   endcase
 end
 endmodule
 module FSM(state,sec,clk,rst,plus);
 output reg [3:0] sec;
 output reg [2:0] state;
 input clk,rst,plus;
reg [24:0] devcnt;
 reg flag;
 parameter init=3'd0,green=3'd1,yellow=3'd2,red=3'd3,nyellow=3'd4,nred=3'd5,iint=3'd6;
 always@(posedge clk or negedge rst)begin
   if(~rst)begin
   sec<=0;
   state<=init;
   flag<=0;
   end
 else  if( (~plus) || (flag==1)) begin
 if(flag==0)
 begin
 state<=iint;
 flag<=1;
 end
 case(state)
 iint:
 begin
 sec<=3;
 state<=nyellow;
 end
 nyellow:
begin
 if(sec==0)
 begin
 sec<=8;
 state<=nred;
 end
 else
 sec<=sec-1;
 end
 nred:
 begin
 if(sec==0)
 begin
 sec<=0;
 state<=init;
 flag<=0;
 end
 else
 sec<=sec-1;
 end
 endcase
 end
   else  begin
      case(state)
            init:begin
                   sec<=9;
                   state<=green;
            end
            green:begin
                if(sec==0)begin
                   sec<=2;
                   state<=yellow;
                end
                else begin
                   sec<=sec-1;
                end
            end
            yellow:begin
                if(sec==0)begin
                   sec<=8;
                   state<=red;
                end
                else begin
                   sec<=sec-1; 
                end
            end
            red:begin
                if(sec==0)begin
                   sec<=9;
                   state<=green;
                end
                else begin
                   sec<=sec-1;
                end
            end
      endcase
    end
 end
 endmodule
 module led_matrix(row,column,state,clk,rst);
 output reg[7:0]row,column;
 input clk,rst;
 input [2:0] state;
 always@(posedge clk or negedge rst)
 begin
    if(~rst)
        row <= 8'b1111_1110;
    else
        row <= {row[6:0],row[7]};
end
 always@(row,state)
 begin
    if(state==1)begin
        case(row)
        //"X"
        8'b0111_1111 : column <= ~8'b00000000;
        8'b1011_1111 : column <= ~8'b01000010;
        8'b1101_1111 : column <= ~8'b00100100;
        8'b1110_1111 : column <= ~8'b00011000;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00100100;
        8'b1111_1101 : column <= ~8'b01000010;
        8'b1111_1110 : column <= ~8'b00000000;
        default : column <= 8'b0;
        endcase
    end 
    else if(state==2) begin
        case(row)
        // "X"
        8'b0111_1111 : column <= ~8'b00000000;
        8'b1011_1111 : column <= ~8'b01000010;
        8'b1101_1111 : column <= ~8'b00100100;
        8'b1110_1111 : column <= ~8'b00011000;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00100100;
        8'b1111_1101 : column <= ~8'b01000010;
        8'b1111_1110 : column <= ~8'b00000000;
        default : column <= 8'b0;
        endcase
    end 
    else if(state==3) begin
        case(row)
        //"X"
        8'b0111_1111 : column <= ~8'b00000000;
        8'b1011_1111 : column <= ~8'b01000010;
        8'b1101_1111 : column <= ~8'b00100100;
        8'b1110_1111 : column <= ~8'b00011000;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00100100;
        8'b1111_1101 : column <= ~8'b01000010;
        8'b1111_1110 : column <= ~8'b00000000;
        default : column <= 8'b0;
        endcase
    end
 else if(state==4) begin
        case(row)
        // "X"
        8'b0111_1111 : column <= ~8'b00000000;
        8'b1011_1111 : column <= ~8'b01000010;
        8'b1101_1111 : column <= ~8'b00100100;
        8'b1110_1111 : column <= ~8'b00011000;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00100100;
        8'b1111_1101 : column <= ~8'b01000010;
        8'b1111_1110 : column <= ~8'b00000000;
        default : column <= 8'b0;
        endcase
    end
    else if(state==5) begin
        case(row)
        //"Y"
        8'b0111_1111 : column <= ~8'b10000001;
        8'b1011_1111 : column <= ~8'b11000011;
        8'b1101_1111 : column <= ~8'b11100111;
        8'b1110_1111 : column <= ~8'b00111100;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00011000;
        8'b1111_1101 : column <= ~8'b00011000;
        8'b1111_1110 : column <= ~8'b00011000;
        default : column <= 8'b0;
        endcase
    end  
    else  begin
        case(row)
        //"X"
        8'b0111_1111 : column <= ~8'b00000000;
        8'b1011_1111 : column <= ~8'b01000010;
        8'b1101_1111 : column <= ~8'b00100100;
        8'b1110_1111 : column <= ~8'b00011000;
        8'b1111_0111 : column <= ~8'b00011000;
        8'b1111_1011 : column <= ~8'b00100100;
        8'b1111_1101 : column <= ~8'b01000010;
        8'b1111_1110 : column <= ~8'b00000000;
        default : column <= 8'b0;
        endcase
    end
 end
 endmodule
 module cnt4(cnt,clk,/*rst,*/state);
 output reg[2:0]cnt;
 input clk/*,rst*/;
 input [2:0]state;
 always@(posedge clk /*or negedge rst*/)
 begin
    /*if(~rst) begin
        cnt = 3'b000;
 end*/
    if (state==1) begin//g
        cnt=3'b100;
 end
 
    else if(state==2) begin//y
        cnt=3'b010;
 end
 
    else if(state==3) begin//r
        cnt=3'b001;
 end
 
 else if(state==4) begin//y
        cnt=3'b010;
 end
 
    else if (state==5) begin//r
        cnt=3'b001;
 end
 else   
     cnt=3'b000;
  
end
 endmodule

