import random
import math

class Depot:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Customer:
    def __init__(self, x, y, demand):
        self.x = x
        self.y = y
        self.demand = demand

class Vehicle:
    def __init__(self, capacity):
        self.capacity = capacity
        self.route = []

class Problem:
    def __init__(self, depot, customers, vehicles):
        self.depot = depot
        self.customers = customers
        self.vehicles = vehicles

    def calculate_distance(self, node1, node2):
        return math.sqrt((node1.x - node2.x)**2 + (node1.y - node2.y)**2)

    def calculate_route_cost(self, route):
        if len(route) == 0:
            return 0.0

        cost = self.calculate_distance(self.depot, route[0])

        for i in range(len(route) - 1):
            cost += self.calculate_distance(route[i], route[i+1])

        cost += self.calculate_distance(route[-1], self.depot)

        return cost

    def calculate_total_cost(self):
        total_cost = 0.0

        for vehicle in self.vehicles:
            total_cost += self.calculate_route_cost(vehicle.route)

        return total_cost

    def generate_initial_solution(self):
        remaining_customers = self.customers.copy()
        random.shuffle(remaining_customers)

        for vehicle in self.vehicles:
            current_capacity = vehicle.capacity
            current_route = []

            while len(remaining_customers) > 0 and current_capacity >= remaining_customers[0].demand:
                current_customer = remaining_customers.pop(0)
                current_route.append(current_customer)
                current_capacity -= current_customer.demand

            vehicle.route = current_route

    def apply_2_opt(self, route):
        best_route = route.copy()
        best_cost = self.calculate_route_cost(route)

        for i in range(len(route) - 1):
            for j in range(i+1, len(route)):
                new_route = route[:i] + route[i:j+1][::-1] + route[j+1:]
                new_cost = self.calculate_route_cost(new_route)

                if new_cost < best_cost:
                    best_route = new_route
                    best_cost = new_cost

        return best_route

    def simulated_annealing(self, initial_solution, initial_temperature, cooling_rate, num_iterations):
        current_solution = initial_solution
        current_cost = self.calculate_total_cost()
        best_solution = current_solution.copy()
        best_cost = current_cost

        temperature = initial_temperature

        for _ in range(num_iterations):
            new_solution = []
            for vehicle in current_solution:
                new_route = self.apply_2_opt(vehicle.route)
                new_solution.append(Vehicle(vehicle.capacity))
                new_solution[-1].route = new_route

            new_cost = self.calculate_total_cost()

            if new_cost < current_cost:
                current_solution = new_solution
                current_cost = new_cost
                if new_cost < best_cost:
                    best_solution = new_solution
                    best_cost = new_cost
            else:
                probability = math.exp(-(new_cost - current_cost) / temperature)
                if random.random() < probability:
                    current_solution = new_solution
                    current_cost = new_cost

            temperature *= cooling_rate

        return best_solution, best_cost

# Example usage
depot = Depot(0, 0)
customers = [
    Customer(1, 1, 2),
    Customer(2, 2, 3),
    Customer(3, 3, 1),
    Customer(4, 4, 4),
    Customer(5, 5, 2)
]

vehicles = [
    Vehicle(6),
    Vehicle(5)
]

problem = Problem(depot, customers, vehicles)

initial_solution = problem.generate_initial_solution()
best_solution, best_cost = problem.simulated_annealing(initial_solution, initial_temperature=1000, cooling_rate=0.99, num_iterations=10000)

print("Best solution:")
for i, vehicle in enumerate(best_solution):
    print(f"Vehicle {i+1}: Depot -> ", end="")
    for customer in vehicle.route:
        print(f"Customer ({customer.x}, {customer.y}) -> ", end="")
    print("Depot")
print(f"Total cost: {best_cost}")
