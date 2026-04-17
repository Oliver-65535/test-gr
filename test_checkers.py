"""
Модульные тесты для игры в шашки.
"""

import unittest
from checkers import (
    PieceColor, Piece, Board, Move, CheckersGame
)


class TestPiece(unittest.TestCase):
    """Тесты для класса Piece."""
    
    def test_create_white_piece(self):
        """Создание белой шашки."""
        piece = Piece(PieceColor.WHITE)
        self.assertEqual(piece.color, PieceColor.WHITE)
        self.assertFalse(piece.is_king)
    
    def test_create_black_piece(self):
        """Создание черной шашки."""
        piece = Piece(PieceColor.BLACK)
        self.assertEqual(piece.color, PieceColor.BLACK)
        self.assertFalse(piece.is_king)
    
    def test_create_king(self):
        """Создание дамки."""
        piece = Piece(PieceColor.WHITE, is_king=True)
        self.assertTrue(piece.is_king)
    
    def test_promote_piece(self):
        """Превращение шашки в дамку."""
        piece = Piece(PieceColor.WHITE)
        self.assertFalse(piece.is_king)
        piece.promote()
        self.assertTrue(piece.is_king)
    
    def test_piece_repr(self):
        """Проверка строкового представления."""
        piece = Piece(PieceColor.WHITE)
        self.assertEqual(repr(piece), "Piece(white)")
        
        king = Piece(PieceColor.BLACK, is_king=True)
        self.assertEqual(repr(king), "King(black)")


class TestBoard(unittest.TestCase):
    """Тесты для класса Board."""
    
    def setUp(self):
        self.board = Board()
    
    def test_board_size(self):
        """Проверка размера доски."""
        self.assertEqual(self.board.size, 8)
        self.assertEqual(len(self.board.grid), 8)
        self.assertEqual(len(self.board.grid[0]), 8)
    
    def test_initial_piece_count(self):
        """Проверка начального количества шашек."""
        white_count = self.board.count_pieces(PieceColor.WHITE)
        black_count = self.board.count_pieces(PieceColor.BLACK)
        self.assertEqual(white_count, 12)
        self.assertEqual(black_count, 12)
    
    def test_black_pieces_position(self):
        """Проверка позиции черных шашек."""
        # Черные шашки должны быть в рядах 0-2 на темных клетках
        for row in range(3):
            for col in range(8):
                piece = self.board.get_piece(row, col)
                if (row + col) % 2 == 1:
                    self.assertIsNotNone(piece)
                    self.assertEqual(piece.color, PieceColor.BLACK)
                else:
                    self.assertIsNone(piece)
    
    def test_white_pieces_position(self):
        """Проверка позиции белых шашек."""
        # Белые шашки должны быть в рядах 5-7 на темных клетках
        for row in range(5, 8):
            for col in range(8):
                piece = self.board.get_piece(row, col)
                if (row + col) % 2 == 1:
                    self.assertIsNotNone(piece)
                    self.assertEqual(piece.color, PieceColor.WHITE)
                else:
                    self.assertIsNone(piece)
    
    def test_middle_rows_empty(self):
        """Проверка что средние ряды пустые."""
        for row in range(3, 5):
            for col in range(8):
                self.assertIsNone(self.board.get_piece(row, col))
    
    def test_is_valid_position(self):
        """Проверка валидности позиций."""
        self.assertTrue(self.board.is_valid_position(0, 0))
        self.assertTrue(self.board.is_valid_position(7, 7))
        self.assertTrue(self.board.is_valid_position(4, 4))
        
        self.assertFalse(self.board.is_valid_position(-1, 0))
        self.assertFalse(self.board.is_valid_position(8, 0))
        self.assertFalse(self.board.is_valid_position(0, 8))
    
    def test_is_dark_square(self):
        """Проверка темных клеток."""
        self.assertTrue(self.board.is_dark_square(0, 1))
        self.assertTrue(self.board.is_dark_square(1, 0))
        self.assertFalse(self.board.is_dark_square(0, 0))
        self.assertFalse(self.board.is_dark_square(1, 1))
    
    def test_set_and_get_piece(self):
        """Установка и получение шашки."""
        piece = Piece(PieceColor.WHITE)
        self.board.set_piece(3, 2, piece)
        retrieved = self.board.get_piece(3, 2)
        self.assertEqual(retrieved, piece)
        
        # Удаляем шашку
        self.board.set_piece(3, 2, None)
        self.assertIsNone(self.board.get_piece(3, 2))


