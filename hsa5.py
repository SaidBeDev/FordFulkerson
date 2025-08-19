import random
import math
import copy

# Define the problem parameters
num_clients = 30
num_vehicles = 3
depot_index = 0
num_compartments = 4
vehicle_capacity = [100, 150, 200]
dist_matrix = [
    [0, 5, 10, 8, 15, 20, 7, 12, 9, 6],
    [5, 0, 6, 12, 8, 10, 11, 9, 13, 7],
    [10, 6, 0, 3, 7, 9, 14, 17, 5, 11],
    [8, 12, 3, 0, 6, 4, 10, 8, 7, 12],
    [15, 8, 7, 6, 0, 5, 9, 6, 8, 14],
    [20, 10, 9, 4, 5, 0, 7, 4, 11, 16],
    [7, 11, 14, 10, 9, 7, 0, 3, 6, 5],
    [12, 9, 17, 8, 6, 4, 3, 0, 8, 7],
    [9, 13, 5, 7, 8, 11, 6, 8, 0, 9],
    [6, 7, 11, 12, 14, 16, 5, 7, 9, 0]
]

dist_matrix = [[0, 65, 84, 32, 20, 23, 85, 63, 13, 16, 76, 95, 42, 94, 97, 68, 33, 5, 29, 99, 22, 17, 9, 44, 44, 27, 34, 37, 40, 74], [39, 0, 63, 40, 45, 50, 7, 64, 5, 33, 16, 45, 54, 12, 64, 70, 25, 65, 12, 27, 39, 65, 85, 16, 43, 79, 53, 67, 25, 7], [94, 32, 0, 98, 92, 88, 73, 42, 3, 44, 96, 44, 98, 28, 47, 37, 90, 74, 85, 67, 39, 38, 77, 19, 42, 92, 11, 81, 6, 79], [1, 72, 31, 0, 17, 24, 35, 40, 87, 33, 79, 67, 66, 16, 8, 16, 80, 31, 76, 53, 92, 69, 81, 96, 31, 82, 34, 80, 54, 67], [19, 49, 8, 63, 0, 9, 70, 66, 23, 26, 84, 3, 38, 55, 100, 36, 8, 22, 66, 56, 24, 93, 100, 83, 90, 95, 100, 90, 25, 10], [41, 31, 6, 36, 40, 0, 18, 76, 38, 25, 45, 76, 22, 91, 98, 54, 46, 43, 4, 63, 10, 92, 1, 35, 55, 56, 36, 21, 69, 43], [40, 4, 4, 37, 68, 69, 0, 50, 32, 60, 88, 63, 51, 59, 55, 20, 65, 19, 11, 28, 99, 20, 69, 29, 96, 75, 23, 74, 3, 58], [46, 94, 34, 33, 89, 50, 30, 0, 17, 6, 91, 21, 6, 95, 23, 87, 99, 18, 50, 8, 42, 11, 85, 16, 74, 32, 38, 38, 7, 84], [39, 66, 49, 33, 21, 18, 49, 31, 0, 22, 57, 9, 1, 15, 15, 30, 62, 38, 52, 32, 1, 33, 15, 43, 75, 57, 31, 76, 8, 66], [94, 75, 55, 68, 79, 85, 93, 46, 64, 0, 38, 100, 53, 6, 21, 28, 51, 93, 99, 84, 88, 59, 2, 91, 18, 46, 98, 21, 13, 96], [8, 17, 37, 43, 93, 64, 83, 70, 23, 84, 0, 99, 60, 88, 27, 81, 26, 47, 9, 7, 95, 32, 71, 24, 68, 29, 5, 49, 75, 68], [42, 55, 83, 35, 13, 57, 8, 80, 20, 64, 43, 0, 45, 70, 76, 25, 22, 12, 26, 16, 55, 47, 40, 33, 23, 59, 97, 38, 8, 33], [42, 30, 24, 25, 55, 90, 67, 72, 16, 95, 41, 63, 0, 86, 13, 74, 99, 98, 8, 85, 28, 58, 80, 76, 44, 64, 41, 83, 85, 41], [49, 14, 87, 86, 95, 4, 62, 46, 59, 99, 50, 69, 77, 0, 13, 38, 69, 88, 34, 15, 13, 97, 3, 20, 3, 94, 100, 57, 33, 79], [9, 8, 10, 62, 78, 97, 4, 89, 6, 16, 19, 58, 26, 40, 0, 67, 94, 89, 73, 71, 29, 76, 73, 46, 39, 35, 89, 4, 32, 2], [63, 43, 100, 82, 21, 46, 15, 33, 49, 48, 55, 94, 61, 27, 81, 0, 92, 97, 39, 18, 38, 20, 77, 79, 67, 90, 90, 3, 53, 56], [2, 90, 62, 18, 62, 2, 40, 47, 93, 10, 69, 3, 71, 93, 98, 45, 0, 36, 88, 6, 74, 22, 7, 1, 96, 4, 91, 70, 75, 26], [92, 88, 27, 55, 18, 68, 63, 84, 14, 16, 78, 3, 32, 48, 95, 78, 43, 0, 16, 42, 89, 90, 13, 4, 78, 99, 86, 95, 25, 1], [79, 96, 15, 61, 24, 81, 79, 46, 70, 32, 66, 19, 1, 29, 96, 16, 77, 72, 0, 50, 90, 21, 93, 45, 16, 32, 90, 68, 78, 92], [63, 51, 69, 93, 87, 40, 7, 32, 63, 69, 60, 23, 35, 77, 93, 1, 38, 44, 9, 0, 16, 33, 73, 91, 3, 47, 40, 84, 30, 7], [82, 4, 85, 77, 7, 51, 56, 85, 53, 27, 88, 11, 91, 44, 74, 1, 66, 58, 4, 30, 0, 48, 65, 70, 67, 82, 92, 20, 91, 47], [15, 69, 63, 45, 89, 97, 2, 24, 70, 73, 45, 21, 19, 3, 50, 68, 22, 24, 59, 88, 15, 0, 83, 80, 63, 12, 46, 23, 70, 86], [9, 15, 64, 54, 73, 3, 50, 76, 85, 58, 26, 80, 24, 4, 80, 13, 68, 93, 20, 86, 78, 4, 0, 35, 61, 37, 97, 93, 50, 88], [73, 23, 3, 48, 61, 43, 45, 83, 35, 10, 69, 28, 82, 4, 76, 98, 82, 3, 65, 76, 3, 80, 52, 0, 63, 98, 25, 98, 99, 6], [29, 75, 19, 65, 47, 75, 78, 17, 95, 8, 39, 12, 54, 71, 20, 78, 35, 28, 57, 4, 76, 19, 40, 2, 0, 45, 18, 5, 56, 12], [21, 70, 58, 31, 66, 73, 83, 43, 21, 62, 70, 87, 39, 93, 87, 37, 72, 6, 57, 67, 37, 17, 66, 87, 74, 0, 41, 49, 58, 25], [52, 40, 78, 5, 81, 57, 59, 78, 90, 13, 17, 55, 50, 67, 12, 98, 84, 57, 99, 50, 12, 88, 82, 10, 49, 30, 0, 45, 27, 71], [45, 40, 55, 50, 27, 97, 26, 23, 4, 58, 72, 91, 48, 79, 29, 92, 76, 30, 38, 67, 57, 49, 69, 46, 92, 12, 45, 0, 2, 79], [94, 2, 3, 3, 14, 72, 28, 47, 10, 13, 49, 90, 40, 4, 12, 86, 31, 67, 65, 85, 73, 65, 68, 75, 74, 44, 18, 51, 0, 53], [70, 57, 29, 5, 21, 86, 70, 3, 75, 60, 39, 32, 50, 3, 4, 54, 32, 43, 10, 53, 12, 77, 13, 30, 21, 61, 81, 58, 16, 0]]
# Define the initial solution construction (nearest neighborhood)
def construct_initial_solution():
    unvisited_clients = list(range(0, num_clients))
    trips = []
    current_capacity = [0] * num_vehicles

    while unvisited_clients:
        current_trip = []

        while unvisited_clients:
            current_tour = []
            vehicle = random.randint(0, num_vehicles - 1)
            if current_capacity[vehicle] + 1 > vehicle_capacity[vehicle]:
                break  # Skip if the vehicle is at full capacity

            current_client = depot_index
            current_tour.append(current_client)

            while current_capacity[vehicle] + 1 <= vehicle_capacity[vehicle] and unvisited_clients:
                nearest_client = min(unvisited_clients, key=lambda client: dist_matrix[current_client][client])

                if current_capacity[vehicle] + 1 + sum([len(trip) for trip in trips if trip[0] == vehicle]) > \
                        vehicle_capacity[vehicle]:
                    break  # Skip if adding the nearest client exceeds the vehicle's capacity including pending trips

                current_tour.append(nearest_client)
                unvisited_clients.remove(nearest_client)
                current_capacity[vehicle] += 1
                current_client = nearest_client

            current_tour.append(depot_index)
            current_trip.append(current_tour)

        return current_tour
        if current_trip:
            trips.append(current_trip)

    return trips


