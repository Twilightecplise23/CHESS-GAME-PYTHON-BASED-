/**
 * Full-featured JavaScript Chess Engine
 * Handles move generation, validation, state tracking, SAN notation, and move history.
 */

class Move {
    constructor(startRow, startCol, endRow, endCol, board, isEnPassant = false, isCastle = false, promotionChoice = 'Q') {
        this.startRow = startRow;
        this.startCol = startCol;
        this.endRow = endRow;
        this.endCol = endCol;
        this.pieceMoved = board[startRow][startCol];
        this.pieceCaptured = isEnPassant 
            ? (this.pieceMoved[0] === 'w' ? 'bP' : 'wP')
            : board[endRow][endCol];
        this.isEnPassant = isEnPassant;
        this.isCastle = isCastle;
        this.isPawnPromotion = (this.pieceMoved && this.pieceMoved[1] === 'P' && (endRow === 0 || endRow === 7));
        this.promotionChoice = promotionChoice;
        this.san = '';
    }

    equals(other) {
        return other && 
               this.startRow === other.startRow && 
               this.startCol === other.startCol && 
               this.endRow === other.endRow && 
               this.endCol === other.endCol;
    }
}

class ChessEngine {
    constructor() {
        this.reset();
    }

    reset() {
        this.board = [
            ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR'],
            ['bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP'],
            ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR']
        ];
        this.whiteToMove = true;
        this.moveLog = [];
        this.whiteKingLocation = [7, 4];
        this.blackKingLocation = [0, 4];
        
        this.currentCastlingRights = {
            wks: true, wqs: true,
            bks: true, bqs: true
        };
        this.castleRightsLog = [{ ...this.currentCastlingRights }];
        
        this.enPassantPossible = null; // (row, col) tuple
        this.enPassantLog = [null];

        this.capturedPieces = { w: [], b: [] }; // Pieces captured BY white and BY black
        this.halfMoveClock = 0;
    }

    makeMove(move) {
        // Update board
        this.board[move.startRow][move.startCol] = '--';
        this.board[move.endRow][move.endCol] = move.pieceMoved;

        // Update King Location
        if (move.pieceMoved === 'wK') this.whiteKingLocation = [move.endRow, move.endCol];
        if (move.pieceMoved === 'bK') this.blackKingLocation = [move.endRow, move.endCol];

        // Track captured piece
        if (move.pieceCaptured && move.pieceCaptured !== '--') {
            const captor = move.pieceMoved[0];
            this.capturedPieces[captor].push(move.pieceCaptured);
        }

        // Handle Pawn Promotion
        if (move.isPawnPromotion) {
            this.board[move.endRow][move.endCol] = move.pieceMoved[0] + move.promotionChoice;
        }

        // Handle En Passant Capture
        if (move.isEnPassant) {
            const epRow = move.pieceMoved[0] === 'w' ? move.endRow + 1 : move.endRow - 1;
            this.board[epRow][move.endCol] = '--';
        }

        // Update En Passant Target
        if (move.pieceMoved[1] === 'P' && Math.abs(move.startRow - move.endRow) === 2) {
            this.enPassantPossible = [(move.startRow + move.endRow) / 2, move.startCol];
        } else {
            this.enPassantPossible = null;
        }
        this.enPassantLog.push(this.enPassantPossible ? [...this.enPassantPossible] : null);

        // Handle Castling Move
        if (move.isCastle) {
            if (move.endCol - move.startCol === 2) { // Kingside
                this.board[move.endRow][move.endCol - 1] = this.board[move.endRow][7];
                this.board[move.endRow][7] = '--';
            } else { // Queenside
                this.board[move.endRow][move.endCol + 1] = this.board[move.endRow][0];
                this.board[move.endRow][0] = '--';
            }
        }

        // Update Castling Rights
        this.updateCastlingRights(move);
        this.castleRightsLog.push({ ...this.currentCastlingRights });

        // Generate SAN notation string before switching turns
        move.san = this.generateSAN(move);

        // Switch Turn
        this.whiteToMove = !this.whiteToMove;
        this.moveLog.push(move);
    }

