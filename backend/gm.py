import googlemaps
from datetime import datetime
import json
import pandas as pd
import ast

import networkx as nx
import matplotlib.pyplot as plt
from itertools import product, permutations
import math

log_df = pd.DataFrame(columns=["u_dest", "u_in",])
api_key = "AIzaSyAn7mQS3tRfditAyRrsrKtya2wgAlSLfrs"
home = (53.22805741305425, -4.130036161565304)

gmaps = googlemaps.Client(key=api_key)

input={'u_loc': ("53.22805741305425", "-4.130036161565304"), 'u_inputs': ("scuba diving", "karting"), 'dest': ('Paris', 'edinburgh')}

def get_activities(input):
    if input['dest']:
        loc = input['dest']
    else:
        loc = input['u_loc']

    if len(loc) == 0:
        raise ValueError("Destination cannot be empty!")
    if len(input["u_inputs"]) == 0:
        raise ValueError("Activities cannot be empty!")

    # destinations = dict()
    df = pd.DataFrame(columns=['dest', 'activity', 'name', 'coord', 'addr', 'rating', 'types', 'reviewers_num'])
    df_index = 0
    for dest in loc:
        dest = gmaps.geocode(dest)[0]['geometry']['location']
        dest = tuple(dest.values())
        # destinations[dest] = dict()
        for activity in input['u_inputs']:
            # destinations[dest][activity] = dict()
            search_results = gmaps.places(query=activity, location=dest)

            if search_results['status'] != "OK":
                raise LookupError(f"No results found for the {activity}")
            
            for result in search_results['results']:
                coord = (result.get('geometry', "None").get('location', "None").get('lat', 0)), result.get('geometry', "None").get('location', "None").get('lng', 0)
                addr = result.get('formatted_address', "None")
                name = result.get('name', "None")
                rating = result.get('rating', 0)
                types = result.get('types', [])
                usr_ratings = result.get('user_ratings_total', 0)
                df.loc[df_index] = (dest, activity, name, coord, addr, rating, types, usr_ratings)
                df_index += 1
                # activities = {'coord': coord, 'addr': addr, 'rate': rating, 'types': types, 'usr_ratings': usr_ratings}
                # destinations[dest][activity][name] = activities
    return df

# df = get_activities(input)
# df.to_csv('data.csv', index=False, index_label=False)

# direction = gmaps.directions(origin=list(destinations.keys())[0],destination=(48.8231241, 2.4129158))
#                             #  mode="driving", departure_time = datetime.now(), traffic_model="best_guess")
# print(direction[0]['legs'][0]['distance']['value'])
# print(direction[0]['legs'][0]['duration']['value'])
# print(direction[0]['legs'][0]['duration_in_traffic']['value'])
# print(direction)

def get_distances(df):
    distances = pd.DataFrame(columns=["city", "origin", "origin_act", "destination", "destination_act", "distance"])
    distances_index = 0
    # df = df.drop(columns = ['addr', 'rating', 'types', 'reviewers_num'])
    
    
    # for _, r1 in df.iterrows():
    #     for _, r2 in df.iterrows():
    #         if r1 != r2 and r1[0] == r2[0] and r1[1] != r2[1]:
    #                 direction = gmaps.directions(origin=r1[1])
    dests = [y for x, y in df.groupby('dest', as_index=False)]
    for dest in dests:
        dest.reset_index(inplace=True)
        activities = [y for x, y in dest.groupby('activity', as_index=False)]
        for i in range(len(activities)):
            if i + 1 < len(activities):
                l1 = list(activities[i]['coord'])
                l2 = list(activities[i+1]['coord'])
                l2.append(dest['dest'][0])
                if i == 0:
                    l1.append(dest['dest'][0])
                l1 = [ast.literal_eval(t) for t in l1]
                l2 = [ast.literal_eval(t) for t in l2]
                activities[i].reset_index(inplace=True)
                activities[i+1].reset_index(inplace=True)
                print(activities[i]['name'])
                for j in range(len(l1)):
                    for z in range(len(l2)):
                        direction = gmaps.directions(origin=l1[j], destination=l2[z])
                        # The origin name
                        if z == len(l2) -1:
                            z_name = "origin"
                            z_activity = "origin"
                        elif z != len(l2) -1 :
                            z_name = activities[i + 1]['name'][z]
                            z_activity = activities[i + 1]['activity'][0]
                        # The destination name
                        if j == len(l1) -1:
                            j_name = "origin"
                            j_activity = "origin"
                        elif j != len(l1) -1:
                            j_name = activities[i]['name'][j]
                            j_activity = activities[i]['activity'][0]
                        # The last coordination of each activity belongs to the city value (dest). Therefore, we use the name "origin" to avoid KeyError.
                        
                        

                        # distances.loc[distances_index] = (dest['dest'][0], activities[i]['name'][j], activities[i]['activity'][0], activities[i + 1]['name'][z],
                        #   activities[i + 1]['activity'][0],  direction[0]['legs'][0]['distance']['value'])
                        distances.loc[distances_index] = (dest['dest'][0], j_name, j_activity , z_name,
                          z_activity,  direction[0]['legs'][0]['distance']['value'])
                        distances_index += 1
    distances.to_csv('distances.csv', index=False, index_label=False)
            


        # direction = gmaps.direction(origin=activities[0]['coord'])
    # for a in activities:
    #     print(a)
    # dests =[]
    # for i in range(len(df['dest'].unique())):
    #     dests.append(df[df.dest == df['dest'].unique()[i]])
    # activities = []
    # for dest in dests:
    #     for i in range(len(df['activity'].unique())):
    #         activities.append(dest[dest.activity == dest['activity'].unique()[i]])
    
    
                
    



    



