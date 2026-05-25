# TO DO:
# Make buttons to change simulation speed (and maybe a "step frame" button)
# Display average wait time & count down for when light will turn green next
# Make buttons to change car spawn rate

import pygame
import random
import math
from enum import Enum
from statistics import fmean

SCREEN_WIDTH, SCREEN_HEIGHT = 1500, 750 # pixels
MIN_CAR_SPEED = 80 # pixels per second, 10 pixels = 1 meter -> 8 m/s or ~30 km/h at this scale
MAX_CAR_SPEED = 140 # pixels per second, 10 pixels = 1 meter -> 14 m/s or ~50 km/h at this scale
CAR_WIDTH, CAR_HEIGHT = SCREEN_WIDTH / 10, SCREEN_HEIGHT / 10
MIN_DISTANCE_BETWEEN_CARS = 100 # pixels
MIN_TIME_BETWEEN_CAR_SPAWNS = (CAR_WIDTH + MIN_DISTANCE_BETWEEN_CARS) / MIN_CAR_SPEED # Timed so that car spawns are at least at the minimum distance between each other
DISTANCE_TO_TRAVEL = SCREEN_WIDTH * 2 / 3
MAX_TIME_TO_TRAVEL = DISTANCE_TO_TRAVEL / MIN_CAR_SPEED
MIN_GREEN_TIME = 15 # Minimum time that a light has to stay green in seconds
AMBER_WARNING_TIME = 2 # Time that amber light stays on before switching states in seconds

class Car:
    instances = {
        "GoingLeft": [],
        "GoingRight": []
    }

    # Where to move to based on time since last frame and next checkpoint
    def drive(self, dt, screen):        
        coord = coords[self.direction][self.next_coord]
        
        traffic_light = traffic_lights[self.direction]
        self.at_traffic_light = self.pos == traffic_light["CarCoords"]

        index = Car.instances[self.direction].index(self)
        if index >= 1:
            car_in_front = Car.instances[self.direction][index - 1]

        # If the car in front is slower, or at a stop light, temporarily set the car's speed to 0.
        if (self.at_traffic_light and traffic_light["TrafficLight"].state in (TrafficLight.State.RED, TrafficLight.State.RED_AND_AMBER)) or (self.pos == coords[self.direction][0] and index >= 1 and abs(car_in_front.pos[0] - self.pos[0]) - CAR_WIDTH <= MIN_DISTANCE_BETWEEN_CARS):
            self.speed = 0
            self.time_stopped += dt
        elif index >= 1 and abs(car_in_front.pos[0] - self.pos[0]) - CAR_WIDTH <= MIN_DISTANCE_BETWEEN_CARS:
            self.speed = car_in_front.speed
        else:
            self.speed = self.original_speed
        
        delta_x_to_coord = coord[0] - self.pos[0]
        delta_y_to_coord = coord[1] - self.pos[1]
        slope_angle = math.atan(delta_y_to_coord / delta_x_to_coord)
        distance_to_coord = math.sqrt(delta_x_to_coord**2 + delta_y_to_coord**2)
        if self.direction == "GoingLeft":
            distance_to_coord *= -1
        delta_x = min(self.speed * dt, distance_to_coord, key=abs) * math.cos(slope_angle)
        delta_y = min(self.speed * dt, distance_to_coord, key=abs) * math.sin(slope_angle)
        self.pos = (self.pos[0] + delta_x, self.pos[1] + delta_y)
        
        if self.direction == "GoingLeft":
            screen.blit(pygame.transform.rotate(self.surface, 180), self.pos)
        elif self.direction == "GoingRight":
            screen.blit(self.surface, self.pos)

        if self.pos == coords[self.direction][-1]:
            wait_times.append(self.time_stopped)
            Car.instances[self.direction].remove(self)
            return
        
        if (self.pos == coord):
            self.next_coord += 1

    def __init__(self):
        self.surface = pygame.image.load_sized_svg(f"./Media/CarImages/Car{random.randint(1, 3)}.svg", (CAR_WIDTH, CAR_HEIGHT))
        self.speed = random.randint(MIN_CAR_SPEED, MAX_CAR_SPEED)
        self.direction = ("GoingLeft", "GoingRight")[random.randint(0, 1)]
        if self.direction == "GoingLeft":
            self.speed *= -1
        self.original_speed = self.speed
        self.next_coord = 1
        self.pos = coords[self.direction][0]
        self.at_traffic_light = False
        self.time_stopped = 0
        Car.instances[self.direction].append(self)