# Define the 2-opt heuristic for improving a solution
def improve_solution(trips):
    improved_trips = copy.deepcopy(trips)

    for trip in improved_trips:
        for vehicle_tour in trip:
            best_distance = calculate_tour_distance(vehicle_tour)

            for i in range(1, len(vehicle_tour) - 1):
                for j in range(i + 1, len(vehicle_tour)):
                    new_tour = vehicle_tour[:i] + vehicle_tour[i:j][::-1] + vehicle_tour[j:]
                    new_distance = calculate_tour_distance(new_tour)

                    if new_distance < best_distance:
                        best_distance = new_distance
                        vehicle_tour[:] = new_tour  # Update the vehicle's tour in-place

    return improved_trips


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
    current_distance = sum(calculate_tour_distance(tour) for trip in current_solution for tour in trip)
    best_solution = current_solution
    best_distance = current_distance

    while temperature > 0.1:
        new_solution = improve_solution(current_solution)
        new_distance = sum(calculate_tour_distance(tour) for trip in new_solution for tour in trip)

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
print(initial_solution)
best_solution, best_distance = simulated_annealing(initial_solution, temperature=10000, cooling_rate=0.99)

# Print the best solution
print("Best Solution:")
for i, trip in enumerate(best_solution):
    for j, tour in enumerate(trip):
        print(f"Vehicle {i + 1}, Trip {j + 1}: {tour}")
print(f"Best Distance: {best_distance}")