class TestMove(unittest.TestCase):
    """Тесты для класса Move."""
    
    def test_create_simple_move(self):
        """Создание простого хода."""
        move = Move(5, 2, 4, 3)
        self.assertEqual(move.from_row, 5)
        self.assertEqual(move.from_col, 2)
        self.assertEqual(move.to_row, 4)
        self.assertEqual(move.to_col, 3)
        self.assertFalse(move.is_capture())
    
    def test_create_capture_move(self):
        """Создание хода со взятием."""
        move = Move(5, 2, 3, 4, [(4, 3)])
        self.assertTrue(move.is_capture())
        self.assertEqual(len(move.captured_positions), 1)
        self.assertEqual(move.captured_positions[0], (4, 3))
    
    def test_move_repr(self):
        """Проверка строкового представления хода."""
        move = Move(5, 2, 4, 3)
        self.assertIn("5,2", repr(move))
        self.assertIn("4,3", repr(move))


class TestCheckersGame(unittest.TestCase):
    """Тесты для основного класса игры."""
    
    def setUp(self):
        self.game = CheckersGame()
    
    def test_game_initial_state(self):
        """Проверка начального состояния игры."""
        self.assertFalse(self.game.game_over)
        self.assertIsNone(self.game.winner)
        self.assertEqual(self.game.current_player, PieceColor.WHITE)
    
    def test_white_first_move(self):
        """Белые ходят первыми."""
        self.assertEqual(self.game.current_player, PieceColor.WHITE)
    
    def test_get_valid_moves_for_piece(self):
        """Получение допустимых ходов для конкретной шашки."""
        moves = self.game.get_valid_moves(5, 2)
        self.assertGreater(len(moves), 0)
        
        # Все ходы должны быть с позиции (5, 2)
        for move in moves:
            self.assertEqual(move.from_row, 5)
            self.assertEqual(move.from_col, 2)
    
    def test_get_all_valid_moves(self):
        """Получение всех допустимых ходов."""
        moves = self.game.get_all_valid_moves()
        self.assertGreater(len(moves), 0)
        
        # Все ходы должны быть для белых шашек
        for move in moves:
            piece = self.game.board.get_piece(move.from_row, move.from_col)
            self.assertIsNotNone(piece)
            self.assertEqual(piece.color, PieceColor.WHITE)
    
    def test_make_valid_move(self):
        """Выполнение допустимого хода."""
        initial_moves = self.game.get_valid_moves(5, 0)
        self.assertGreater(len(initial_moves), 0)
        
        move = initial_moves[0]
        result = self.game.make_move(move)
        
        self.assertTrue(result)
        self.assertIsNone(self.game.board.get_piece(5, 0))
        self.assertIsNotNone(self.game.board.get_piece(move.to_row, move.to_col))
        self.assertEqual(self.game.current_player, PieceColor.BLACK)
    
    def test_make_invalid_move(self):
        """Попытка выполнить недопустимый ход."""
        # Попытка походить не своей шашкой
        invalid_move = Move(0, 1, 1, 0)
        result = self.game.make_move(invalid_move)
        self.assertFalse(result)
        
        # Ход должен остаться у белых
        self.assertEqual(self.game.current_player, PieceColor.WHITE)
    
    def test_turn_switching(self):
        """Проверка смены хода."""
        moves = self.game.get_all_valid_moves()
        self.game.make_move(moves[0])
        self.assertEqual(self.game.current_player, PieceColor.BLACK)
        
        black_moves = self.game.get_all_valid_moves()
        self.game.make_move(black_moves[0])
        self.assertEqual(self.game.current_player, PieceColor.WHITE)
    
    def test_capture_move(self):
        """Тест хода со взятием шашки."""
        # Создаем ситуацию для взятия
        game = CheckersGame()
        # Белая шашка на позиции (4, 2) может взять черную на (3, 3) и приземлиться на (2, 4)
        game.board.set_piece(4, 2, Piece(PieceColor.WHITE))
        game.board.set_piece(3, 3, Piece(PieceColor.BLACK))
        game.board.set_piece(2, 4, None)
        game.board.set_piece(5, 2, None)
        
        moves = game.get_valid_moves(4, 2)
        capture_moves = [m for m in moves if m.is_capture()]
        
        self.assertGreater(len(capture_moves), 0)
        self.assertEqual(capture_moves[0].captured_positions, [(3, 3)])
    
    def test_king_promotion_white(self):
        """Превращение белой шашки в дамку."""
        game = CheckersGame()
        game.board.set_piece(1, 2, Piece(PieceColor.WHITE))
        game.board.set_piece(0, 3, None)
        game.current_player = PieceColor.WHITE
        
        move = Move(1, 2, 0, 3)
        game.make_move(move)
        
        piece = game.board.get_piece(0, 3)
        self.assertIsNotNone(piece)
        self.assertTrue(piece.is_king)
    
    def test_king_promotion_black(self):
        """Превращение черной шашки в дамку."""
        game = CheckersGame()
        game.board.set_piece(6, 3, Piece(PieceColor.BLACK))
        game.board.set_piece(7, 2, None)
        game.current_player = PieceColor.BLACK
        
        move = Move(6, 3, 7, 2)
        game.make_move(move)
        
        piece = game.board.get_piece(7, 2)
        self.assertIsNotNone(piece)
        self.assertTrue(piece.is_king)
    
    def test_game_over_no_pieces(self):
        """Окончание игры когда все шашки одного цвета съедены."""
        game = CheckersGame()
        # Удаляем все белые шашки
        for row in range(8):
            for col in range(8):
                piece = game.board.get_piece(row, col)
                if piece and piece.color == PieceColor.WHITE:
                    game.board.set_piece(row, col, None)
        
        game._check_game_over()
        self.assertTrue(game.game_over)
        self.assertEqual(game.winner, PieceColor.BLACK)
    
    def test_king_movement_directions(self):
        """Дамка может ходить во всех направлениях."""
        game = CheckersGame()
        king = Piece(PieceColor.WHITE, is_king=True)
        game.board.set_piece(4, 4, king)
        game.board.set_piece(3, 3, None)
        game.board.set_piece(3, 5, None)
        game.board.set_piece(5, 3, None)
        game.board.set_piece(5, 5, None)
        game.current_player = PieceColor.WHITE
        
        moves = game.get_valid_moves(4, 4)
        
        # Дамка должна иметь возможность ходить во всех 4 направлениях
        positions = [(m.to_row, m.to_col) for m in moves]
        self.assertIn((3, 3), positions)
        self.assertIn((3, 5), positions)
        self.assertIn((5, 3), positions)
        self.assertIn((5, 5), positions)
    
    def test_cannot_move_opponent_piece(self):
        """Нельзя походить шашкой противника."""
        moves = self.game.get_valid_moves(0, 1)  # Черная шашка
        self.assertEqual(len(moves), 0)
    
    def test_board_representation(self):
        """Проверка строкового представления доски."""
        board_repr = repr(self.game.board)
        lines = board_repr.split('\n')
        self.assertEqual(len(lines), 8)
        self.assertIn('B', board_repr)
        self.assertIn('W', board_repr)