class TrafficLight:
    size = (SCREEN_WIDTH / 24, SCREEN_HEIGHT / 4)
    
    def __draw_circles(self, red_val, amber_val, green_val):
        self.red_light_surface = pygame.draw.circle(self.surface, red_val, (TrafficLight.size[0] / 2, TrafficLight.size[1] / 5), TrafficLight.size[0] * 8 / 10 / 2)
        self.amber_light_surface = pygame.draw.circle(self.surface, amber_val, (TrafficLight.size[0] / 2, TrafficLight.size[1] / 2), TrafficLight.size[0] * 8 / 10 / 2)
        self.green_light_surface = pygame.draw.circle(self.surface, green_val, (TrafficLight.size[0] / 2, TrafficLight.size[1] * 4 / 5), TrafficLight.size[0] * 8 / 10 / 2)

    def update_state(self, state, screen):
        self.state = state
        match state:
            case TrafficLight.State.GREEN:
                self.__draw_circles("#7F0000", "#7F6000", "#00FF00")
            case TrafficLight.State.AMBER:
                self.__draw_circles("#7F0000", "#FFC000", "#007F00")
            case TrafficLight.State.RED:
                self.__draw_circles("#FF0000", "#7F6000", "#007F00")
            case TrafficLight.State.RED_AND_AMBER:
                self.__draw_circles("#FF0000", "#FFC000", "#007F00")
            
        screen.blit(self.surface, self.pos)
    
    def __init__(self, pos):
        self.pos = pos
        self.surface = pygame.Surface(TrafficLight.size)
        self.surface.fill("#111111")
        self.state = TrafficLight.State.RED

    class State(Enum):
        GREEN = 1
        AMBER = 2
        RED = 3
        RED_AND_AMBER = 4

def draw_background():
    # fill the screen with a color to wipe away anything from last frame
    screen.fill("#9C9C9C")

    # draw road
    pygame.draw.polygon(screen, "#222222", [
        (0, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 6), 
        (SCREEN_WIDTH / 6, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 6), 
        (SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 9),
        (SCREEN_WIDTH - SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 9),
        (SCREEN_WIDTH - SCREEN_WIDTH / 6, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 6),
        (SCREEN_WIDTH, SCREEN_HEIGHT / 2 + SCREEN_HEIGHT / 6),

        (SCREEN_WIDTH, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 6),
        (SCREEN_WIDTH - SCREEN_WIDTH / 6, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 6),
        (SCREEN_WIDTH - SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 9),
        (SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 9),
        (SCREEN_WIDTH / 6, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 6),
        (0, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 6)
    ])

    
    # Road lines
    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH / 90, SCREEN_HEIGHT / 2), (SCREEN_WIDTH / 90 + SCREEN_WIDTH / 20, SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))
    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH / 90 + SCREEN_WIDTH / 20 + SCREEN_WIDTH / 45, SCREEN_HEIGHT / 2), (SCREEN_WIDTH / 90 + 2 * SCREEN_WIDTH / 20 + SCREEN_WIDTH / 45, SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))
    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH / 90 + 2 * SCREEN_WIDTH / 20 + 2 * SCREEN_WIDTH / 45, SCREEN_HEIGHT / 2), (SCREEN_WIDTH / 90 + 3 * SCREEN_WIDTH / 20 + 2 * SCREEN_WIDTH / 45, SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))

    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH - SCREEN_WIDTH / 90, SCREEN_HEIGHT / 2), (SCREEN_WIDTH - (SCREEN_WIDTH / 90 + SCREEN_WIDTH / 20), SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))
    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH - (SCREEN_WIDTH / 90 + SCREEN_WIDTH / 20 + SCREEN_WIDTH / 45), SCREEN_HEIGHT / 2), (SCREEN_WIDTH - (SCREEN_WIDTH / 90 + 2 * SCREEN_WIDTH / 20 + SCREEN_WIDTH / 45), SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))
    pygame.draw.line(screen, "#cccccc", (SCREEN_WIDTH - (SCREEN_WIDTH / 90 + 2 * SCREEN_WIDTH / 20 + 2 * SCREEN_WIDTH / 45), SCREEN_HEIGHT / 2), (SCREEN_WIDTH - (SCREEN_WIDTH / 90 + 3 * SCREEN_WIDTH / 20 + 2 * SCREEN_WIDTH / 45), SCREEN_HEIGHT / 2), int(SCREEN_HEIGHT / 250))

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Traffic Light Simulator")
pygame.display.set_icon(pygame.image.load_sized_svg(f"./Media/TrafficLight.svg", (100, 100)))
font = pygame.font.Font(size=40)
running = True
sim_speed_multiplier = 3
dt = 0
elapsed = 0
time_since_last_car_spawn_attempt = 0
end_time = MAX_TIME_TO_TRAVEL
min_green_end_time = MIN_GREEN_TIME
wait_times = []