    undoMove() {
        if (this.moveLog.length === 0) return null;

        const move = this.moveLog.pop();
        this.board[move.startRow][move.startCol] = move.pieceMoved;
        this.board[move.endRow][move.endCol] = move.pieceCaptured && !move.isEnPassant ? move.pieceCaptured : '--';

        // Revert King position
        if (move.pieceMoved === 'wK') this.whiteKingLocation = [move.startRow, move.startCol];
        if (move.pieceMoved === 'bK') this.blackKingLocation = [move.startRow, move.startCol];

        // Revert En Passant
        if (move.isEnPassant) {
            this.board[move.endRow][move.endCol] = '--';
            const epRow = move.pieceMoved[0] === 'w' ? move.endRow + 1 : move.endRow - 1;
            this.board[epRow][move.endCol] = move.pieceMoved[0] === 'w' ? 'bP' : 'wP';
        }

        // Remove from captured list
        if (move.pieceCaptured && move.pieceCaptured !== '--') {
            const captor = move.pieceMoved[0];
            this.capturedPieces[captor].pop();
        }

        // Revert Castling
        if (move.isCastle) {
            if (move.endCol - move.startCol === 2) { // Kingside
                this.board[move.endRow][7] = this.board[move.endRow][move.endCol - 1];
                this.board[move.endRow][move.endCol - 1] = '--';
            } else { // Queenside
                this.board[move.endRow][0] = this.board[move.endRow][move.endCol + 1];
                this.board[move.endRow][move.endCol + 1] = '--';
            }
        }

        // Revert Logs
        this.castleRightsLog.pop();
        this.currentCastlingRights = { ...this.castleRightsLog[this.castleRightsLog.length - 1] };

        this.enPassantLog.pop();
        this.enPassantPossible = this.enPassantLog[this.enPassantLog.length - 1];

        this.whiteToMove = !this.whiteToMove;
        return move;
    }

    updateCastlingRights(move) {
        if (move.pieceMoved === 'wK') {
            this.currentCastlingRights.wks = false;
            this.currentCastlingRights.wqs = false;
        } else if (move.pieceMoved === 'bK') {
            this.currentCastlingRights.bks = false;
            this.currentCastlingRights.bqs = false;
        } else if (move.pieceMoved === 'wR') {
            if (move.startRow === 7 && move.startCol === 0) this.currentCastlingRights.wqs = false;
            if (move.startRow === 7 && move.startCol === 7) this.currentCastlingRights.wks = false;
        } else if (move.pieceMoved === 'bR') {
            if (move.startRow === 0 && move.startCol === 0) this.currentCastlingRights.bqs = false;
            if (move.startRow === 0 && move.startCol === 7) this.currentCastlingRights.bks = false;
        }

        // If a rook was captured in its home square
        if (move.pieceCaptured === 'wR') {
            if (move.endRow === 7 && move.endCol === 0) this.currentCastlingRights.wqs = false;
            if (move.endRow === 7 && move.endCol === 7) this.currentCastlingRights.wks = false;
        } else if (move.pieceCaptured === 'bR') {
            if (move.endRow === 0 && move.endCol === 0) this.currentCastlingRights.bqs = false;
            if (move.endRow === 0 && move.endCol === 7) this.currentCastlingRights.bks = false;
        }
    }

    getValidMoves() {
        const tempEp = this.enPassantPossible;
        const tempCastle = { ...this.currentCastlingRights };

        const moves = this.getAllPossibleMoves();

        // Castling moves
        if (this.whiteToMove) {
            this.getCastleMoves(this.whiteKingLocation[0], this.whiteKingLocation[1], moves);
        } else {
            this.getCastleMoves(this.blackKingLocation[0], this.blackKingLocation[1], moves);
        }

        // Filter out illegal moves that leave King in check
        const validMoves = [];
        for (let i = 0; i < moves.length; i++) {
            const move = moves[i];
            this.makeMove(move);
            this.whiteToMove = !this.whiteToMove; // Switch back to test current turn king safety
            if (!this.inCheck()) {
                validMoves.push(move);
            }
            this.whiteToMove = !this.whiteToMove;
            this.undoMove();
        }

        this.enPassantPossible = tempEp;
        this.currentCastlingRights = tempCastle;
        return validMoves;
    }