class TestEdgeCases(unittest.TestCase):
    """Тесты граничных случаев."""
    
    def test_piece_at_board_edge(self):
        """Шашка на краю доски."""
        board = Board()
        piece = Piece(PieceColor.WHITE)
        board.set_piece(7, 7, piece)
        self.assertEqual(board.get_piece(7, 7), piece)
    
    def test_multiple_captures_scenario(self):
        """Сценарий с несколькими возможными взятиями."""
        game = CheckersGame()
        # Очищаем доску и создаем кастомную ситуацию
        for row in range(8):
            for col in range(8):
                game.board.set_piece(row, col, None)
        
        game.board.set_piece(4, 4, Piece(PieceColor.WHITE))
        game.board.set_piece(3, 3, Piece(PieceColor.BLACK))
        game.board.set_piece(3, 5, Piece(PieceColor.BLACK))
        game.board.set_piece(2, 2, None)
        game.board.set_piece(2, 6, None)
        game.current_player = PieceColor.WHITE
        
        moves = game.get_valid_moves(4, 4)
        capture_moves = [m for m in moves if m.is_capture()]
        
        self.assertEqual(len(capture_moves), 2)
    
    def test_no_valid_moves_loses(self):
        """Игрок без доступных ходов проигрывает."""
        game = CheckersGame()
        # Очищаем и создаем ситуацию где у белых нет ходов
        for row in range(8):
            for col in range(8):
                game.board.set_piece(row, col, None)
        
        game.board.set_piece(0, 1, Piece(PieceColor.WHITE))
        game.board.set_piece(1, 0, Piece(PieceColor.BLACK))
        game.board.set_piece(1, 2, Piece(PieceColor.BLACK))
        game.current_player = PieceColor.WHITE
        
        moves = game.get_all_valid_moves()
        self.assertEqual(len(moves), 0)
        
        game._check_game_over()
        self.assertTrue(game.game_over)
        self.assertEqual(game.winner, PieceColor.BLACK)


if __name__ == '__main__':
    unittest.main(verbosity=2)
