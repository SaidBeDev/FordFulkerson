import random
import numpy as np
import copy


class MCVRPSolution:
    def __init__(self, num_depots, num_customers, num_vehicles, num_compartments, distances, demands, capacities):
        self.num_depots = num_depots
        self.num_customers = num_customers
        self.num_vehicles = num_vehicles
        self.num_compartments = num_compartments
        self.distances = distances
        self.demands = demands
        self.capacities = capacities
        self.routes = [[] for _ in range(num_vehicles)]
        self.route_costs = [0] * num_vehicles

    def initialize_solution(self):
        remaining_customers = set(range(1, self.num_customers))
        for vehicle in range(self.num_vehicles):
            current_depot = random.randint(0, self.num_depots - 1)
            self.routes[vehicle].append(current_depot)
            current_capacity = copy.deepcopy(self.capacities[vehicle])
            while remaining_customers:
                valid_customers = [c for c in remaining_customers if all(self.demands[c][compartment] <= current_capacity[compartment] for compartment in range(self.num_compartments))]
                if not valid_customers:
                    break
                next_customer = random.choice(valid_customers)
                self.routes[vehicle].append(next_customer)
                self.route_costs[vehicle] += self.distances[self.routes[vehicle][-2]][next_customer]
                for compartment in range(self.num_compartments):
                    current_capacity[compartment] -= self.demands[next_customer][compartment]
                remaining_customers.remove(next_customer)
            self.routes[vehicle].append(current_depot)
            self.route_costs[vehicle] += self.distances[self.routes[vehicle][-2]][current_depot]

    def evaluate_solution(self):
        return sum(self.route_costs)

    def swap_routes(self, route1, route2, index1, index2):
        self.route_costs[route1] -= self.distances[self.routes[route1][index1-1]][self.routes[route1][index1]]
        self.route_costs[route1] -= self.distances[self.routes[route1][index1]][self.routes[route1][index1+1]]
        self.route_costs[route2] -= self.distances[self.routes[route2][index2-1]][self.routes[route2][index2]]
        self.route_costs[route2] -= self.distances[self.routes[route2][index2]][self.routes[route2][index2+1]]

        self.route_costs[route1] += self.distances[self.routes[route1][index1-1]][self.routes[route2][index2]]
        self.route_costs[route1] += self.distances[self.routes[route2][index2]][self.routes[route1][index1+1]]
        self.route_costs[route2] += self.distances[self.routes[route2][index2-1]][self.routes[route1][index1]]
        self.route_costs[route2] += self.distances[self.routes[route1][index1]][self.routes[route2][index2+1]]

        self.routes[route1][index1], self.routes[route2][index2] = self.routes[route2][index2], self.routes[route1][index1]

    def apply_2opt(self, route, index1, index2):
        self.route_costs[route] -= self.distances[self.routes[route][index1-1]][self.routes[route][index1]]
        self.route_costs[route] -= self.distances[self.routes[route][index2]][self.routes[route][index2+1]]

        self.route_costs[route] += self.distances[self.routes[route][index1-1]][self.routes[route][index2]]
        self.route_costs[route] += self.distances[self.routes[route][index1]][self.routes[route][index2+1]]

        self.routes[route][index1:index2+1] = reversed(self.routes[route][index1:index2+1])

    def apply_tabu_search(self, tabu_tenure, max_iterations):
        tabu_list = []
        best_solution = copy.deepcopy(self)
        current_solution = copy.deepcopy(self)
        best_cost = best_solution.evaluate_solution()
        current_cost = current_solution.evaluate_solution()

        for _ in range(max_iterations):
            for route1 in range(self.num_vehicles):
                for index1 in range(1, len(self.routes[route1])-1):
                    for route2 in range(self.num_vehicles):
                        if route1 == route2:
                            start_index = index1 + 1
                        else:
                            start_index = 1
                        for index2 in range(start_index, len(self.routes[route2])-1):
                            current_solution.swap_routes(route1, route2, index1, index2)
                            move = (route1, route2, index1, index2)
                            if move not in tabu_list:
                                current_cost = current_solution.evaluate_solution()
                                if current_cost < best_cost:
                                    best_solution = copy.deepcopy(current_solution)
                                    best_cost = current_cost
                                tabu_list.append(move)
                                if len(tabu_list) > tabu_tenure:
                                    tabu_list.pop(0)
                            current_solution.swap_routes(route1, route2, index1, index2)

            if current_cost == best_cost:
                break

        return best_solution


def simulated_annealing(initial_solution, initial_temperature, cooling_rate, max_iterations):
    current_solution = copy.deepcopy(initial_solution)
    current_cost = current_solution.evaluate_solution()
    best_solution = copy.deepcopy(current_solution)
    best_cost = current_cost
    temperature = initial_temperature

    for _ in range(max_iterations):
        for _ in range(max_iterations):
            new_solution = copy.deepcopy(current_solution)
            route1 = random.randint(0, new_solution.num_vehicles - 1)
            route2 = random.randint(0, new_solution.num_vehicles - 1)
            index1 = random.randint(1, len(new_solution.routes[route1]) - 2)
            index2 = random.randint(1, len(new_solution.routes[route2]) - 2)
            new_solution.swap_routes(route1, route2, index1, index2)
            new_cost = new_solution.evaluate_solution()
            cost_diff = new_cost - current_cost

            if cost_diff < 0 or random.uniform(0, 1) < np.exp(-cost_diff / temperature):
                current_solution = copy.deepcopy(new_solution)
                current_cost = new_cost

                if current_cost < best_cost:
                    best_solution = copy.deepcopy(current_solution)
                    best_cost = current_cost

        temperature *= cooling_rate

    return best_solution


def apply_2opt_local_search(solution):
    improved_solution = copy.deepcopy(solution)
    for vehicle in range(improved_solution.num_vehicles):
        route = improved_solution.routes[vehicle]
        best_route = route
        best_cost = improved_solution.route_costs[vehicle]
        improved = True
        while improved:
            current_route = best_route
            current_cost = best_cost
            for i in range(1, len(route) - 2):
                for j in range(i + 1, len(route) - 1):
                    improved_solution.apply_2opt(vehicle, i, j)
                    current_cost = improved_solution.evaluate_solution()
                    if current_cost < best_cost:
                        best_route = improved_solution.routes[vehicle]
                        best_cost = current_cost
            if current_route == best_route:
                improved = False
            else:
                route = best_route
    return improved_solution


# Example usage
def main():
    num_depots = 1
    num_customers = 10
    num_vehicles = 3
    num_compartments = 2

    # Generate random distances, demands, and capacities
    distances = np.random.rand(num_customers + num_depots, num_customers + num_depots)
    demands = [0] + [[random.randint(1, 5) for _ in range(num_compartments)] for _ in range(num_customers)]
    capacities = [[random.randint(1, 5) for _ in range(num_compartments)] for _ in range(num_vehicles)]

    initial_solution = MCVRPSolution(num_depots, num_customers, num_vehicles, num_compartments, distances, demands, capacities)
    initial_solution.initialize_solution()

    # Parameters for the algorithm
    initial_temperature = 1000
    cooling_rate = 0.99
    max_iterations = 100

    # Apply the hybrid algorithm
    best_solution = simulated_annealing(initial_solution, initial_temperature, cooling_rate, max_iterations)
    best_solution = best_solution.apply_tabu_search(tabu_tenure=10, max_iterations=100)
    best_solution = apply_2opt_local_search(best_solution)

    print("Best Solution Cost:", best_solution.evaluate_solution())
    print("Best Solution Routes:", best_solution.routes)


if __name__ == "__main__":
    main()
