<div align="center">
    <img src="./Media/TrafficLightSim.gif" height=400px alt="Simulation Demo GIF (may take time to load...)">
</div>

## Algorithm
The goal is to avoid the scenario where the light is red when no cars are at the other side or traversing to minimize time spent at a stop light.

Here's a flow chart with the different traffic light states. Rectangles represent setting variables and hexagons represent conditions that need to be met in order to pass to the next state. This logic runs for each traffic light at both ends of the road.  
<div align="center">
    <img src="./Media/TrafficLightAlgorithm.png" border-radius=10px alt="Demo GIF">
</div>

## Installation & Usage
1. Install the `pygame-ce` python library
    ```bash
    pip install pygame-ce
    ```
2. Clone repo
    ```
    git clone https://github.com/reflectd/Traffic-Light-Simulator
    cd Traffic-Light-Simulator
    ```
3. Run the simulation
    ```bash
    # Optimized algorithm
    python optimized.py

    # Standard time-based switching
    python unoptimized.py
    ```
> [!TIP]  
> Change the `sim_speed_multiplier` variable on line 157 to speed up the simulation (default is 3x speed). Average wait times are based on the time passed in the simulation and not in real life.