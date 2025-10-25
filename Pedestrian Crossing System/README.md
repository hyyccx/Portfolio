Pedestrian Crossing Control System
Project Overview
An FPGA-based traffic light control system with pedestrian crossing functionality, designed for high-traffic roads with occasional pedestrian crossings.
Team Members

Yang Zhe-Lin (C109112196)
Wang De-Qi (C109112192)


Course: Basic FPGA Design Lab
Instructor: Professor Chen Ming-Zhi
Institution: National Kaohsiung First University of Science and Technology
System Description
This project implements a smart traffic light system that allows pedestrians to request crossing time by pressing a button, optimizing traffic flow on busy roads where pedestrian crossings are infrequent.
Features
Traffic Light Cycle (Normal Operation)

Green Light: 9 seconds
Yellow Light: 2 seconds
Red Light: 8 seconds

Pedestrian Crossing Mode (Button Activated)
When a pedestrian presses the button during green light:

Wait: 2 seconds
Yellow Light: 3 seconds
Red Light: 8 seconds
Returns to normal traffic light cycle

Hardware Components

FPGA Development Board
3 LEDs for traffic signals (Red, Yellow, Green)
8x8 LED Matrix for pedestrian signals

Displays "X" when crossing is prohibited
Displays walking figure when crossing is allowed


7-Segment Display for countdown timer
Push Button for pedestrian crossing request

Implementation
The system uses Verilog HDL with the following main modules:

RGB: Top-level module coordinating all components
FSM: Finite State Machine managing traffic light states
led_matrix: Controls 8x8 matrix for pedestrian signals
seg7: 7-segment display driver for countdown
div: Clock divider for timing control
cnt4: Counter for LED state indication

File Structure

Stimulus.v - Main Verilog implementation
Stimulus_tb.v - Testbench for simulation
Project documentation (PDF format)

Testing
The system has been validated through simulation showing proper state transitions and timing sequences for both normal operation and pedestrian crossing requests.
Application
This system is ideal for:

High-traffic roads with low pedestrian crossing frequency
Optimizing traffic flow while ensuring pedestrian safety
Reducing unnecessary traffic stops when no pedestrians are present

Conclusion
The project successfully demonstrates an intelligent traffic control system that balances efficient vehicle traffic flow with safe pedestrian crossing capabilities through on-demand activation.