import random
import math

class Depot:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Customer:
    def __init__(self, x, y, demand, cost):
        self.x = x
        self.y = y
        self.demand = demand
        self.cost = cost

class Route:
    def __init__(self, depot):
        self.depot = depot
        self.customers = []
        self.cost = 0.0

    def calculate_cost(self):
        self.cost = 0.0
        if len(self.customers) > 0:
            self.cost += math.sqrt((self.depot.x - self.customers[0].x)**2 + (self.depot.y - self.customers[0].y)**2)
            for i in range(len(self.customers) - 1):
                self.cost += math.sqrt((self.customers[i].x - self.customers[i+1].x)**2 + (self.customers[i].y - self.customers[i+1].y)**2)
            self.cost += math.sqrt((self.depot.x - self.customers[-1].x)**2 + (self.depot.y - self.customers[-1].y)**2)

class Problem:
    def __init__(self, depot, customers):
        self.depot = depot
        self.customers = customers

    def calculate_total_cost(self):
        total_cost = 0.0
        for customer in self.customers:
            total_cost += customer.cost
        return total_cost

    def generate_initial_solution(self):
        remaining_customers = self.customers.copy()
        initial_solution = []

        while len(remaining_customers) > 0:
            current_route = Route(self.depot)
            nearest_customer = min(remaining_customers, key=lambda c: math.sqrt((current_route.depot.x - c.x)**2 + (current_route.depot.y - c.y)**2))
            current_route.customers.append(nearest_customer)
            current_route.calculate_cost()
            remaining_customers.remove(nearest_customer)
            initial_solution.append(current_route)

        return initial_solution

    def apply_2_opt(self, solution):
        best_solution = solution.copy()
        best_cost = self.calculate_total_cost()

        for i in range(len(solution)):
            for j in range(i+1, len(solution)):
                new_solution = solution.copy()
                new_solution[i].customers, new_solution[j].customers = new_solution[j].customers, new_solution[i].customers
                new_solution[i].calculate_cost()
                new_solution[j].calculate_cost()
                new_cost = self.calculate_total_cost()

                if new_cost < best_cost:
                    best_solution = new_solution
                    best_cost = new_cost

        return best_solution

    def simulated_annealing(self, initial_solution, initial_temperature, cooling_rate, num_iterations):
        current_solution = initial_solution
        current_cost = self.calculate_total_cost()
        best_solution = current_solution.copy()
        best_cost = current_cost

        temperature = initial_temperature

        for _ in range(num_iterations):
            new_solution = self.apply_2_opt(current_solution)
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
    Customer(1, 1, 2, 1),
    Customer(2, 2, 3, 1),
    Customer(3, 3, 1, 1),
    Customer(4, 4, 4, 1),
    Customer(5, 5, 2, 1)
]

problem = Problem(depot, customers)

initial_solution = problem.generate_initial_solution()
best_solution, best_cost = problem.simulated_annealing(initial_solution, initial_temperature=1000, cooling_rate=0.99, num_iterations=10000)

print("Best solution:")
for i, route in enumerate(best_solution):
    print(f"Route {i+1}: Depot -> ", end="")
    for customer in route.customers:
        print(f"Customer ({customer.x}, {customer.y}) -> ", end="")
    print("Depot")
print(f"Total cost: {best_cost}")
