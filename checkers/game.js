class CheckersGame {
    constructor() {
        this.board = [];
        this.currentPlayer = 'white';
        this.selectedPiece = null;
        this.validMoves = [];
        this.moveHistory = [];
        this.gameOver = false;
        this.lastMove = null;
        
        this.initBoard();
        this.renderBoard();
        this.setupEventListeners();
        this.updateStatus();
    }

    initBoard() {
        this.board = [];
        for (let row = 0; row < 8; row++) {
            this.board[row] = [];
            for (let col = 0; col < 8; col++) {
                if ((row + col) % 2 === 1) {
                    if (row < 3) {
                        this.board[row][col] = { color: 'black', isKing: false };
                    } else if (row > 4) {
                        this.board[row][col] = { color: 'white', isKing: false };
                    } else {
                        this.board[row][col] = null;
                    }
                } else {
                    this.board[row][col] = null;
                }
            }
        }
    }

    renderBoard() {
        const boardElement = document.getElementById('board');
        boardElement.innerHTML = '';

        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const cell = document.createElement('div');
                cell.classList.add('cell');
                cell.classList.add((row + col) % 2 === 0 ? 'light' : 'dark');
                cell.dataset.row = row;
                cell.dataset.col = col;

                if (this.lastMove) {
                    if ((this.lastMove.fromRow === row && this.lastMove.fromCol === col) ||
                        (this.lastMove.toRow === row && this.lastMove.toCol === col)) {
                        cell.classList.add('last-move');
                    }
                }

                if (this.selectedPiece && 
                    this.selectedPiece.row === row && 
                    this.selectedPiece.col === col) {
                    cell.classList.add('selected');
                }

                if (this.isValidMoveCell(row, col)) {
                    cell.classList.add('highlighted');
                }

                const piece = this.board[row][col];
                if (piece) {
                    const pieceElement = document.createElement('div');
                    pieceElement.classList.add('piece');
                    pieceElement.classList.add(piece.color);
                    if (piece.isKing) {
                        pieceElement.classList.add('king');
                    }
                    cell.appendChild(pieceElement);
                }

                boardElement.appendChild(cell);
            }
        }

        this.updatePlayerInfo();
    }

    isValidMoveCell(row, col) {
        return this.validMoves.some(move => move.toRow === row && move.toCol === col);
    }

    updatePlayerInfo() {
        const whiteInfo = document.querySelector('.player-white');
        const blackInfo = document.querySelector('.player-black');
        
        if (this.currentPlayer === 'white') {
            whiteInfo.classList.add('active');
            blackInfo.classList.remove('active');
        } else {
            blackInfo.classList.add('active');
            whiteInfo.classList.remove('active');
        }
    }

    updateStatus() {
        const statusElement = document.getElementById('gameStatus');
        const playerText = this.currentPlayer === 'white' ? 'Белых' : 'Чёрных';
        statusElement.textContent = `Ход ${playerText}`;
    }

    setupEventListeners() {
        const boardElement = document.getElementById('board');
        boardElement.addEventListener('click', (e) => {
            if (this.gameOver) return;

            const cell = e.target.closest('.cell');
            if (!cell) return;

            const row = parseInt(cell.dataset.row);
            const col = parseInt(cell.dataset.col);

            this.handleCellClick(row, col);
        });

        document.getElementById('restartBtn').addEventListener('click', () => {
            this.restartGame();
        });

        document.getElementById('undoBtn').addEventListener('click', () => {
            this.undoMove();
        });

        document.getElementById('modalRestartBtn').addEventListener('click', () => {
            this.restartGame();
            document.getElementById('gameOverModal').classList.remove('show');
        });
    }

    handleCellClick(row, col) {
        const piece = this.board[row][col];

        if (piece && piece.color === this.currentPlayer) {
            this.selectPiece(row, col);
        } else if (this.selectedPiece) {
            this.tryMove(row, col);
        }
    }

    selectPiece(row, col) {
        this.selectedPiece = { row, col };
        this.validMoves = this.getValidMoves(row, col);
        this.renderBoard();
    }

    getValidMoves(row, col) {
        const piece = this.board[row][col];
        if (!piece) return [];

        const moves = [];
        const directions = piece.isKing ? 
            [[-1, -1], [-1, 1], [1, -1], [1, 1]] :
            (piece.color === 'white' ? [[-1, -1], [-1, 1]] : [[1, -1], [1, 1]]);

        // Обычные ходы
        for (const [dRow, dCol] of directions) {
            const newRow = row + dRow;
            const newCol = col + dCol;

            if (this.isValidPosition(newRow, newCol) && !this.board[newRow][newCol]) {
                moves.push({
                    fromRow: row,
                    fromCol: col,
                    toRow: newRow,
                    toCol: newCol,
                    isCapture: false
                });
            }
        }

        // Взятия
        const captureDirections = [[-1, -1], [-1, 1], [1, -1], [1, 1]];
        for (const [dRow, dCol] of captureDirections) {
            const midRow = row + dRow;
            const midCol = col + dCol;
            const newRow = row + 2 * dRow;
            const newCol = col + 2 * dCol;

            if (this.isValidPosition(newRow, newCol) && 
                !this.board[newRow][newCol] &&
                this.board[midRow][midCol] &&
                this.board[midRow][midCol].color !== piece.color) {
                moves.push({
                    fromRow: row,
                    fromCol: col,
                    toRow: newRow,
                    toCol: newCol,
                    isCapture: true,
                    capturedRow: midRow,
                    capturedCol: midCol
                });
            }
        }

        return moves;
    }

    isValidPosition(row, col) {
        return row >= 0 && row < 8 && col >= 0 && col < 8;
    }

    tryMove(toRow, toCol) {
        const move = this.validMoves.find(m => m.toRow === toRow && m.toCol === toCol);
        
        if (move) {
            this.executeMove(move);
        } else {
            this.selectedPiece = null;
            this.validMoves = [];
            this.renderBoard();
        }
    }

    executeMove(move) {
        const piece = this.board[move.fromRow][move.fromCol];
        
        // Сохраняем состояние для отмены
        this.saveStateForUndo(move);

        // Перемещаем фигуру
        this.board[move.toRow][move.toCol] = piece;
        this.board[move.fromRow][move.fromCol] = null;

        // Если было взятие, удаляем съеденную фигуру
        if (move.isCapture) {
            this.board[move.capturedRow][move.capturedCol] = null;
        }

        // Превращение в дамку
        if ((piece.color === 'white' && move.toRow === 0) ||
            (piece.color === 'black' && move.toRow === 7)) {
            piece.isKing = true;
        }

        this.lastMove = {
            fromRow: move.fromRow,
            fromCol: move.fromCol,
            toRow: move.toRow,
            toCol: move.toCol
        };

        // Добавляем в историю
        this.addToHistory(move, piece);

        // Проверяем, есть ли ещё взятия
        if (move.isCapture) {
            const additionalCaptures = this.getValidMoves(move.toRow, move.toCol).filter(m => m.isCapture);
            if (additionalCaptures.length > 0) {
                this.selectedPiece = { row: move.toRow, col: move.toCol };
                this.validMoves = additionalCaptures;
                this.renderBoard();
                return; // Игрок продолжает ход
            }
        }

        // Смена игрока
        this.currentPlayer = this.currentPlayer === 'white' ? 'black' : 'white';
        this.selectedPiece = null;
        this.validMoves = [];

        this.renderBoard();
        this.updateStatus();
        this.checkGameOver();
    }

    saveStateForUndo(move) {
        const state = {
            board: JSON.parse(JSON.stringify(this.board)),
            currentPlayer: this.currentPlayer,
            lastMove: this.lastMove ? { ...this.lastMove } : null,
            moveHistory: [...this.moveHistory]
        };
        this.moveHistory.push(state);
    }

    addToHistory(move, piece) {
        const historyList = document.getElementById('historyList');
        const moveNumber = Math.floor(this.moveHistory.length / 2) + 1;
        const pieceSymbol = piece.color === 'white' ? '⚪' : '⚫';
        const fromPos = `${String.fromCharCode(97 + move.fromCol)}${8 - move.fromRow}`;
        const toPos = `${String.fromCharCode(97 + move.toCol)}${8 - move.toRow}`;
        const captureSymbol = move.isCapture ? 'x' : '-';

        const historyItem = document.createElement('div');
        historyItem.classList.add('history-item');
        historyItem.textContent = `${moveNumber}. ${pieceSymbol} ${fromPos}${captureSymbol}${toPos}`;
        
        historyList.appendChild(historyItem);
        historyList.scrollTop = historyList.scrollHeight;
    }

    undoMove() {
        if (this.moveHistory.length === 0 || this.gameOver) return;

        const previousState = this.moveHistory.pop();
        this.board = previousState.board;
        this.currentPlayer = previousState.currentPlayer;
        this.lastMove = previousState.lastMove;
        this.selectedPiece = null;
        this.validMoves = [];

        // Очищаем историю ходов в UI
        const historyList = document.getElementById('historyList');
        if (historyList.lastChild) {
            historyList.removeChild(historyList.lastChild);
        }

        this.renderBoard();
        this.updateStatus();
    }

    checkGameOver() {
        let whitePieces = 0;
        let blackPieces = 0;
        let whiteHasMoves = false;
        let blackHasMoves = false;

        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const piece = this.board[row][col];
                if (piece) {
                    if (piece.color === 'white') {
                        whitePieces++;
                        if (this.getValidMoves(row, col).length > 0) {
                            whiteHasMoves = true;
                        }
                    } else {
                        blackPieces++;
                        if (this.getValidMoves(row, col).length > 0) {
                            blackHasMoves = true;
                        }
                    }
                }
            }
        }

        let winner = null;
        let message = '';

        if (blackPieces === 0 || !blackHasMoves) {
            winner = 'white';
            message = 'Белые победили!';
        } else if (whitePieces === 0 || !whiteHasMoves) {
            winner = 'black';
            message = 'Чёрные победили!';
        }

        if (winner) {
            this.gameOver = true;
            this.showGameOver(winner, message);
        }
    }

    showGameOver(winner, message) {
        const modal = document.getElementById('gameOverModal');
        const winnerText = document.getElementById('winnerText');
        const winnerMessage = document.getElementById('winnerMessage');

        winnerText.textContent = winner === 'white' ? '🏆 Белые победили!' : '🏆 Чёрные победили!';
        winnerMessage.textContent = message;

        modal.classList.add('show');
    }

    restartGame() {
        this.initBoard();
        this.currentPlayer = 'white';
        this.selectedPiece = null;
        this.validMoves = [];
        this.moveHistory = [];
        this.gameOver = false;
        this.lastMove = null;

        document.getElementById('historyList').innerHTML = '';
        this.renderBoard();
        this.updateStatus();
    }
}

// Инициализация игры
document.addEventListener('DOMContentLoaded', () => {
    new CheckersGame();
});
