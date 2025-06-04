# nuruomino.py: Template para implementação do projeto de Inteligência Artificial 2024/2025.
# Devem alterar as classes e funções neste ficheiro de acordo com as instruções do enunciado.
# Além das funções e classes sugeridas, podem acrescentar outras que considerem pertinentes.

# Grupo 17:
# 109989 Pedro Aldeia
# 109245 José Araújo

from search import *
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
    "T1": [(0,0), (0,1), (0,2), (1,1)],
    "T2": [(0,0), (1,-1), (1,0), (2,0)],
    "T3": [(0,0), (-1,1), (0,1), (0,2)],
    "T4": [(0,0), (1,0), (1,1), (2,0)],
    "S1": [(0,0), (0,1), (1,-1), (1,0)],
    "S2": [(0,0), (1,0), (1,1), (2,1)],
    "S3": [(0,0), (0,1), (1,1), (1,2)],
    "S4": [(0,0), (-1,1), (0,1), (1,0)],
    "I1": [(0,0), (0,1), (0,2), (0,3)],
    "I2": [(0,0), (1,0), (2,0), (3,0)]
}

global initialBoard

class NuruominoState:
    state_id = 0

    def __init__(self, board:list, parent_state):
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
    
class Region:
    """ Representação de uma região num Tabuleiro Nuruomino. """

    def __init__(self, cells:list, region_number:int):
        self.cells = cells
        self.number = region_number
        self.possible_actions = []

    def get_cells(self) -> list:
        """Devolve a lista de células que compõem a região."""
        return self.cells
    
    def get_number(self) -> int:
        """Devolve o número da região."""
        return self.number
    
    def add_possible_action(self, action) -> None:
        """Adiciona uma ação possível à região."""
        self.possible_actions.append(action)
        return
    
    def get_possible_actions(self) -> list:
        """Devolve a lista de ações possíveis para a região."""
        return self.possible_actions


