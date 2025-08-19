import random
import math

# Define the problem parameters
num_clients = 10
num_vehicles = 3
depot_index = 0
num_compartments = 2
vehicle_capacity = [100, 150, 200]
dist_matrix = [
    [0, 5, 10, 2, 3, 7, 8, 4, 6, 1],  # Distance matrix of size 10x10
    [5, 0, 6, 3, 2, 4, 7, 1, 9, 8],
    [10, 6, 0, 9, 8, 3, 5, 2, 7, 4],
    [2, 3, 9, 0, 1, 6, 8, 4, 7, 5],
    [3, 2, 8, 1, 0, 5, 7, 3, 6, 4],
    [7, 4, 3, 6, 5, 0, 2, 6, 3, 9],
    [8, 7, 5, 8, 7, 2, 0, 4, 2, 6],
    [4, 1, 2, 4, 3, 6, 4, 0, 3, 1],
    [6, 9, 7, 7, 6, 3, 2, 3, 0, 5],
    [1, 8, 4, 5, 4, 9, 6, 1, 5, 0]
]


# Define the initial solution construction (nearest neighbor)
def construct_initial_solution():
    tours = [[] for _ in range(num_vehicles)]
    current_capacity = [0] * num_vehicles

    # Trip 1, Tour 1
    tours[0].append([depot_index, 1, 5, depot_index])
    tours[1].append([depot_index, 4, depot_index])
    tours[2].append([depot_index])

    # Trip 1, Tour 2
    tours[0].append([depot_index, 3, 8, 7, depot_index])
    tours[1].append([depot_index, 9, depot_index])
    tours[2].append([depot_index])

    # Trip 2, Tour 1
    tours[0].append([depot_index, 10, depot_index])
    tours[1].append([depot_index])
    tours[2].append([depot_index, 1, 3, depot_index])

    # Trip 2, Tour 2
    tours[0].append([depot_index])
    tours[1].append([depot_index, 4, 7, 8, depot_index])
    tours[2].append([depot_index, 2, 6, 9, depot_index])

    return tours


# Define the 2-opt heuristic for improving a solution
def improve_solution(tours):
    improved_tours = tours

    for vehicle_tours in improved_tours:
        for tour in vehicle_tours:
            best_distance = calculate_tour_distance(tour)

            for i in range(1, len(tour) - 2):
                for j in range(i + 1, len(tour)):
                    new_tour = tour[:i] + tour[j:i - 1:-1] + tour[j + 1:]
                    new_distance = calculate_tour_distance(new_tour)

                    if new_distance < best_distance:
                        best_distance = new_distance
                        tour[:] = new_tour

    return improved_tours


# Define the objective function to calculate the total tour distance
def calculate_tour_distance(tour):
    distance = 0
    for i in range(len(tour) - 1):
        current_client = tour[i]
        next_client = tour[i + 1]
        distance += dist_matrix[current_client][next_client]
    return distance


# Define the acceptance probability function for the Simulated Annealing algorithm
def acceptance_probability(current_distance, new_distance, temperature):
    if new_distance < current_distance:
        return 1.0
    return math.exp((current_distance - new_distance) / temperature)


# Simulated Annealing algorithm
def simulated_annealing(initial_solution, temperature, cooling_rate):
    current_solution = initial_solution
    current_distance = sum(
        calculate_tour_distance(tour) for vehicle_tours in current_solution for tour in vehicle_tours)
    best_solution = current_solution
    best_distance = current_distance

    while temperature > 0.1:
        new_solution = improve_solution(current_solution)
        new_distance = sum(calculate_tour_distance(tour) for vehicle_tours in new_solution for tour in vehicle_tours)

        if acceptance_probability(current_distance, new_distance, temperature) > random.random():
            current_solution = new_solution
            current_distance = new_distance

        if new_distance < best_distance:
            best_solution = new_solution
            best_distance = new_distance

        temperature *= cooling_rate

    return best_solution, best_distance


# Run the Simulated Annealing algorithm
initial_solution = construct_initial_solution()
best_solution, best_distance = simulated_annealing(initial_solution, temperature=10000, cooling_rate=0.99)

# Print the best solution
print("Best Solution:")
for vehicle, vehicle_tours in enumerate(best_solution):
    for tour in vehicle_tours:
        print(f"Vehicle {vehicle + 1}, Tour: {tour}")
print(f"Best Distance: {best_distance}")
