# nuruomino.py: Template para implementação do projeto de Inteligência Artificial 2024/2025.
# Devem alterar as classes e funções neste ficheiro de acordo com as instruções do enunciado.
# Além das funções e classes sugeridas, podem acrescentar outras que considerem pertinentes.

# Grupo 17:
# 109989 Pedro Aldeia
# 109245 José Araújo

from search import (
    Problem,
    Node,
    astar_search,
    breadth_first_tree_search,
    depth_first_tree_search,
    depth_first_graph_search,
    greedy_search,
    recursive_best_first_search,
)
import time

from collections import deque
from sys import stdin
import copy


base_shapes = {
    "L1": [(0,0), (1,0), (2,0), (2,1)],
    "L2": [(0,0), (1,0), (2,0), (2,-1)],
    "L3": [(0,0), (0,1), (1,0), (2,0)],
    "L4": [(0,0), (0,1), (1,1), (2,1)],
    "L5": [(0,0), (0,1), (0,2), (1,0)],
    "L6": [(0,0), (1,0), (1,1), (1,2)],
    "L7": [(0,0), (-1,2), (0,1), (0,2)],
    "L8": [(0,0), (0,1), (0,2), (1,2)],
    "I1": [(0,0), (0,1), (0,2), (0,3)],
    "I2": [(0,0), (1,0), (2,0), (3,0)],
    "T1": [(0,0), (0,1), (0,2), (1,1)],
    "T2": [(0,0), (1,-1), (1,0), (2,0)],
    "T3": [(0,1), (1,0), (1,1), (1,2)],
    "T4": [(0,0), (1,0), (1,1), (2,0)],
    "S1": [(0,0), (0,1), (1,-1), (1,0)],
    "S2": [(0,0), (1,0), (1,1), (2,1)],
    "S3": [(0,0), (0,1), (1,1), (1,2)],
    "S4": [(0,0), (-1,1), (0,1), (1,0)]
}

def remove_edge(graph: dict[int, set['Region']], region_num_a: int, region_obj_b: 'Region'):
    if region_num_a in graph:
        graph[region_num_a].discard(region_obj_b)

    region_num_b = region_obj_b.get_number()
    if region_num_b in graph:
        region_obj_a_in_b_set = None
        for r_obj in graph[region_num_b]:
            if r_obj.get_number() == region_num_a:
                region_obj_a_in_b_set = r_obj
                break
        if region_obj_a_in_b_set:
            graph[region_num_b].discard(region_obj_a_in_b_set)

# def is_fully_connected(graph: dict[int, set[int]]) -> bool:
#     if not graph:
#         return True
#     visited = set()
#     queue = deque()
#     start_node = next(iter(graph))
#     queue.append(start_node)
#     visited.add(start_node)

#     while queue:
#         node = queue.popleft()
#         for neighbor in graph[node]:
#             if neighbor not in visited:
#                 visited.add(neighbor)
#                 queue.append(neighbor)

#     return len(visited) == len(graph)

from collections import deque

def is_fully_connected(graph: dict[int, set['Region']]) -> bool:
    if not graph:
        return True
    active_graph = {}
    for node_num, neighbor_region_objects in graph.items():
        if neighbor_region_objects: # Only include if there are actual connections
            active_graph[node_num] = {r_obj.get_number() for r_obj in neighbor_region_objects}
    
    if not active_graph:
        return True
    visited = set()
    queue = deque()
    start_node = next(iter(active_graph))
    queue.append(start_node)
    visited.add(start_node)
    while queue:
        node = queue.popleft()
        for neighbor_num in active_graph.get(node, set()):
            if neighbor_num not in visited:
                visited.add(neighbor_num)
                queue.append(neighbor_num)

    return len(visited) == len(active_graph)

