import random
import math
import copy
from dist_mat import *
from clients_demand import *
from helpers import *
import time

# Define the problem parameters (Global params)
num_clients = 30
num_vehicles = 5
depot_index = 0
num_compartments = 4
num_products = 2
vehicle_capacity = [100, 150, 200, 120, 180]
Phi = 2/6 # Chargement mean time in hours
Mu = 4/6 # Delivering mean time in hours
R = 8 # Max working hours for a driver (vehicle)


# Tours matrix
tours = [[]]
trips_count = 3

# Affectation variable X, trip t, vehicle k, client i,j
X = [[] for _ in range(trips_count)]

# Initializing X
for t in range(trips_count):
    X[t] = [[] for _ in range(num_vehicles)]
    for k in range(num_vehicles):
        X[t][k] = [[] for _ in range(num_clients)]
        for i in range(num_clients):
            #X[t][k][i] = [0 for _ in range(num_clients)]
            X[t][k][i] = [random.randint(0, 1) for _ in range(num_clients)]


# Variable of affecting product p to client i by vehicle k in trip t
# Indexes order: t, k, i, p
Y = [[] for _ in range(trips_count)]
for t in range(trips_count):
    Y[t] = [[] for _ in range(num_vehicles)]
    for k in range(num_vehicles):
        Y[t][k] = [[] for _ in range(num_clients)]
        for i in range(num_clients):
            #Y[t][k][i] = [0 for _ in range(num_products)]
            Y[t][k][i] = [random.randint(0, 30) for _ in range(num_products)]


# Delivered quantity of product p for client i by the vehicle k in trip t
# Order of indices: i, t, p, k
Q = [[] for _ in range(num_clients)]

# Initializing Q matrix
for i in range(num_clients):
    Q[i] = [[] for _ in range(trips_count)]
    for t in range(trips_count):
        Q[i][t] = [[] for _ in range(num_products)]

        for p in range(num_products):
            Q[i][t][p] = [0 for _ in range(num_vehicles)]

# Initializing Z matrix, indexes: k, q, p
Z = [[] for _ in range(num_vehicles)]
for k in range(num_vehicles):
    Z[k] = [[] for _ in range(num_compartments)]
    for q in range(num_compartments):
        Z[k][q] = [0 for _ in range(num_products)]


# Calculate tour time matrix T(i,j)
T = [[] for _ in range(num_clients)]
for i in range(num_clients):
    T[i] = [0 for _ in range(num_clients)]
    for j in range(num_clients):
        T[i][j] = (dist_matrix[i][j] * 1.5) / 60  # Calculate in hours unit


# cost martrix (3D array which contains: k:index for vehicle, i:index for client from, j:index for client to)

cost_matrix = [[] for _ in range(num_vehicles)]
for k in range(num_vehicles):
    cost_matrix[k] = [[0 for _ in range(num_clients)] for _ in range(num_clients)]



# Calculate the cost matrix
def calculate_cost_matrix():
    for k in range(num_vehicles):

        for i in range(num_clients):
            for j in range(num_clients):
                if k in range(0, 3): # Naftal vehicles
                    cost_matrix[k][i][j] = dist_matrix[i][j] * vehicle_capacity[k] * 2 #2 Da
                if k in range(3, 5): # Private vehicles
                    cost_matrix[k][i][j] = dist_matrix[i][j] * vehicle_capacity[k] * 3.40 #3.4 Da


calculate_cost_matrix()

# Constraint 2
def check_vehicle_capacity(k):
    cap = 0
    for i in range(num_clients):
        for t in range(trips_count):
            for p in range(num_products):
                cap = cap + Q[i][t][p][k]

    if cap <= vehicle_capacity[k]:
        return True
    return False

# Constraint 3
def check_compartment(k):
    z_val = 0
    for q in range(num_compartments):
        for p in range(num_products):
            z_val = z_val + Z[k][q][p]
    if z_val <= 1 :
        return True
    return False

# Constraint 4
def check_const4(i, j, k, t):
    x_val = X[t][k][i][j] + X[t][k][j][i]

    if x_val <= 1:
        return True
    return False

