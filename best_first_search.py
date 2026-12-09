import heapq
def best_first_search(graph, heuristic, start, goal):
    frontier = [(heuristic[start], start, [start])]

    visited = set()

    while(frontier):
        h,node,path = heapq.heappop(frontier)
        if(node == goal):
            return f"Greedy Path {'->'.join(path)}"

        if(node in visited):
            continue
        visited.add(node)


        for neighbour in graph.get(node,[]):
            new_h = heuristic[neighbour]
            new_path = path + [neighbour]

            heapq.heappush(frontier, (new_h, neighbour, new_path))

    return "No path found"


    graph = {
        'S' : ['A','B'],
        'A' : ['E','F'],
        'B' : ['E','F'],
        'E' : ['H'],
        'F' : ['J','G']
    }


    estimated_distance = {'S' : 13, 'A' : 12, 'B' : 4, 'C' : 7, 'D' : 3, 'E' : 8, 'F' : 2, 'H' : 4, 'I' : 9,'J':6, 'G' : 0}

    print(best_first_search(graph, estimated_distance, 'S','G'))