# List of coordinates (keyframes) that cars will animate to depending on whether the car is going to the left or to the right
coords = {
    "GoingLeft": (
        (SCREEN_WIDTH, SCREEN_HEIGHT * 5 / 12 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH * 5 / 6, SCREEN_HEIGHT * 5 / 12 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH * 3 / 4, SCREEN_HEIGHT / 2 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH / 4 - CAR_WIDTH + SCREEN_WIDTH / 20, SCREEN_HEIGHT / 2 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH / 6 - CAR_WIDTH + SCREEN_WIDTH / 20, SCREEN_HEIGHT * 5 / 12 - CAR_HEIGHT / 2),
        (-CAR_WIDTH, SCREEN_HEIGHT * 5 / 12 - CAR_HEIGHT / 2)
    ),
    "GoingRight": (
        (-CAR_WIDTH, SCREEN_HEIGHT * 7 / 12 - CAR_HEIGHT / 2), 
        (SCREEN_WIDTH / 6 - CAR_WIDTH, SCREEN_HEIGHT * 7 / 12 - CAR_HEIGHT / 2), 
        (SCREEN_WIDTH / 4 - CAR_WIDTH, SCREEN_HEIGHT / 2 - CAR_HEIGHT / 2), 
        (SCREEN_WIDTH * 3 / 4 - SCREEN_WIDTH / 20, SCREEN_HEIGHT / 2 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH * 5 / 6 - SCREEN_WIDTH / 20, SCREEN_HEIGHT * 7 / 12 - CAR_HEIGHT / 2),
        (SCREEN_WIDTH, SCREEN_HEIGHT * 7 / 12 - CAR_HEIGHT / 2)
    )
}

traffic_lights = {
    "GoingLeft": {
        "TrafficLight": TrafficLight((SCREEN_WIDTH * 3 / 4, SCREEN_HEIGHT * 1 / 3 - TrafficLight.size[1])),
        "CarCoords": coords["GoingLeft"][1]
    },
    "GoingRight": {
        "TrafficLight": TrafficLight((SCREEN_WIDTH * 1 / 5, SCREEN_HEIGHT * 2 / 3)),
        "CarCoords": coords["GoingRight"][1]
    }
}

