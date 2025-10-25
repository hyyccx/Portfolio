Speed Challenge Game - FPGA Implementation
Project Overview
An interactive FPGA-based reaction speed game that tests players' ability to quickly press the correct button corresponding to a randomly lit LED. Players race against a 30-second timer to achieve the highest score possible.
Team Members
Yang Bo-Yu (C109112130)
Yang Zhe-Lin (C109112196)
Course: Hardware-Software Co-Design
Instructor: Professor Chen Ming-Zhi
Institution: National Kaohsiung University of Science and Technology, Department of Electronic Engineering
System Description
This project implements a speed challenge game where players must quickly identify and press the button corresponding to a lit LED. The system features real-time scoring, countdown timer, and visual feedback through an LED matrix display.
Game Rules

First to Press: The faster you press the correct button corresponding to the lit LED, the more points you can earn
Correct Press: Pressing the correct LED button awards +1 point
Wrong Press: Pressing an incorrect button deducts 1 point (minimum score is 0)
Timeout: If no button is pressed within approximately 1 second, a new random LED lights up
Game Duration: 30 seconds countdown timer
Score Persistence: The game maintains your score throughout gameplay until time expires

Hardware Components
FPGA Development Board
9 Push Buttons (8 for gameplay + 1 reset)
8 LEDs for target indication
8x8 LED Matrix for visual feedback

Displays "O" pattern when correct button is pressed
Displays "X" pattern when wrong button is pressed
4 Seven-Segment Displays
2 displays for current score (tens and ones digit)
2 displays for countdown timer (tens and ones digit)
1 Buzzer for audio feedback (optional)

Implementation
The system uses Verilog HDL with the following main modules:
speed_EasyGo: Top-level module coordinating all components
div: Clock divider generating different frequencies for various components
button: Button debouncer using FSM to eliminate mechanical bounce
compare: Comparator checking if pressed button matches the target LED
Random: Pseudo-random number generator using XOR-based LFSR
DeCoder_3to8: 3-to-8 decoder converting random value to LED pattern
time_down: 30-second countdown timer
point_cnt: Score counter with increment/decrement logic
Light_matrix: LED matrix controller for O/X visual feedback display
seg7: 7-segment display decoder (4 instances for score and time)
Game Logic Flow
Start → Reset → Random LED Lights Up → Player Presses Button
→ If Correct: Score +1, New Random LED
→ If Wrong: Score -1 (minimum 0), Same LED
→ If Timeout (~1 sec): New Random LED, No score change
→ Repeat until Timer Reaches 0 → Game Over (Score Freezes)
Timing Configuration
Simulation Settings:

Main component clock: divclkcnt[1]
Timer clock: divclkcnt[4] (8x slower)
Matrix refresh clock: divclkcnt[0]
Button debounce clock: divclkcnt[0]

FPGA Settings:

Main component clock: divclkcnt[5]
Timer clock: divclkcnt[11] (64x slower)
Matrix refresh clock: divclkcnt[2]
Button debounce clock: divclkcnt[3]

File Structure
Lab7_password2.v - Main Verilog implementation
Lab7_password2_tb.v - Testbench for simulation
README.md - This documentation
Testing
The system has been validated through simulation showing proper functionality:

Reset correctly initializes all components to 0
Correct button press increments score and generates new random LED
Incorrect button press decrements score (minimum 0)
Timeout mechanism changes LED after approximately 1 second of inactivity
30-second countdown timer functions properly
Score freezes when timer reaches 0 (game over)

Module Hierarchy
speed_EasyGo (Top Module)

div (Clock Divider)
button (Button Debouncer)
compare (Comparator)
Random (Random Number Generator)
DeCoder_3to8 (3-to-8 Decoder)
time_down (Countdown Timer)
point_cnt (Score Counter)
Light_matrix (LED Matrix Controller)
seg7 x4 (7-Segment Decoders)

Technical Specifications
Input Buttons: 8 game buttons + 1 reset button
Output LEDs: 8 LEDs
Score Range: 0-99
Game Duration: 30 seconds
LED Matrix: 8x8
Random Range: 0-7 (8 LED positions)
Display Type: Common anode 7-segment
Features
Real-time random LED generation
Button debouncing for reliable input detection
Visual feedback via LED matrix (O for correct, X for incorrect)
30-second countdown timer with 7-segment display
Score tracking with +1/-1 point system
Dual 7-segment displays for score visualization
Dual 7-segment displays for time remaining
Game-over detection with score freeze
Automatic LED change on timeout
Application
This game system is ideal for:

Reaction speed training and testing
Hand-eye coordination improvement
Educational FPGA project demonstrations
Interactive entertainment systems
Embedded system design learning

Future Improvements
Add difficulty levels with adjustable timeout duration
Implement sound effects through buzzer
Add multi-player competition mode
Include high score memory with EEPROM
Implement combo multiplier for consecutive correct presses
Add different game modes (survival, time attack, etc.)
Improve random number generation algorithm
Conclusion
The project successfully demonstrates a complete embedded game system combining hardware peripherals with software logic. It showcases fundamental FPGA design concepts including finite state machines, clock management, peripheral interfacing, and real-time system design. The game provides an engaging way to test and improve reaction speed while demonstrating practical applications of digital system design.