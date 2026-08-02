/**
 * Minimax AI Engine for Web Chess Master
 * Features Alpha-Beta Pruning, Positional Matrices, and 3 Difficulty Settings.
 */

const PIECE_VALUES = { P: 100, N: 320, B: 330, R: 500, Q: 900, K: 20000 };

const PAWN_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5,  5, 10, 25, 25, 10,  5,  5],
    [0,  0,  0, 20, 20,  0,  0,  0],
    [5, -5,-10,  0,  0,-10, -5,  5],
    [5, 10, 10,-20,-20, 10, 10,  5],
    [0,  0,  0,  0,  0,  0,  0,  0]
];

const KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
];

const BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
];

const ROOK_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0]
];

const QUEEN_TABLE = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
];

class AIBot {
    constructor(difficulty = 'Medium') {
        this.difficulty = difficulty;
    }

    setDifficulty(difficulty) {
        this.difficulty = difficulty;
    }

    selectMove(engine) {
        const validMoves = engine.getValidMoves();
        if (validMoves.length === 0) return null;

        if (this.difficulty === 'Easy') {
            // Pick randomly from top moves
            if (Math.random() < 0.3) {
                return validMoves[Math.floor(Math.random() * validMoves.length)];
            }
            return this.getBestMove(engine, 1, false);
        } else if (this.difficulty === 'Medium') {
            return this.getBestMove(engine, 2, true);
        } else {
            // Hard - Depth 3
            return this.getBestMove(engine, 3, true);
        }
    }

    getBestMove(engine, depth, useAlphaBeta) {
        const validMoves = engine.getValidMoves();
        if (validMoves.length === 0) return null;

        // Shuffle moves slightly for variety
        validMoves.sort(() => Math.random() - 0.5);

        let bestMove = validMoves[0];
        let bestValue = engine.whiteToMove ? -Infinity : Infinity;
        let alpha = -Infinity;
        let beta = Infinity;

        for (const move of validMoves) {
            engine.makeMove(move);
            const boardValue = this.minimax(engine, depth - 1, alpha, beta, !engine.whiteToMove);
            engine.undoMove();

            if (engine.whiteToMove) {
                if (boardValue > bestValue) {
                    bestValue = boardValue;
                    bestMove = move;
                }
                if (useAlphaBeta) alpha = Math.max(alpha, bestValue);
            } else {
                if (boardValue < bestValue) {
                    bestValue = boardValue;
                    bestMove = move;
                }
                if (useAlphaBeta) beta = Math.min(beta, bestValue);
            }
        }

        return bestMove;
    }

    minimax(engine, depth, alpha, beta, isMaximizing) {
        if (depth === 0) {
            return this.evaluateBoard(engine);
        }

        const validMoves = engine.getValidMoves();
        if (validMoves.length === 0) {
            if (engine.inCheck()) {
                return isMaximizing ? -99999 + (4 - depth) : 99999 - (4 - depth);
            }
            return 0; // Stalemate
        }

        if (isMaximizing) {
            let maxEval = -Infinity;
            for (const move of validMoves) {
                engine.makeMove(move);
                const evalVal = this.minimax(engine, depth - 1, alpha, beta, false);
                engine.undoMove();
                maxEval = Math.max(maxEval, evalVal);
                alpha = Math.max(alpha, evalVal);
                if (beta <= alpha) break;
            }
            return maxEval;
        } else {
            let minEval = Infinity;
            for (const move of validMoves) {
                engine.makeMove(move);
                const evalVal = this.minimax(engine, depth - 1, alpha, beta, true);
                engine.undoMove();
                minEval = Math.min(minEval, evalVal);
                beta = Math.min(beta, evalVal);
                if (beta <= alpha) break;
            }
            return minEval;
        }
    }

    evaluateBoard(engine) {
        let totalScore = 0;

        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const piece = engine.board[r][c];
                if (piece !== '--') {
                    const color = piece[0];
                    const type = piece[1];
                    let val = PIECE_VALUES[type] || 0;

                    let posWeight = 0;
                    if (type === 'P') posWeight = color === 'w' ? PAWN_TABLE[r][c] : PAWN_TABLE[7 - r][c];
                    else if (type === 'N') posWeight = KNIGHT_TABLE[r][c];
                    else if (type === 'B') posWeight = BISHOP_TABLE[r][c];
                    else if (type === 'R') posWeight = ROOK_TABLE[r][c];
                    else if (type === 'Q') posWeight = QUEEN_TABLE[r][c];

                    const totalPieceVal = val + posWeight;
                    if (color === 'w') {
                        totalScore += totalPieceVal;
                    } else {
                        totalScore -= totalPieceVal;
                    }
                }
            }
        }

        return totalScore;
    }
}

window.AIBot = AIBot;