class Board:
    """Representação interna de um tabuleiro do Puzzle Nuruomino."""


    def __init__(self, board:list, region_list:dict, occupied_list:list, adjacent_regions_cache:list, adjacency_graph:dict, reorganized_regions:list):
        self.board = board
        self.region_list = region_list
        self.dimension = len(board)
        self.occupied_list = occupied_list 
        self.adjacent_regions_cache = adjacent_regions_cache
        self.adjacency_graph = adjacency_graph
        self.reorganized_regions = reorganized_regions

    def get_board(self) -> list:
        """Devolve o tabuleiro."""
        return self.board
    
    def get_region(self, region_num:int) -> Region:
        """Devolve o objeto região correspondente ao número de região fornecido."""
        return self.region_list[region_num]
    
    def get_occupied_list(self) -> list:
        """Devolve a lista de boleanos para cada região com a sua ocupação."""
        return self.occupied_list
    
    def get_region_list(self) -> list:
        """Devolve a lista de regiões."""
        return self.region_list
    
    def get_adjacent_regions(self) -> list:
        """Devolve a lista de regiões adjacentes pré-calculadas."""
        return self.adjacent_regions_cache
    
    def get_adjacency_graph(self) -> dict:
        """Devolve o grafo de adjacências entre regiões."""
        return self.adjacency_graph
    
    def get_region_by_cell(self, x:int, y:int) -> Region:
        """Devolve a região que contém a célula (x, y)."""
        tyle = self.get_cell_tyle(x, y)
        if isinstance(tyle, int):
            return self.get_region(tyle)
        for region in self.get_reorganized_regions():
            if (x,y) in region.get_cells():
                return region
        return None
    
    def get_reorganized_regions(self):
        """Devolve a lista de regiões reorganizadas por número de ações possíveis."""
        return self.reorganized_regions
    
    def get_cell_tyle(self, x:int, y:int) -> int | str:
        """Devolve o valor da célula na posição (x, y) do tabuleiro."""
        return self.board[y][x]
    
    def occupy_region(self, region_num) -> None:
        """Marca a região como ocupada."""
        self.get_occupied_list()[region_num-1] = True
        return
    
    def is_region_occupied(self, region_num) -> bool:
        """Verifica se a região está ocupada."""
        return self.get_occupied_list()[region_num-1]
    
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
    
    def placeShape(self, shape: str, x: int, y: int) -> None:
        """
        Coloca a forma especificada no tabuleiro a partir da posição (x, y).
        """
        coords = [(x + dx, y + dy) for dx, dy in base_shapes[shape]]
        region = self.get_region_by_cell(coords[0][0], coords[0][1])
        value = shape[0]
        number = region.get_number()
        for x, y in coords:
            self.board[y][x] = value
        self.occupy_region(number)
        return
    
    def test_connected(self) -> bool:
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
    def parse_instance() -> 'Board':
        """Lê o test do standard input (stdin) que é passado como argumento
        e retorna uma instância da classe Board.
        """
        line = sys.stdin.readline().split()
        board_size = len(line)
        region_cell_lists = []
        region_list = []
        region_dict = {}
        board = []
        for row in range(board_size):
            board.append([])
            for col in range(board_size):
                col_int = int(line[col])
                board[row].append(col_int)
                while len(region_cell_lists) < col_int:
                    region_cell_lists.append([])
                region_cell_lists[col_int - 1].append((col, row))
            line = sys.stdin.readline().split()

        i = 1
        for cells_by_region in region_cell_lists:
            new_region = (Region(cells_by_region, i))
            region_list.append(new_region)
            region_dict[i] = new_region
            i += 1
            
        occupied_list = [False] * len(region_list)

        
        adjacency_graph = {}
        temp_board_for_calc = Board(board, region_dict, [], [], {}, [])
        pre_calculated_adjacent_regions = []
        for region_obj in region_list:
            adjacent_regions = temp_board_for_calc.adjacent_regions(region_obj.get_number())
            pre_calculated_adjacent_regions.append(adjacent_regions)
            adjacency_graph[region_obj.get_number()] = [adjacent_regions[i].get_number() for i in range(len(adjacent_regions))]


        b = Board(board, region_dict, occupied_list, pre_calculated_adjacent_regions, adjacency_graph, [])
        global initialBoard
        initialBoard = copy.deepcopy(board)
        temp_nuruomino_problem = Nuruomino(NuruominoState(b, -1))
        for region in region_list:
            current_region_cells = region.get_cells()
            broke = False
            for cell_x, cell_y in current_region_cells:
                for shape_name in base_shapes.keys():
                    if temp_nuruomino_problem.testPlaceShape(shape_name, cell_x, cell_y, b):
                        if len(current_region_cells) == 4:
                            b.placeShape(shape_name, cell_x, cell_y)
                            broke = True
                            break
                        region.add_possible_action(Action(shape_name, cell_x, cell_y))
                if broke:
                    break
        reorganized_regions = [region for region in sorted(region_list, key=lambda r: len(r.get_possible_actions()))]
        b.reorganized_regions = reorganized_regions
    
        return b
    
    def prettyPrint(self) -> None:
        """Imprime o tabuleiro de forma legível."""
        # print("NEW BOARD:")
        for i, row in enumerate(self.board):
            line = "\t".join(str(cell) if cell is not None else 'I' for cell in row)
            if i < len(self.board) - 1:  # Not the last row
                print(line)
            else:  # Last row
                print(line, end='')

    def shape_adjacent_positions(self, shape:str, x:int, y:int) -> set:
        """Calcula as posições adjacentes a uma forma colocada no tabuleiro."""
        set_of_cells = set()
        for dx, dy in base_shapes[shape]:
            for position in self.adjacent_positions(x + dx, y + dy):
                set_of_cells.add(position)
        return set_of_cells
    
    def new_adjacency_set(self, region:Region, shape:str, x:int, y:int) -> set:
        """Calcula o novo conjunto de adjacências para uma região após colocar uma forma."""
        set_of_adjacencies = set()
        for pos in self.shape_adjacent_positions(shape, x, y):
            region_num = initialBoard[pos[1]][pos[0]]
            if self.is_region_occupied(region_num):
                if isinstance(self.get_cell_tyle(pos[0], pos[1]), str):
                    set_of_adjacencies.add(region_num)
            else:
                set_of_adjacencies.add(region_num)
        set_of_adjacencies.discard(region)
        return set_of_adjacencies
    
    def remove_from_dict(self, graph:dict, a:int, b:int) -> dict:
        """Remove a aresta entre os nós a e b do grafo."""
        graph[a].remove(b)
        graph[b].remove(a)
        return graph
    
    def update_graph(self, region_to_update:'Region', new_adjacencies:set, graph:dict) -> dict:
        """Atualiza o grafo de adjacências com as novas adjacências para a região especificada."""
        old_adjacencies = self.adjacency_graph[region_to_update]
        to_remove = set(old_adjacencies) - new_adjacencies
        for item in to_remove:
            self.remove_from_dict(graph, item, region_to_update)
        return graph
    
    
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
    
    def test_action(self, state:NuruominoState, action:Action) -> bool:
        """Testa se a ação é válida no estado atual."""
        potential_coords = []
        for dx, dy in base_shapes[action.shape]:
            nx, ny = action.x + dx, action.y + dy
            potential_coords.append((nx, ny))

        board = state.board

        if self.check_2x2(potential_coords, board):
            return False
        if not self.check_no_touch_same_type(action.shape, potential_coords, board):
            return False
        return True


    def check_2x2(self, coords:list, boardObj:Board) -> bool:
        """Verifica se a colocação da peça forma um quadrado 2x2 inválido."""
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

    def check_no_touch_same_type(self, shape_name: str, new_coords: list, board:list) -> bool:
        """Verifica se a nova peça não toca em outra peça do mesmo tipo."""
        shape_type = shape_name[0]
        neighbors = set(new_coords)
        for x, y in new_coords:
            for nx, ny in board.adjacent_positions(x, y):
                if (nx, ny) not in neighbors:
                    adjacent_cell_value = board.get_cell_tyle(nx, ny)
                    if isinstance(adjacent_cell_value, str) and adjacent_cell_value == shape_type:
                        return False
        return True
    
    def is_fully_connected(self, graph:dict) -> bool:
        """Verifica se o grafo de adjacências é totalmente conectado."""
        if not graph:
            return True
        visited = set()
        queue = deque()
        start_node = next(iter(graph))
        queue.append(start_node)
        visited.add(start_node)

        while queue:
            node = queue.popleft()
            for neighbor in graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        return len(visited) == len(graph)


    def test_island(self, board:list, action:Action, region_num:int, graph:dict) -> bool:
        """Testa se a ação cria uma ilha isolada."""
        new_adjacency_set = board.new_adjacency_set(region_num, action.shape, action.x, action.y)
        graph = board.update_graph(region_num, new_adjacency_set, graph)
        return self.is_fully_connected(graph)



    def actions(self, state: NuruominoState) -> list:
        """Retorna uma lista de ações que podem ser executadas a
        partir do estado passado como argumento."""

        actions = []
        sorted_unoccupied_regions = [
        region for region in state.board.get_reorganized_regions() 
        if not state.board.is_region_occupied(region.number)]

        if not sorted_unoccupied_regions:
            return []
    
        current_region_to_fill = sorted_unoccupied_regions[0]
        available_actions = current_region_to_fill.get_possible_actions()
        for action in available_actions:
            if self.test_action(state, action):
                graph_copy  ={k: list(v) for k, v in state.board.adjacency_graph.items()}
                if self.test_island(state.board, action, current_region_to_fill.get_number(), graph_copy):
                    actions.append((action, graph_copy))
        return actions
        

    def result(self, state: NuruominoState, action_and_graph:tuple) -> NuruominoState:
        """Retorna o estado resultante de executar a 'action' sobre
        'state' passado como argumento. A ação a executar deve ser uma
        das presentes na lista obtida pela execução de
        self.actions(state)."""

        action = action_and_graph[0]
        graph = action_and_graph[1]
        new_board_grid = copy.deepcopy(state.board.board)
        new_occupied_list = state.board.occupied_list.copy()
        # modificar o adjacency graph based on the action
        new_board = Board(new_board_grid, state.board.get_region_list(), new_occupied_list, state.board.get_adjacent_regions(), graph, state.board.get_reorganized_regions())
        new_board.placeShape(action.shape, action.x, action.y)
    
        new_state = NuruominoState(new_board, state.id)
        new_state.occupied_regions +=1
        return new_state
        

    def goal_test(self, state: NuruominoState) -> bool:
        """Retorna True se e só se o estado passado como argumento é
        um estado objetivo. Deve verificar se todas as posições do tabuleiro
        estão preenchidas de acordo com as regras do problema."""
        
        for region in state.board.get_reorganized_regions():
            if not state.board.is_region_occupied(region.get_number()):
                return False
        return state.board.test_connected()

    def h(self, node: Node):
        """Função heuristica utilizada para a procura A*."""
        return -node.state.id


board = Board.parse_instance()
problem = Nuruomino(NuruominoState(board, -1))
goal_node = depth_first_graph_search(problem)
if goal_node != None:
    goal_node.state.board.prettyPrint()