class NuruominoState:
    state_id = 0

    def __init__(self, board, parent_state):
        self.board = board
        self.id = NuruominoState.state_id
        self.parent_id = parent_state
        self.occupied_regions = 0
        NuruominoState.state_id += 1

    def __lt__(self, other):
        """ Este método é utilizado em caso de empate na gestão da lista
        de abertos nas procuras informadas. """
        return self.id < other.id
    
class Action:
    def __init__(self, shape:str, x:int, y:int):
        self.shape = shape
        self.x = x
        self.y = y
    
    def print(self):
        print(f"(Action; shape: {self.shape}; x: {self.x}; y: {self.y};)")


class Region:
    """ Representação de uma área num Tabuleiro Nuruomino. """

    def __init__(self, cells, region_number):
        self.cells = cells
        self.number = region_number
        self.possible_shapes = []
        self.possible_actions = []

    def get_cells(self):
        return self.cells
    
    def get_number(self):
        return self.number
    
    def add_possible_action(self, action):
        self.possible_actions.append(action)
        return
    
    def finalize_actions(self):
        """Call this after adding all actions to sort them by proximity to origin"""
        self.possible_actions.sort(key=lambda action: abs(action.x) + abs(action.y))
    
    def add_possible_shape(self, shape: str):
        self.possible_shapes.append(shape)
        return

    def get_possible_shapes(self):
        return self.possible_shapes

    def get_possible_actions(self):
        return self.possible_actions

    def print(self):
        print("(", self.number, ", ", self.cells, ", possible_shapes: ", self.possible_shapes, ")")
        return
    