last_green_side_was_left = True
traffic_lights["GoingRight"]["TrafficLight"].update_state(TrafficLight.State.GREEN, screen)

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    time_since_last_car_spawn_attempt += dt
    elapsed += dt

    draw_background()

    for direction in Car.instances.values():
        for car in direction:
            car.drive(dt, screen)
    
    if time_since_last_car_spawn_attempt >= MIN_TIME_BETWEEN_CAR_SPAWNS:
        time_since_last_car_spawn_attempt = 0
        if random.randint(1, 4) == 1:
            Car()

    for traffic_light in traffic_lights.values():
        traffic_light["TrafficLight"].update_state(traffic_light["TrafficLight"].state, screen)
    
    car_at_left_traffic_light = bool([car for car in Car.instances["GoingRight"] if car.at_traffic_light])
    car_at_right_traffic_light = bool([car for car in Car.instances["GoingLeft"] if car.at_traffic_light])

    turn_left_red_confitions = (
        traffic_lights["GoingRight"]["TrafficLight"].state == TrafficLight.State.AMBER and
        elapsed >= min_green_end_time
    )

    turn_left_red_and_amber_conditions = (
        car_at_left_traffic_light and
        traffic_lights["GoingRight"]["TrafficLight"].state == TrafficLight.State.RED and
        traffic_lights["GoingLeft"]["TrafficLight"].state == TrafficLight.State.RED and
        elapsed >= end_time and
        not last_green_side_was_left
    )

    turn_left_green_conditions = (
        traffic_lights["GoingRight"]["TrafficLight"].state == TrafficLight.State.RED_AND_AMBER and
        elapsed >= end_time + AMBER_WARNING_TIME
    )

    turn_left_amber_confitions = (
        car_at_right_traffic_light and
        traffic_lights["GoingRight"]["TrafficLight"].state == TrafficLight.State.GREEN and
        elapsed >= min_green_end_time - AMBER_WARNING_TIME
    )

    turn_right_red_conditions = (
        traffic_lights["GoingLeft"]["TrafficLight"].state == TrafficLight.State.AMBER and
        elapsed >= min_green_end_time
    )
    
    turn_right_red_and_amber_conditions = (
        car_at_right_traffic_light and
        traffic_lights["GoingLeft"]["TrafficLight"].state == TrafficLight.State.RED and
        traffic_lights["GoingRight"]["TrafficLight"].state == TrafficLight.State.RED and
        elapsed >= end_time and
        last_green_side_was_left
    )

    turn_right_green_conditions = (
        traffic_lights["GoingLeft"]["TrafficLight"].state == TrafficLight.State.RED_AND_AMBER and
        elapsed >= end_time + AMBER_WARNING_TIME
    )

    turn_right_amber_conditions = (
        car_at_left_traffic_light and
        traffic_lights["GoingLeft"]["TrafficLight"].state == TrafficLight.State.GREEN and
        elapsed >= min_green_end_time - AMBER_WARNING_TIME
    )

    min_green_end_time_conditions = turn_left_red_and_amber_conditions or turn_right_red_and_amber_conditions

    end_time_conditions = (
        car_at_left_traffic_light and 
        traffic_lights["GoingRight"]["TrafficLight"].state in (TrafficLight.State.GREEN, TrafficLight.State.AMBER)
    ) or (
        car_at_right_traffic_light and
        traffic_lights["GoingLeft"]["TrafficLight"].state in (TrafficLight.State.GREEN, TrafficLight.State.AMBER)
    )

    if min_green_end_time_conditions: min_green_end_time = elapsed + MIN_GREEN_TIME
    if end_time_conditions: end_time = elapsed + MAX_TIME_TO_TRAVEL

    if turn_left_red_confitions: traffic_lights["GoingRight"]["TrafficLight"].update_state(TrafficLight.State.RED, screen)
    if turn_left_amber_confitions: traffic_lights["GoingRight"]["TrafficLight"].update_state(TrafficLight.State.AMBER, screen); min_green_end_time = elapsed + AMBER_WARNING_TIME
    if turn_left_red_and_amber_conditions: traffic_lights["GoingRight"]["TrafficLight"].update_state(TrafficLight.State.RED_AND_AMBER, screen); last_green_side_was_left = True; end_time = elapsed
    if turn_left_green_conditions: traffic_lights["GoingRight"]["TrafficLight"].update_state(TrafficLight.State.GREEN, screen)

    if turn_right_red_conditions: traffic_lights["GoingLeft"]["TrafficLight"].update_state(TrafficLight.State.RED, screen)
    if turn_right_amber_conditions: traffic_lights["GoingLeft"]["TrafficLight"].update_state(TrafficLight.State.AMBER, screen); min_green_end_time = elapsed + AMBER_WARNING_TIME
    if turn_right_red_and_amber_conditions: traffic_lights["GoingLeft"]["TrafficLight"].update_state(TrafficLight.State.RED_AND_AMBER, screen); last_green_side_was_left = False; end_time = elapsed
    if turn_right_green_conditions: traffic_lights["GoingLeft"]["TrafficLight"].update_state(TrafficLight.State.GREEN, screen)

    if len(wait_times) > 0:
        screen.blit(font.render(f"Average wait time: {round(fmean(wait_times), 2)} seconds", True, "#FFFF00", "#141414"), (0,0))
    else:
        screen.blit(font.render("Average wait time: 0.0 seconds", True, "#FFFF00", "#141414"), (0,0))
    # refresh the screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since last frame
    dt = clock.tick(60) / 1000 * sim_speed_multiplier

pygame.quit()