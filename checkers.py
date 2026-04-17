"""
Модуль игры в шашки.
Реализует базовую логику игры: доска, фигуры, ходы, взятие шашек.
"""

from enum import Enum
from typing import List, Tuple, Optional


class PieceColor(Enum):
    WHITE = "white"
    BLACK = "black"


class Piece:
    """Представляет шашку на доске."""
    
    def __init__(self, color: PieceColor, is_king: bool = False):
        self.color = color
        self.is_king = is_king
    
    def __repr__(self):
        if self.is_king:
            return f"King({self.color.value})"
        return f"Piece({self.color.value})"
    
    def promote(self):
        """Превращает шашку в дамку."""
        self.is_king = True


class Board:
    """Игровая доска 8x8."""
    
    def __init__(self):
        self.size = 8
        self.grid: List[List[Optional[Piece]]] = [[None] * self.size for _ in range(self.size)]
        self._initialize_pieces()
    
    def _initialize_pieces(self):
        """Расставляет шашки на начальные позиции."""
        # Черные шашки (ряды 0-2)
        for row in range(3):
            for col in range(self.size):
                if (row + col) % 2 == 1:
                    self.grid[row][col] = Piece(PieceColor.BLACK)
        
        # Белые шашки (ряды 5-7)
        for row in range(5, 8):
            for col in range(self.size):
                if (row + col) % 2 == 1:
                    self.grid[row][col] = Piece(PieceColor.WHITE)
    
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        """Возвращает шашку на указанной позиции."""
        if 0 <= row < self.size and 0 <= col < self.size:
            return self.grid[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Optional[Piece]):
        """Устанавливает или удаляет шашку на позиции."""
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row][col] = piece
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Проверяет, находится ли позиция в пределах доски."""
        return 0 <= row < self.size and 0 <= col < self.size
    
    def is_dark_square(self, row: int, col: int) -> bool:
        """Проверяет, является ли клетка темной (игровые клетки)."""
        return (row + col) % 2 == 1
    
    def count_pieces(self, color: PieceColor) -> int:
        """Подсчитывает количество шашек указанного цвета."""
        count = 0
        for row in range(self.size):
            for col in range(self.size):
                piece = self.get_piece(row, col)
                if piece and piece.color == color:
                    count += 1
        return count
    
    def __repr__(self):
        result = []
        for row in range(self.size):
            line = []
            for col in range(self.size):
                piece = self.get_piece(row, col)
                if piece is None:
                    if self.is_dark_square(row, col):
                        line.append(".")
                    else:
                        line.append(" ")
                elif piece.color == PieceColor.WHITE:
                    line.append("W" if not piece.is_king else "K")
                else:
                    line.append("B" if not piece.is_king else "k")
            result.append("".join(line))
        return "\n".join(result)


class Move:
    """Представляет ход в игре."""
    
    def __init__(self, from_row: int, from_col: int, to_row: int, to_col: int, 
                 captured_positions: Optional[List[Tuple[int, int]]] = None):
        self.from_row = from_row
        self.from_col = from_col
        self.to_row = to_row
        self.to_col = to_col
        self.captured_positions = captured_positions or []
    
    def is_capture(self) -> bool:
        """Проверяет, является ли ход взятием."""
        return len(self.captured_positions) > 0
    
    def __repr__(self):
        capture_info = f" captures {self.captured_positions}" if self.captured_positions else ""
        return f"Move(({self.from_row},{self.from_col})->({self.to_row},{self.to_col}){capture_info})"


class CheckersGame:
    """Основной класс игры в шашки."""
    
    def __init__(self):
        self.board = Board()
        self.current_player = PieceColor.WHITE
        self.game_over = False
        self.winner: Optional[PieceColor] = None
    
    def get_valid_moves(self, row: int, col: int) -> List[Move]:
        """Возвращает все возможные ходы для шашки на указанной позиции."""
        piece = self.board.get_piece(row, col)
        if not piece or piece.color != self.current_player:
            return []
        
        moves = []
        directions = []
        
        # Определяем направления движения
        if piece.color == PieceColor.WHITE or piece.is_king:
            directions.append((-1, -1))  # вверх-влево
            directions.append((-1, 1))   # вверх-вправо
        if piece.color == PieceColor.BLACK or piece.is_king:
            directions.append((1, -1))   # вниз-влево
            directions.append((1, 1))    # вниз-вправо
        
        # Проверяем обычные ходы
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if self.board.is_valid_position(new_row, new_col):
                if self.board.get_piece(new_row, new_col) is None:
                    moves.append(Move(row, col, new_row, new_col))
        
        # Проверяем ходы со взятием
        for dr, dc in directions:
            jump_row, jump_col = row + dr, col + dc
            land_row, land_col = row + 2*dr, col + 2*dc
            
            if self.board.is_valid_position(land_row, land_col):
                middle_piece = self.board.get_piece(jump_row, jump_col)
                if (middle_piece is not None and 
                    middle_piece.color != piece.color and
                    self.board.get_piece(land_row, land_col) is None):
                    moves.append(Move(row, col, land_row, land_col, [(jump_row, jump_col)]))
        
        return moves
    
    def get_all_valid_moves(self) -> List[Move]:
        """Возвращает все возможные ходы для текущего игрока."""
        all_moves = []
        for row in range(self.board.size):
            for col in range(self.board.size):
                piece = self.board.get_piece(row, col)
                if piece and piece.color == self.current_player:
                    all_moves.extend(self.get_valid_moves(row, col))
        return all_moves
    
    def make_move(self, move: Move) -> bool:
        """Выполняет ход. Возвращает True если ход успешен."""
        valid_moves = self.get_valid_moves(move.from_row, move.from_col)
        
        # Проверяем, есть ли такой ход в списке допустимых
        matching_move = None
        for vm in valid_moves:
            if (vm.to_row == move.to_row and 
                vm.to_col == move.to_col and
                set(vm.captured_positions) == set(move.captured_positions)):
                matching_move = vm
                break
        
        if not matching_move:
            return False
        
        piece = self.board.get_piece(move.from_row, move.from_col)
        self.board.set_piece(move.from_row, move.from_col, None)
        self.board.set_piece(move.to_row, move.to_col, piece)
        
        # Удаляем взятые шашки
        for cap_row, cap_col in move.captured_positions:
            self.board.set_piece(cap_row, cap_col, None)
        
        # Проверяем превращение в дамку
        if piece.color == PieceColor.WHITE and move.to_row == 0:
            piece.promote()
        elif piece.color == PieceColor.BLACK and move.to_row == 7:
            piece.promote()
        
        # Проверяем окончание игры
        self._check_game_over()
        
        # Передаем ход другому игроку
        if not self.game_over:
            self.current_player = PieceColor.BLACK if self.current_player == PieceColor.WHITE else PieceColor.WHITE
        
        return True
    
    def _check_game_over(self):
        """Проверяет, закончилась ли игра."""
        white_count = self.board.count_pieces(PieceColor.WHITE)
        black_count = self.board.count_pieces(PieceColor.BLACK)
        
        if white_count == 0:
            self.game_over = True
            self.winner = PieceColor.BLACK
        elif black_count == 0:
            self.game_over = True
            self.winner = PieceColor.WHITE
        else:
            # Проверяем, есть ли доступные ходы
            current = self.current_player
            if not self.get_all_valid_moves():
                self.game_over = True
                self.winner = PieceColor.BLACK if current == PieceColor.WHITE else PieceColor.WHITE
    
    def __repr__(self):
        status = "Game Over" if self.game_over else f"Current: {self.current_player.value}"
        if self.winner:
            status += f" - Winner: {self.winner.value}"
        return f"{status}\n{self.board}"


if __name__ == "__main__":
    game = CheckersGame()
    print(game)
    print("\nValid moves for white:")
    moves = game.get_all_valid_moves()
    for move in moves[:5]:
        print(f"  {move}")
    print(f"  ... and {len(moves) - 5} more" if len(moves) > 5 else "")