results = dict()
def best_route(data, distances):
    # data = data.drop(columns=["addr", "rating", "types", "reviewers_num"])

    places = []
    dests = [y for x, y in data.groupby('dest', as_index=False)]
    for dest in dests:
        dest.reset_index(inplace=True)
        names = list(dest['name'])
        act = list(dest['activity'])
        places = [('origin', 'origin', ast.literal_eval(dest['dest'][0]))]
        
        coord = list(dest['coord'])
        coord = [ast.literal_eval(co) for co in coord]
        for (name, act, coord) in zip(names, act, coord):
            places.append((name, act, coord),)

        
        # Build a directed weighted graph
        # Choose starting node
        start_place = places[0]  # change this to your start
        start_node = f"{start_place[0]} ({start_place[1]})"
        G = nx.DiGraph()
        for place in places:
            node_name = f"{place[0]} ({place[1]})"
            G.add_node(node_name, data=place)
 
# # Add edges with Euclidean distance
# for p1 in places:
#     for p2 in places:
#         if p1 != p2 and p1[1] != p2[1]:
#             n1 = f"{p1[0]} ({p1[1]})"
#             n2 = f"{p2[0]} ({p2[1]})"
#             dist = math.sqrt((p1[2]-p2[2])**2 + (p1[3]-p2[3])**2)
#             G.add_edge(n1, n2, weight=dist)
        dists = []
        dist_vals = list(distances['distance'])
        orig_name = list(distances["origin"])
        orig_act = list(distances["origin_act"])
        dest_name = list(distances["destination"])
        dest_act = list(distances["destination_act"])
        for (orig_name, orig_act, dest_name, dest_act, dist_vals) in zip(orig_name, orig_act, dest_name, dest_act, dist_vals):
            dists.append((orig_name, orig_act, dest_name, dest_act, dist_vals),)
        for d in dists:
            n1 = f"{d[0]} ({d[1]})"
            n2 = f"{d[2]} ({d[3]})"
            G.add_edge(n1, n2, weight=d[4])
            G.add_edge(n2, n1, weight=d[4])

        # Group nodes by type
        type_to_nodes = {}
        for place in places:
            type_to_nodes.setdefault(place[1], []).append(place)
 
        
 
        # Find shortest path visiting exactly one node per type
        types = list(type_to_nodes.keys())
        best_path = None
        best_dist = math.inf
 
        # Generate all combinations: pick one node per type
        for combo in product(*[type_to_nodes[t] for t in types]):
            # must include start node
            combo_nodes = [f"{p[0]} ({p[1]})" for p in combo]
            if start_node not in combo_nodes:
                continue
    
            # Try all permutations of the chosen nodes
            for perm in permutations(combo_nodes):
                if perm[0] != start_node:
                    continue
        
                # Compute total distance along edges
                total_dist = 0
                for i in range(len(perm)-1):
                    total_dist += G[perm[i]][perm[i+1]]['weight']
                total_dist += G[perm[-1]][start_node]['weight']  # return to start
                
                if total_dist < best_dist:
                    best_dist = total_dist
                    best_path = perm
        
        latlong = ast.literal_eval((dest['dest'][0]))
        location = gmaps.reverse_geocode(latlong)
        l = location[0]['address_components'][2]['long_name']
        # print(data["name"] == best_path[1])
        results[l] = {"best": best_path, "distance": best_dist}
        # print("Place:", dest['dest'][0])
        # print("Best path:", best_path)
        # print("Total distance:", best_dist)
 
        # Draw graph with path highlighted
        # pos = nx.spring_layout(G)
        # nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=2000, font_size=8)
        
        # # Draw edges with distance labels
        # edge_labels = nx.get_edge_attributes(G, 'weight')
        # nx.draw_networkx_edge_labels(G, pos, edge_labels={k: f"{v:.2f}" for k,v in edge_labels.items()})
        
        # # Highlight best path in red
        # if best_path:
        #     path_edges = [(best_path[i], best_path[i+1]) for i in range(len(best_path)-1)]
        #     path_edges.append((best_path[-1], best_path[0]))  # return to start
        #     nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=2)
        
        # plt.savefig("shortest_path_graph.png", dpi=300)
        # plt.show()
 
data=pd.read_csv("data.csv", index_col=False)
distances = pd.read_csv("distances.csv", index_col=False)
best_route(data, distances)
print(results)