# Check constraint 5
def check_const5(k, t):
    x_val1 = 0
    x_val2 = 0

    for i in range(num_clients):
        x_val1 = x_val1 + X[t][k][i][0]
    for j in range(num_clients):
        x_val2 = x_val2 + X[t][k][0][j]

    if x_val1 == x_val2:
        return True
    return False

# Check constraint (6)
def check_const6(k, p):
    z_val = 0
    y_val = 0

    for q in range(num_compartments):
        for p in range(num_products):
            z_val = z_val + Z[k][q][p]

    #for t in range(trips_count):
        #for k in range(num_vehicles):

def check_time_constraint(k):
    t_val1 = 0
    t_val2 = 0
    for t in range(trips_count):
        for j in range(num_clients):
            t_val1 = t_val1 + ((T[0][j] + Phi) * X[t][k][0][j])

            for i in range(num_clients):
                t_val2 = t_val2 + ((T[i][j] + Mu) * X[t][k][i][j])

    if t_val1 + t_val2 <= R:
        return True
    return False


def calculate_fitness():
    total_cost = 0
    for t in range(trips_count):
        for k in range(num_vehicles):
            for i in range(num_clients):
                for j in range(num_clients):
                    total_cost = total_cost + cost_matrix[k][i][j] * X[t][k][i][j]
    return total_cost


def check_constraints(i, j, k, t):
    # Check vehicle capacity
    if check_vehicle_capacity(k) and check_const4(i, j, k, t) and check_const5(k, t):
            #and check_const6(k, p) and check_time_constraint(k) and check_compartment(k):
        return True
    return False


# Generation initial solution by using the nearest neighborhood algorithme
def construct_initial_solution():
    rest_demands = client_demands
    tours = [[] for _ in range(trips_count)]

    #best_distance = calculate_tour_distance(tour)

    num_trips = 0
    #print('is rest: ', is_null(rest_demands))
    while not is_null(rest_demands):

        #if num_trips == trips_count:
            #trips_count = trips_count + 1

        list_choosen_vehicles = []  # memory for choosen vehicles to diversify solutions
        rest_vehicles = range(num_vehicles)
        current_vehicle = random.choice(rest_vehicles)
        current_vehicle = 0
        #print('current_vehicle is: ', current_vehicle)

        for t in range(trips_count):
            unvisited_clients = list(range(0, num_clients))
            tours[t] = [[] for _ in range(num_vehicles)]
            current_capacity = vehicle_capacity
            current_client = 0  # depot index
            current_index = 0
            #current_vehicle = random.choice(rest_vehicles)  # Choose vehicle randomly, we want latterly to do it:
            # Private vehicle if distance is small (small 60% than other distances)
            #print('current is: ', rest_vehicles)
            rest_demands = [0] * num_clients
            min_dist = 10000000000000  # assigning a large number to distance minimum

            while not is_null(current_capacity) and (current_capacity[current_vehicle] < min(rest_demands)):

                for j in range(num_clients):
                    if j != current_client and rest_demands[j] <= current_capacity[current_vehicle]:
                        min_dist = min(dist_matrix[current_client][j], min_dist)
                        if dist_matrix[current_client][j] < min_dist:
                            min_dist = dist_matrix[current_client][j]
                            tours[t][current_vehicle].append(current_client)

                            rest_demands[j] = rest_demands[j] - current_capacity[current_vehicle]
                            current_capacity[current_vehicle] = current_capacity[current_vehicle] - rest_demands[j]

                            current_client = j

                            if min(rest_demands):
                                rest_vehicles.remove(current_vehicle)
                                current_vehicle = random.choice(rest_vehicles)
                                break

                            X[t][current_vehicle][current_client][j] = 1

                current_index = current_index + 1
    return tours

#sols = construct_initial_solution()
#print(sols)


def check_all():
    for i in range(num_clients):
        for j in range(num_clients):
            for k in range(num_vehicles):
                for t in range(trips_count):
                    if not check_constraints(1, 1, 0, 1):
                        return False
    return True

# X, Y, Z

print('res is: ', check_all())

print(time.process_time())