class Board:
    """Representação interna de um tabuleiro do Puzzle Nuruomino."""


    def __init__(self, board, region_list:list, occupied_list:list, reorganized_region_list:list, placed_shapes:dict, adjacent_regions_cache:dict):
        self.board = board
        self.region_list = region_list
        self.dimension = len(board)
        self.occupied_list = occupied_list 
        self.reorganized_region_list = reorganized_region_list
        self.placed_shapes = placed_shapes
        self.adjacent_regions_cache = adjacent_regions_cache

    def get_board(self) -> list:
        return self.board
    
    def get_region(self, region_num:int) -> Region:
        return self.region_list[region_num-1]
    
    def get_occupied_list(self) -> list:
        return self.occupied_list
    
    def get_region_list(self) -> list:
        return self.region_list
    
    def get_adjacent_regions(self) -> list:
        return self.adjacent_regions_cache
    
    def get_reorganized_region_list(self) -> list:
        return self.reorganized_region_list
    
    def get_placed_shapes(self) -> dict:
        return self.placed_shapes
    
    def get_region_by_cell(self, x, y):
        tyle = self.get_cell_tyle(x, y)
        if isinstance(tyle, int):
            return self.get_region(tyle)
        for region in self.get_region_list():
            if (x,y) in region.get_cells():
                return region
        return None
    
    def get_region_number_by_cell(self, x, y):
        return self.get_cell_tyle(x, y)
        if isinstance(tyle, int):
            return tyle
        for region in self.get_region_list():
            if (x,y) in region.get_cells():
                return region.get_number()
        return None
    
    def get_shape_from_region(self, region_num):
        return self.get_placed_shapes().get(region_num)
    
    def get_shape(self, shape_name):
        return base_shapes[shape_name]
    
    def get_cell_tyle(self, x:int, y:int):
        return self.board[y][x]
    
    def place_tyle(self, tyle, x:int, y:int):
        self.board[y][x] = tyle
        return
    
    def occupy_region(self, region_num):
        self.get_occupied_list()[region_num-1] = True
        return
    
    def is_region_occupied(self, region_num):
        return self.get_occupied_list()[region_num-1]
    
    def get_dimension(self):
        return self.dimension
    

    def adjacent_regions(self, region_number:int) -> list:
        """Devolve uma lista das regiões que fazem fronteira com a região enviada no argumento."""
        region_positions = self.get_region(region_number).get_cells()
        result = []
        for x,y in region_positions:
            adj_values = self.adjacent_values(x, y)
            for i in adj_values:
                if isinstance(i, int):
                    region_obj = self.get_region(i)
                    if region_obj not in result and region_obj.get_number() != region_number:
                        result.append(region_obj)
        return result
        
    def adjacent_positions(self, row:int, col:int) -> list:
        """Devolve as posições adjacentes à região, em todas as direções, excluindo diagonais."""
        result = []
        size = self.dimension 
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row, new_col = row + dx, col + dy
            if 0 <= new_row < size and 0 <= new_col < size:
                result.append((new_row, new_col))
        return result

    def adjacent_values(self, row:int, col:int) -> list:
        """Devolve os valores das celulas adjacentes à região, em todas as direções, excluindo diagonais."""
        adj_positions = self.adjacent_positions(row, col)
        result = []
        for x,y in adj_positions:
            if self.board[y][x]:
                result.append(self.board[y][x])
        return result
    
    def area_adjacent_cells(self, cells):
        set_of_cells = set(cells)
        for x,y in cells:
            for adjacent_cell in self.adjacent_positions(x, y):
                set_of_cells.add(adjacent_cell)
        for cell in cells:
            set_of_cells.remove(cell)
        return list(set_of_cells)
    
    def area_adjacent_values(self, cells):
        set_of_values = set()
        adjacent_cells = self.area_adjacent_cells(cells)
        for cell in adjacent_cells:
            set_of_values.add(self.get_cell_tyle(cell[0], cell[1]))
        set_of_values.discard(self.get_cell_tyle(cells[0][0],cells[0][1]))
        return list(set_of_values)
    
    def shape_adjacent_values(self, shape, x, y) -> list:
        cells = []

        for (sx,sy) in base_shapes[shape]:
            cells.append((sx+x, sy+y))

        return self.area_adjacent_values(cells)

    
    def getValue(self, row:int, col:int) -> int:
        """Devolve o valor da célula na posição (row, col)."""
        return self.board[row][col]
    
    def placeShape(self, shape: str, x: int, y: int):
        """
        Coloca a forma especificada no tabuleiro a partir da posição (start_x, start_y).
        O valor usado será shape[:-1], por exemplo, 'L1' → 'L'.

        Retorna True se a colocação foi bem-sucedida, ou False se falhar (fora dos limites ou sobreposição).
        """
        coords = [(x + dx, y + dy) for dx, dy in base_shapes[shape]]
        region = self.get_region_by_cell(coords[0][0], coords[0][1])
        value = shape[0]
        number = region.get_number()
        for x, y in coords:
            self.board[y][x] = value
        self.placed_shapes[number] = (shape, x, y)
        self.occupy_region(number)
        return True
    
    def _region_distance_to_origin(region):
        """Calculate the minimum Manhattan distance from any cell in the region to (0,0)"""
        min_distance = float('inf')
        for x, y in region.get_cells():
            manhattan_distance = abs(x) + abs(y)
            min_distance = min(min_distance, manhattan_distance)
        return min_distance
    
    def is_isolated_shape_in_region(self, region_num):
        if not self.is_region_occupied(region_num):
            return False
        shape_and_position = self.get_shape_from_region(region_num)
        for value in self.shape_adjacent_values(shape_and_position[0], shape_and_position[1], shape_and_position[2]):
            if isinstance(value, str) and value != "X":
                return False
            if isinstance(value, int) and not self.is_region_occupied(value):
                return False
        return True
        
    
    def test_connected(self):
        """Verifica se todas as células com peças ('L', 'I', 'T', 'S') estão conectadas entre si."""
        first_pos = None
        total_pieces_on_board = 0

        for r in range(self.dimension):
            for c in range(self.dimension):
                if not isinstance(self.board[r][c], int):
                    if first_pos is None:
                        first_pos = (r, c)
                    total_pieces_on_board += 1

        if first_pos is None:
            return False
        visited = set()
        stack = [first_pos]
        count_pieces = 0

        while stack:
            r, c = stack.pop()
            if (r, c) in visited:
                continue
            visited.add((r, c))
            count_pieces += 1
            for nr, nc in self.adjacent_positions(r, c):
                if (nr, nc) not in visited and not isinstance(self.board[nr][nc], int):
                    stack.append((nr, nc))

        return count_pieces == total_pieces_on_board

    @staticmethod
    def parse_instance():
        """Lê o test do standard input (stdin) que é passado como argumento
        e retorna uma instância da classe Board.

        Por exemplo:
            $ python3 pipe.py < test-01.txt

            > line = stdin.readline().split()
        """
        line = stdin.readline().split()
        board_size = len(line)
        region_cell_lists = []
        region_list = []
        board = []
        for row in range(board_size):
            board.append([])
            for col in range(board_size):
                col_int = int(line[col])
                board[row].append(col_int)
                while len(region_cell_lists) < col_int:
                    region_cell_lists.append([])
                region_cell_lists[col_int - 1].append((col, row))
            line = stdin.readline().split()

        i = 1
        for cells_by_region in region_cell_lists:
            region_list.append(Region(cells_by_region, i))
            i += 1
            
        occupied_list = [False] * len(region_list)
        #reorganized_region_list = [region for region in sorted(region_list, key=lambda r: len(r.get_cells()))]
        
        reorganized_region_indexes = sorted(range(len(region_list)), key=lambda i: Board._region_distance_to_origin(region_list[i]))
        
        temp_board_for_calc = Board(board, region_list, [], [], {}, [])
        pre_calculated_adjacent_regions = {}
        for region_obj in region_list:
            region_num = region_obj.get_number()
            pre_calculated_adjacent_regions[region_num] = temp_board_for_calc.adjacent_regions(region_num)

        b = Board(board, region_list, occupied_list, [region_list[i] for i in reorganized_region_indexes], dict(), pre_calculated_adjacent_regions)
        temp_nuruomino_problem = Nuruomino(NuruominoState(b, -1))
        actions = 0
        for region in region_list:
            current_region_cells = region.get_cells()
            working_shapes = []
            broke = False
            for cell_x, cell_y in current_region_cells:
                for shape_name in base_shapes.keys():
                    if temp_nuruomino_problem.testPlaceShape(shape_name, cell_x, cell_y, b):
                        if len(current_region_cells) == 4:
                            b.placeShape(shape_name, cell_x, cell_y)
                            broke = True
                            break
                        region.add_possible_shape(shape_name)
                        region.add_possible_action(Action(shape_name, cell_x, cell_y))
                        actions += 1
                        working_shapes.append([shape_name, cell_x, cell_y])
                if broke:
                    break
            if len(working_shapes) == 1:
                b.placeShape(working_shapes[0][0], working_shapes[0][1], working_shapes[0][2])
            else:
                region.finalize_actions()
        return b
    
    def print(self):
        for region in self.get_region_list():
            region.print()
        return

    def prettyPrint(self):
        """Imprime o tabuleiro de forma legível."""
        # for i, row in enumerate(self.board):
        #     line = "\t".join(str(cell) if cell else "." for cell in row)
        #     if i < len(self.board) - 1:
        #         print(line)
        #     else:
        #         print(line, end="")
        # print("NEW BOARD:")
        for i, row in enumerate(self.board):
            line = "\t".join(str(cell) if cell is not None else 'I' for cell in row)
            if i < len(self.board) - 1:  # Not the last row
                print(line)
            else:  # Last row
                print(line, end='')
    