    inCheck() {
        if (this.whiteToMove) {
            return this.squareUnderAttack(this.whiteKingLocation[0], this.whiteKingLocation[1]);
        } else {
            return this.squareUnderAttack(this.blackKingLocation[0], this.blackKingLocation[1]);
        }
    }

    squareUnderAttack(r, c) {
        this.whiteToMove = !this.whiteToMove;
        const opponentMoves = this.getAllPossibleMoves();
        this.whiteToMove = !this.whiteToMove;

        for (const move of opponentMoves) {
            if (move.endRow === r && move.endCol === c) {
                return true;
            }
        }
        return false;
    }

    getAllPossibleMoves() {
        const moves = [];
        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const turn = this.board[r][c][0];
                if ((turn === 'w' && this.whiteToMove) || (turn === 'b' && !this.whiteToMove)) {
                    const piece = this.board[r][c][1];
                    switch (piece) {
                        case 'P': this.getPawnMoves(r, c, moves); break;
                        case 'R': this.getRookMoves(r, c, moves); break;
                        case 'N': this.getKnightMoves(r, c, moves); break;
                        case 'B': this.getBishopMoves(r, c, moves); break;
                        case 'Q': this.getQueenMoves(r, c, moves); break;
                        case 'K': this.getKingMoves(r, c, moves); break;
                    }
                }
            }
        }
        return moves;
    }

    getPawnMoves(r, c, moves) {
        const pieceColor = this.board[r][c][0];
        const moveAmount = pieceColor === 'w' ? -1 : 1;
        const startRow = pieceColor === 'w' ? 6 : 1;

        // 1-step forward
        if (r + moveAmount >= 0 && r + moveAmount < 8 && this.board[r + moveAmount][c] === '--') {
            moves.push(new Move(r, c, r + moveAmount, c, this.board));
            // 2-step forward
            if (r === startRow && this.board[r + 2 * moveAmount][c] === '--') {
                moves.push(new Move(r, c, r + 2 * moveAmount, c, this.board));
            }
        }

        // Captures left & right
        for (const dc of [-1, 1]) {
            if (c + dc >= 0 && c + dc < 8) {
                const targetRow = r + moveAmount;
                if (targetRow >= 0 && targetRow < 8) {
                    const target = this.board[targetRow][c + dc];
                    if (target !== '--' && target[0] !== pieceColor) {
                        moves.push(new Move(r, c, targetRow, c + dc, this.board));
                    } else if (this.enPassantPossible && this.enPassantPossible[0] === targetRow && this.enPassantPossible[1] === c + dc) {
                        moves.push(new Move(r, c, targetRow, c + dc, this.board, true));
                    }
                }
            }
        }
    }

    getRookMoves(r, c, moves) {
        const directions = [[-1, 0], [1, 0], [0, -1], [0, 1]];
        const enemyColor = this.whiteToMove ? 'b' : 'w';
        for (const [dr, dc] of directions) {
            for (let i = 1; i < 8; i++) {
                const endR = r + dr * i;
                const endC = c + dc * i;
                if (endR >= 0 && endR < 8 && endC >= 0 && endC < 8) {
                    const target = this.board[endR][endC];
                    if (target === '--') {
                        moves.push(new Move(r, c, endR, endC, this.board));
                    } else if (target[0] === enemyColor) {
                        moves.push(new Move(r, c, endR, endC, this.board));
                        break;
                    } else {
                        break;
                    }
                } else break;
            }
        }
    }

    getKnightMoves(r, c, moves) {
        const knightMoves = [[-2, -1], [-2, 1], [-1, -2], [-1, 2], [1, -2], [1, 2], [2, -1], [2, 1]];
        const allyColor = this.whiteToMove ? 'w' : 'b';
        for (const [dr, dc] of knightMoves) {
            const endR = r + dr;
            const endC = c + dc;
            if (endR >= 0 && endR < 8 && endC >= 0 && endC < 8) {
                const target = this.board[endR][endC];
                if (target[0] !== allyColor) {
                    moves.push(new Move(r, c, endR, endC, this.board));
                }
            }
        }
    }

    getBishopMoves(r, c, moves) {
        const directions = [[-1, -1], [-1, 1], [1, -1], [1, 1]];
        const enemyColor = this.whiteToMove ? 'b' : 'w';
        for (const [dr, dc] of directions) {
            for (let i = 1; i < 8; i++) {
                const endR = r + dr * i;
                const endC = c + dc * i;
                if (endR >= 0 && endR < 8 && endC >= 0 && endC < 8) {
                    const target = this.board[endR][endC];
                    if (target === '--') {
                        moves.push(new Move(r, c, endR, endC, this.board));
                    } else if (target[0] === enemyColor) {
                        moves.push(new Move(r, c, endR, endC, this.board));
                        break;
                    } else {
                        break;
                    }
                } else break;
            }
        }
    }

    getQueenMoves(r, c, moves) {
        this.getRookMoves(r, c, moves);
        this.getBishopMoves(r, c, moves);
    }

    getKingMoves(r, c, moves) {
        const kingMoves = [[-1, -1], [-1, 0], [-1, 1], [0, -1], [0, 1], [1, -1], [1, 0], [1, 1]];
        const allyColor = this.whiteToMove ? 'w' : 'b';
        for (const [dr, dc] of kingMoves) {
            const endR = r + dr;
            const endC = c + dc;
            if (endR >= 0 && endR < 8 && endC >= 0 && endC < 8) {
                const target = this.board[endR][endC];
                if (target[0] !== allyColor) {
                    moves.push(new Move(r, c, endR, endC, this.board));
                }
            }
        }
    }

    getCastleMoves(r, c, moves) {
        if (this.squareUnderAttack(r, c)) return;

        if ((this.whiteToMove && this.currentCastlingRights.wks) || (!this.whiteToMove && this.currentCastlingRights.bks)) {
            this.getKingsideCastleMoves(r, c, moves);
        }
        if ((this.whiteToMove && this.currentCastlingRights.wqs) || (!this.whiteToMove && this.currentCastlingRights.bqs)) {
            this.getQueensideCastleMoves(r, c, moves);
        }
    }

    getKingsideCastleMoves(r, c, moves) {
        if (this.board[r][c + 1] === '--' && this.board[r][c + 2] === '--') {
            if (!this.squareUnderAttack(r, c + 1) && !this.squareUnderAttack(r, c + 2)) {
                moves.push(new Move(r, c, r, c + 2, this.board, false, true));
            }
        }
    }

    getQueensideCastleMoves(r, c, moves) {
        if (this.board[r][c - 1] === '--' && this.board[r][c - 2] === '--' && this.board[r][c - 3] === '--') {
            if (!this.squareUnderAttack(r, c - 1) && !this.squareUnderAttack(r, c - 2)) {
                moves.push(new Move(r, c, r, c - 2, this.board, false, true));
            }
        }
    }

    generateSAN(move) {
        if (move.isCastle) {
            return move.endCol > move.startCol ? 'O-O' : 'O-O-O';
        }

        const files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'];
        const ranks = ['8', '7', '6', '5', '4', '3', '2', '1'];
        const pieceType = move.pieceMoved[1];
        let san = '';

        if (pieceType !== 'P') {
            san += pieceType;
        } else if (move.pieceCaptured && move.pieceCaptured !== '--') {
            san += files[move.startCol];
        }

        if (move.pieceCaptured && move.pieceCaptured !== '--') {
            san += 'x';
        }

        san += files[move.endCol] + ranks[move.endRow];

        if (move.isPawnPromotion) {
            san += '=' + move.promotionChoice;
        }

        return san;
    }

    getMaterialScore() {
        const values = { P: 1, N: 3, B: 3, R: 5, Q: 9, K: 0 };
        let whiteScore = 0;
        let blackScore = 0;

        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const piece = this.board[r][c];
                if (piece !== '--') {
                    const val = values[piece[1]] || 0;
                    if (piece[0] === 'w') whiteScore += val;
                    else blackScore += val;
                }
            }
        }
        return { white: whiteScore, black: blackScore, diff: whiteScore - blackScore };
    }
}

window.ChessEngine = ChessEngine;
window.Move = Move;
