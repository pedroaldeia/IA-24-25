
# nuruomino.py: Template para implementação do projeto de Inteligência Artificial 2024/2025.
# Devem alterar as classes e funções neste ficheiro de acordo com as instruções do enunciado.
# Além das funções e classes sugeridas, podem acrescentar outras que considerem pertinentes.

# Grupo 17:
# 109989 Pedro Aldeia
# 109245 José Araújo

from sys import stdin
from search import *
from utils import *

class NuruominoState:
    state_id = 0

    def __init__(self, board):
        self.board = board
        self.id = NuruominoState.state_id
        NuruominoState.state_id += 1

    def __lt__(self, other):
        """ Este método é utilizado em caso de empate na gestão da lista
        de abertos nas procuras informadas. """
        return self.id < other.id

class Board:
    """Representação interna de um tabuleiro do Puzzle Nuruomino."""

    base_shapes = {
        "L1": [(0,0), (1,0), (2,0), (2,1)],
        "L2": [(0,1), (1,1), (2,1), (2,0)],
        "L3": [(0,1), (0,0), (1,0), (2,0)],
        "L4": [(0,0), (0,1), (1,1), (2,1)],
        "L5": [(0,0), (0,1), (0,2), (1,0)],
        "L6": [(0,0), (1,0), (1,1), (1,2)],
        "L7": [(0,2), (1,0), (1,1), (1,2)],
        "L8": [(0,2), (0,1), (0,0), (1,2)],
        "I1": [(0,0), (1,0), (2,0), (3,0)],
        "I2": [(0,0), (0,1), (0,2), (0,3)],
        "T1": [(0,0), (0,1), (0,2), (1,1)],
        "T2": [(0,1), (1,0), (1,1), (2,1)],
        "T3": [(0,1), (1,0), (1,1), (1,2)],
        "T4": [(0,0), (1,0), (1,1), (2,0)],
        "S1": [(0,1), (0,2), (1,0), (1,1)],
        "S2": [(0,0), (1,0), (1,1), (2,1)],
        "S3": [(0,0), (0,1), (1,1), (1,2)],
        "S4": [(0,1), (1,0), (1,1), (2,0)]
    }

    def __init__(self, board, group_list):
        self.board = board
        self.group_list = group_list

    def adjacent_regions(self, region:int) -> list:
        """Devolve uma lista das regiões que fazem fronteira com a região enviada no argumento."""
        region_positions = self.group_list[region-1][0]
        result = []
        for x,y in region_positions:
            adj_values = self.adjacent_values(x, y)
            for i in adj_values:
                if i not in result:
                    result.append(i)
        return result
        
    def adjacent_positions(self, row:int, col:int) -> list:
        """Devolve as posições adjacentes à região, em todas as direções, excluindo diagonais."""
        result = []
        size = len(self.board)
        for x, y in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if x >= 0 and x < size and y >= 0 and y < size:
                result.append((x,y))
        return result

    def adjacent_values(self, row:int, col:int) -> list:
        """Devolve os valores das celulas adjacentes à região, em todas as direções, incluindo diagonais."""
        adj_positions = self.adjacent_positions(row, col)
        result = []
        for x,y in adj_positions:
            if self.board[x][y]:
                result.append(self.board[x][y])
        return result
    
    def getValue(self, row:int, col:int) -> int:
        """Devolve o valor da célula na posição (row, col)."""
        return self.board[row][col]
    
    def normalize_region(self, region_cells) -> list:
        """Normaliza a região para facilitar a comparação com as formas base."""
        min_row = min(x for x, y in region_cells)
        min_col = min(y for x, y in region_cells)
        return sorted([(x - min_row, y - min_col) for x, y in region_cells])

    def matchShape(self, region_cells) -> str:
        """Verifica se a região normalizada corresponde a alguma das formas base.
        Retorna o nome da forma se encontrar correspondência, ou string vazia."""
        norm_region = self.normalize_region(region_cells)
        for name, shape in self.base_shapes.items():
            if norm_region == sorted(shape):
                return name
        return ""
    
    def placeShape(self, shape: str, x: int, y: int):
        """
        Coloca a forma especificada no tabuleiro a partir da posição (start_x, start_y).
        O valor usado será shape[:-1], por exemplo, 'L1' → 'L'.

        Retorna True se a colocação foi bem-sucedida, ou False se falhar (fora dos limites ou sobreposição).
        """
        coords = [(x + dx, y + dy) for dx, dy in self.base_shapes[shape]]
        value = shape[0]
        for x, y in coords:
            self.board[x][y] = value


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
        group_list = []
        board = []
        for row in range(board_size):
            board.append([])
            for col in range(board_size):
                col_int = int(line[col])
                board[row].append(col_int)
                while len(group_list) < col_int:
                    group_list.append(([], False))
                group_list[col_int - 1][0].append((row, col))
            line = stdin.readline().split()
        b = Board(board, group_list)
        return b
    
    # TODO: outros metodos da classe Board