class Nuruomino(Problem):
    def __init__(self, state:NuruominoState):
        """O construtor especifica o estado inicial."""
        self.state = state
        super().__init__(NuruominoState(state.board, 0))
        pass 

    def testPlaceShape(self, shape: str, x: int, y: int, board: Board) -> bool:
        """ Verifica se é possível meter uma peça no local """
        board_size = board.dimension
        shape_coordinates = base_shapes[shape]
        
        potential_coords = []
        for dx, dy in shape_coordinates:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < board_size and 0 <= ny < board_size):
                return False
            potential_coords.append((nx, ny))

        #ref_cell_type = board.get_region_number_by_cell(x, y)
        ref_cell_type = board.get_cell_tyle(potential_coords[0][0], potential_coords[0][1])
        if not isinstance(ref_cell_type, int):
            return False
        if self.state.board.is_region_occupied(self.state.board.get_region(ref_cell_type).number):
            return False

        for pc_x, pc_y in potential_coords:
            current_cell_value = board.get_cell_tyle(pc_x, pc_y)
            # Garante que a peça pertence à mesma região
            if current_cell_value != ref_cell_type:
                return False
        if self.check_2x2(potential_coords, board):
            return False
        if not self.check_no_touch_same_type(shape, potential_coords, board):
            return False
        return True
    
    def test_action(self, state, action):
        potential_coords = []
        for dx, dy in base_shapes[action.shape]:
            nx, ny = action.x + dx, action.y + dy
            potential_coords.append((nx, ny))

        board = state.board

        ref_cell_type = board.get_cell_tyle(potential_coords[0][0], potential_coords[0][1])
        if not isinstance(ref_cell_type, int):
            return False
        if self.state.board.is_region_occupied(self.state.board.get_region(ref_cell_type).number):
            return False

        if self.check_2x2(potential_coords, board):
            return False
        if not self.check_no_touch_same_type(action.shape, potential_coords, board):
            return False
        return True


    def check_2x2(self, coords, boardObj) -> bool:
        board = boardObj.board
        board_len = boardObj.dimension

        def is_invalid_square(x, y):
            positions = [(x, y), (x+1, y), (x, y+1), (x+1, y+1)]
            if any(px < 0 or py < 0 or px >= board_len or py >= board_len for px, py in positions):
                return False 
            count = 0
            for px, py in positions:
                if (px, py) in coords or isinstance(board[py][px], str):
                    count += 1
                else:
                    return False
            return count == 4
        for x_coord, y_coord in coords:
            for dx, dy in [(0, 0), (-1, 0), (0, -1), (-1, -1)]:
                if is_invalid_square(x_coord + dx, y_coord + dy):
                    return True 
        return False

    def check_no_touch_same_type(self, shape_name: str, new_coords: list, board) -> bool:
        shape_type = shape_name[0]
        neighbors = set(new_coords)
        for x, y in new_coords:
            for nx, ny in board.adjacent_positions(x, y):
                if (nx, ny) not in neighbors:
                    adjacent_cell_value = board.get_cell_tyle(nx, ny)
                    if isinstance(adjacent_cell_value, str) and adjacent_cell_value == shape_type:
                        return False
        return True


    def actions(self, state: NuruominoState):
        actions = []
        sorted_unoccupied_regions = [
            region for region in state.board.get_reorganized_region_list()
            if not state.board.is_region_occupied(region.number)
        ]

        if not sorted_unoccupied_regions:
            return []

        current_region_to_fill = sorted_unoccupied_regions[0]
        region_num_to_fill = current_region_to_fill.get_number()

        for action in current_region_to_fill.get_possible_actions():
            if self.test_action(state, action):
                # 1. Start with the full pre-calculated adjacent regions.
                # This graph has int keys and sets of Region objects.
                # We need to make a deep copy to ensure changes don't affect the original cache.
                temp_adj_regions_graph = {k: set(v) for k, v in state.board.get_adjacent_regions().items()}

                # 2. Simulate the effect of placing the shape:
                # The region 'current_region_to_fill' will become occupied.
                # So, it should be removed from the graph of *available* regions.
                # Also, its connections to other regions (especially those that are *not* the shape's actual adjacent values)
                # need to be severed.

                # Get the actual region numbers the shape will touch.
                # These are the neighbors that *will* remain connected if the shape were placed.
                novas_adjacencias_values = state.board.shape_adjacent_values(action.shape, action.x, action.y)
                
                # Create a set of Region objects corresponding to novas_adjacencias_values
                # We need to look up the actual Region objects from their numbers.
                novas_adjacencias_regions = set()
                for val in novas_adjacencias_values:
                    if isinstance(val, int): # Ensure it's a region number, not 'L', 'I', etc.
                        novas_adjacencias_regions.add(state.board.get_region(val))

                # Now, modify temp_adj_regions_graph to reflect the new state:
                # First, remove all connections from the region being filled.
                # Iterate over a copy of the set to avoid RuntimeError: Set changed size during iteration
                neighbors_of_current = list(temp_adj_regions_graph.get(region_num_to_fill, set()))
                for neighbor_obj in neighbors_of_current:
                    # An edge between region_num_to_fill and neighbor_obj
                    # should only remain if neighbor_obj is one of the `novas_adjacencias_regions`
                    if neighbor_obj not in novas_adjacencias_regions:
                         remove_edge(temp_adj_regions_graph, region_num_to_fill, neighbor_obj)

                # Now, construct the graph that 'is_fully_connected' *should* analyze:
                # It should only contain regions that are currently *unoccupied*
                # (excluding the one we just simulated occupying).
                graph_for_connectivity_check = {}
                for r_num, adj_objs in temp_adj_regions_graph.items():
                    if r_num == region_num_to_fill or state.board.is_region_occupied(r_num):
                        continue # Skip the currently occupied region and any already occupied regions

                    # Only include connections to other unoccupied regions
                    filtered_adj_objs = set()
                    for adj_obj in adj_objs:
                        if not state.board.is_region_occupied(adj_obj.get_number()) and adj_obj.get_number() != region_num_to_fill:
                            filtered_adj_objs.add(adj_obj)
                    
                    if filtered_adj_objs: # Only add if there are valid unoccupied neighbors
                        graph_for_connectivity_check[r_num] = filtered_adj_objs

                # Now, call is_fully_connected with this specifically prepared graph
                if is_fully_connected(graph_for_connectivity_check):
                    actions.append(action)
                
        return actions
        

    def result(self, state: NuruominoState, action:Action):
        """Retorna o estado resultante de executar a 'action' sobre
        'state' passado como argumento. A ação a executar deve ser uma
        das presentes na lista obtida pela execução de
        self.actions(state)."""
    
        new_board_grid = copy.deepcopy(state.board.board)
        new_occupied_list = state.board.occupied_list.copy()
        new_placed_shapes = copy.deepcopy(state.board.get_placed_shapes())
        new_board = Board(new_board_grid, state.board.get_region_list(), new_occupied_list, state.board.get_reorganized_region_list(), new_placed_shapes, state.board.get_adjacent_regions())
        new_board.placeShape(action.shape, action.x, action.y)
    
        new_state = NuruominoState(new_board, state.id)
        new_state.occupied_regions +=1
        # state.board.prettyPrint()
        # print("\n")
        # action.print()
        return new_state

        

    def goal_test(self, state: NuruominoState):
        """Retorna True se e só se o estado passado como argumento é
        um estado objetivo. Deve verificar se todas as posições do tabuleiro
        estão preenchidas de acordo com as regras do problema."""
        
        for region in state.board.get_region_list():
            if not state.board.is_region_occupied(region.number):
                return False
        return state.board.test_connected()

    def h(self, node: Node):
        """Função heuristica utilizada para a procura A*."""
        return -node.state.id #-node.state.occupied_regions


board = Board.parse_instance()
problem = Nuruomino(NuruominoState(board, -1))

# # Obter o nó solução usando a procura em profundidade:
start_time = time.time()
goal_node = depth_first_graph_search(problem)
#goal_node = depth_first_graph_search(problem)
end_time = time.time()
# Verificar se foi atingida a solução

if goal_node != None:
    goal_node.state.board.prettyPrint()

#print("\nTime: ", end_time - start_time)