class Nuruomino(Problem):
    def __init__(self, board: Board):
        """O construtor especifica o estado inicial."""
        #TODO
        pass 

    def check_2x2(self, coords, board):
            options = {"L", "I", "T", "S"}
            board_len = len(board)
            def is_invalid_square(x, y):
                positions = [(x, y), (x+1, y), (x, y+1), (x+1, y+1)]
                if any(px < 0 or py < 0 or px >= board_len or py >= board_len for px, py in positions):
                    return False
                count = 0
                for px, py in positions:
                    if (px, py) in coords:
                        count += 1
                    else:
                        val = board[px][py]
                        if val in options:
                            count += 1
                return count >= 4
            for x, y in coords:
                for dx, dy in [(0, 0), (-1, 0), (0, -1), (-1, -1)]:
                    if is_invalid_square(x + dx, y + dy):
                        return True
            return False

    def check_no_touch_same_type(self, shape_name, coords):
        shape_type = shape_name[0]
        neighbors = set()
        for x, y in coords:
            adj_positions = board.adjacent_positions(x, y)
            for pos in adj_positions:
                neighbors.add(pos)
        neighbors.difference_update(coords)
        
        for nx, ny in neighbors:
            if board.board[nx][ny] == shape_type:
                return False
        return True


    def actions(self, state: NuruominoState):
        """Retorna uma lista de ações que podem ser executadas a
        partir do estado passado como argumento."""
        available_groups = [] # Grupos sem peça
        four_pieces = [] # Grupos com 4 peças
        actions = []
        group_list = state.board.group_list
        length = len(group_list)
        
        for i in range(length):
            if group_list[i][-1] == False:
                available_groups.append(i)
        for i in available_groups:
            if len(group_list[i][0]) == 4:
                four_pieces.append(i)
        for i in four_pieces:
            shape = state.board.matchShape(group_list[i][0])
            if shape:
                actions.append((i, shape))
                state.board.placeShape(shape, group_list[i][0][0][0], group_list[i][0][0][1]) # Comentar para não alterar o estado
                available_groups.remove(i)
        if len(four_pieces) != 0:
            print(actions) # tem que ser trocado para return
        if len(available_groups) == 0:
            return []
        
        #verificar quais peças cabem no grupo
        group_coordinates = []
        for i in available_groups:
            group_coordinates.append(state.board.group_list[i][0])
        possible_combinations = []
        for i in range(len(group_coordinates)):
            possible_combinations.append([])
            for combo in combinations(group_coordinates[i], 4):
                shape = state.board.matchShape(combo)
                if not shape:
                    continue
                if problem.check_2x2(combo, state.board.board):
                    continue
                if not problem.check_no_touch_same_type(shape, combo):
                    continue
                possible_combinations[i].append((shape, combo))
                actions.append((available_groups[i], shape))
        return actions

        # board_size = 6

        # for group_idx, group in enumerate(possible_combinations):
        #     for shape_idx, (shape_name, coords) in enumerate(group):
        #         board = [['.' for _ in range(board_size)] for _ in range(board_size)]

        #         for (x, y) in coords:
        #             board[x][y] = shape_name[0]

        #         print(f"\nGroup {group_idx + 1}, Shape {shape_idx + 1}: {shape_name}")
        #         for row in board:
        #             print(" ".join(row))
        

    def result(self, state: NuruominoState, action):
        """Retorna o estado resultante de executar a 'action' sobre
        'state' passado como argumento. A ação a executar deve ser uma
        das presentes na lista obtida pela execução de
        self.actions(state)."""

        #TODO
        pass 
        

    def goal_test(self, state: NuruominoState):
        """Retorna True se e só se o estado passado como argumento é
        um estado objetivo. Deve verificar se todas as posições do tabuleiro
        estão preenchidas de acordo com as regras do problema."""
        #TODO
        pass 

    def h(self, node: Node):
        """Função heuristica utilizada para a procura A*."""
        # TODO
        pass

board = Board.parse_instance()
# print(Board.adjacent_regions(board, 3))
problem = Nuruomino(board)
initial_state = NuruominoState(board)

print(problem.actions(initial_state))