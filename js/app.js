/**
 * UI Controller & Event Handler for Chess Master (Chess.com Style)
 */

class AppController {
    constructor() {
        this.engine = new ChessEngine();
        this.ai = new AIBot('Medium');
        this.sound = window.soundManager;

        this.selectedSquare = null; // [r, c]
        this.validMoves = [];
        this.flipped = false;
        
        this.gameMode = 'vs_ai'; // 'vs_ai' or 'pvp'
        this.humanColor = 'w';
        this.timeControl = 300; // seconds
        
        this.whiteTime = 300;
        this.blackTime = 300;
        this.timerInterval = null;
        this.gameOver = false;

        this.pendingPromotionMove = null;

        // Piece Symbols Mapping
        this.pieceSymbols = {
            'wK': '♔', 'wQ': '♕', 'wR': '♖', 'wB': '♗', 'wN': '♘', 'wP': '♙',
            'bK': '♚', 'bQ': '♛', 'bR': '♜', 'bB': '♝', 'bN': '♞', 'bP': '♟'
        };

        this.initDOM();
        this.bindEvents();
        this.startNewGame();
    }

    initDOM() {
        this.dom = {
            chessboard: document.getElementById('chessboard'),
            
            topBar: document.getElementById('top-player-bar'),
            bottomBar: document.getElementById('bottom-player-bar'),

            topAvatar: document.getElementById('top-avatar'),
            topName: document.getElementById('top-player-name'),
            topRating: document.getElementById('top-player-rating'),
            topCaptured: document.getElementById('top-captured-pieces'),
            topDiff: document.getElementById('top-material-diff'),
            topTimer: document.getElementById('top-timer'),

            bottomName: document.getElementById('bottom-player-name'),
            bottomCaptured: document.getElementById('bottom-captured-pieces'),
            bottomDiff: document.getElementById('bottom-material-diff'),
            bottomTimer: document.getElementById('bottom-timer'),

            historyTbody: document.getElementById('history-tbody'),
            moveCount: document.getElementById('move-count'),
            gameModeBadge: document.getElementById('game-mode-badge'),

            selectMode: document.getElementById('select-mode'),
            selectDiff: document.getElementById('select-diff'),
            selectTime: document.getElementById('select-time'),
            groupDiff: document.getElementById('group-difficulty'),

            btnUndo: document.getElementById('btn-undo'),
            btnHint: document.getElementById('btn-hint'),
            btnRestart: document.getElementById('btn-restart-game'),
            btnFlip: document.getElementById('btn-flip-board'),
            btnSound: document.getElementById('btn-sound-toggle'),
            soundIcon: document.getElementById('sound-icon'),

            btnThemePicker: document.getElementById('btn-theme-picker'),
            themeMenu: document.getElementById('theme-menu'),

            promotionModal: document.getElementById('promotion-modal'),
            gameoverModal: document.getElementById('gameover-modal'),
            gameoverTitle: document.getElementById('gameover-title'),
            gameoverReason: document.getElementById('gameover-reason'),
            btnModalRestart: document.getElementById('btn-modal-restart'),
            btnModalUndo: document.getElementById('btn-modal-undo')
        };
    }

    bindEvents() {
        // Theme Dropdown Toggle
        this.dom.btnThemePicker.addEventListener('click', (e) => {
            e.stopPropagation();
            this.dom.themeMenu.classList.toggle('show');
        });

        document.addEventListener('click', () => {
            this.dom.themeMenu.classList.remove('show');
        });

        // Theme Item Selection
        this.dom.themeMenu.querySelectorAll('.dropdown-item').forEach(item => {
            item.addEventListener('click', (e) => {
                const theme = e.target.dataset.theme;
                document.body.className = `theme-${theme}`;
                this.dom.themeMenu.querySelectorAll('.dropdown-item').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
            });
        });

        // Sound Toggle
        this.dom.btnSound.addEventListener('click', () => {
            const isMuted = this.sound.toggleMute();
            if (isMuted) {
                this.dom.soundIcon.innerHTML = `
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                        <line x1="23" y1="9" x2="17" y2="15"></line>
                        <line x1="17" y1="9" x2="23" y2="15"></line>
                    </svg>`;
            } else {
                this.dom.soundIcon.innerHTML = `
                    <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                        <path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                    </svg>`;
            }
        });

        // Flip Board
        this.dom.btnFlip.addEventListener('click', () => {
            this.flipped = !this.flipped;
            this.renderBoard();
            this.updatePlayerCards();
        });

        // Restart Game
        this.dom.btnRestart.addEventListener('click', () => this.startNewGame());
        this.dom.btnModalRestart.addEventListener('click', () => {
            this.dom.gameoverModal.classList.add('hidden');
            this.startNewGame();
        });

        // Undo Move
        this.dom.btnUndo.addEventListener('click', () => this.handleUndo());
        this.dom.btnModalUndo.addEventListener('click', () => {
            this.dom.gameoverModal.classList.add('hidden');
            this.handleUndo();
        });

        // Get Hint
        this.dom.btnHint.addEventListener('click', () => this.handleHint());

        // Mode & Settings Change
        this.dom.selectMode.addEventListener('change', (e) => {
            this.gameMode = e.target.value;
            this.dom.groupDiff.style.display = this.gameMode === 'vs_ai' ? 'block' : 'none';
            this.updatePlayerLabels();
            this.updateBadge();
            this.startNewGame();
        });

        this.dom.selectDiff.addEventListener('change', (e) => {
            this.ai.setDifficulty(e.target.value);
            this.updatePlayerLabels();
            this.updateBadge();
        });

        this.dom.selectTime.addEventListener('change', (e) => {
            this.timeControl = parseInt(e.target.value);
            this.startNewGame();
        });

        // Promotion choices click
        document.querySelectorAll('.promo-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const choice = e.currentTarget.dataset.piece;
                this.completePromotion(choice);
            });
        });
    }

    updatePlayerLabels() {
        const ratingMap = { 'Easy': '1000', 'Medium': '1500', 'Hard': '2000' };
        if (this.gameMode === 'vs_ai') {
            this.dom.topName.textContent = 'Chess Bot';
            this.dom.topRating.textContent = `(${ratingMap[this.ai.difficulty] || '1500'})`;
            this.dom.topAvatar.innerHTML = `
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect>
                    <rect x="9" y="9" width="6" height="6"></rect>
                    <line x1="9" y1="1" x2="9" y2="4"></line>
                    <line x1="15" y1="1" x2="15" y2="4"></line>
                    <line x1="9" y1="20" x2="9" y2="23"></line>
                    <line x1="15" y1="20" x2="15" y2="23"></line>
                    <line x1="20" y1="9" x2="23" y2="9"></line>
                    <line x1="20" y1="15" x2="23" y2="15"></line>
                    <line x1="1" y1="9" x2="4" y2="9"></line>
                    <line x1="1" y1="15" x2="4" y2="15"></line>
                </svg>`;
        } else {
            this.dom.topName.textContent = 'Player 2';
            this.dom.topRating.textContent = '(1200)';
            this.dom.topAvatar.innerHTML = `
                <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                    <circle cx="12" cy="7" r="4"></circle>
                </svg>`;
        }
    }

    updateBadge() {
        const ratingMap = { 'Easy': '1000', 'Medium': '1500', 'Hard': '2000' };
        if (this.gameMode === 'vs_ai') {
            this.dom.gameModeBadge.textContent = `VS AI Bot (${ratingMap[this.ai.difficulty] || '1500'})`;
        } else {
            this.dom.gameModeBadge.textContent = 'Pass & Play (Local 2P)';
        }
    }

    startNewGame() {
        this.engine.reset();
        this.selectedSquare = null;
        this.validMoves = this.engine.getValidMoves();
        this.gameOver = false;
        this.pendingPromotionMove = null;

        this.whiteTime = this.timeControl;
        this.blackTime = this.timeControl;
        
        clearInterval(this.timerInterval);
        if (this.timeControl > 0) {
            this.timerInterval = setInterval(() => this.tickTimer(), 1000);
        }

        this.renderAll();
    }

    tickTimer() {
        if (this.gameOver) return;

        if (this.engine.whiteToMove) {
            this.whiteTime = Math.max(0, this.whiteTime - 1);
            if (this.whiteTime === 0) {
                this.triggerGameOver('Black wins on time!');
            }
        } else {
            this.blackTime = Math.max(0, this.blackTime - 1);
            if (this.blackTime === 0) {
                this.triggerGameOver('White wins on time!');
            }
        }

        this.updateTimersDisplay();
    }

    updateTimersDisplay() {
        const format = (s) => {
            if (s === 0 && this.timeControl === 0) return '∞';
            const m = Math.floor(s / 60);
            const sec = s % 60;
            return `${m.toString().padStart(2, '0')}:${sec.toString().padStart(2, '0')}`;
        };

        const wStr = format(this.whiteTime);
        const bStr = format(this.blackTime);

        if (!this.flipped) {
            this.dom.bottomTimer.textContent = wStr;
            this.dom.topTimer.textContent = bStr;
            this.dom.bottomTimer.classList.toggle('low-time', this.whiteTime > 0 && this.whiteTime <= 30);
            this.dom.topTimer.classList.toggle('low-time', this.blackTime > 0 && this.blackTime <= 30);
        } else {
            this.dom.bottomTimer.textContent = bStr;
            this.dom.topTimer.textContent = wStr;
            this.dom.bottomTimer.classList.toggle('low-time', this.blackTime > 0 && this.blackTime <= 30);
            this.dom.topTimer.classList.toggle('low-time', this.whiteTime > 0 && this.whiteTime <= 30);
        }
    }

    renderAll() {
        this.renderBoard();
        this.updateTimersDisplay();
        this.updatePlayerCards();
        this.updateCapturedPieces();
        this.updateHistoryTable();
    }

    renderBoard() {
        const boardEl = this.dom.chessboard;
        boardEl.innerHTML = '';

        const lastMove = this.engine.moveLog.length > 0 ? this.engine.moveLog[this.engine.moveLog.length - 1] : null;
        let kingInCheckSq = null;

        if (this.engine.inCheck()) {
            kingInCheckSq = this.engine.whiteToMove ? this.engine.whiteKingLocation : this.engine.blackKingLocation;
        }

        const files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'];
        const ranks = ['8', '7', '6', '5', '4', '3', '2', '1'];

        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const drawR = this.flipped ? 7 - r : r;
                const drawC = this.flipped ? 7 - c : c;
                const isLight = (drawR + drawC) % 2 === 0;

                const sqEl = document.createElement('div');
                sqEl.className = `square ${isLight ? 'light' : 'dark'}`;
                sqEl.dataset.row = drawR;
                sqEl.dataset.col = drawC;

                // Chess.com Square Coordinates (rank label on col 0, file label on row 7)
                if (c === 0) {
                    const rLabel = document.createElement('span');
                    rLabel.className = 'coord-label coord-rank';
                    rLabel.textContent = ranks[drawR];
                    sqEl.appendChild(rLabel);
                }
                if (r === 7) {
                    const fLabel = document.createElement('span');
                    fLabel.className = 'coord-label coord-file';
                    fLabel.textContent = files[drawC];
                    sqEl.appendChild(fLabel);
                }

                // Square Highlights
                if (this.selectedSquare && this.selectedSquare[0] === drawR && this.selectedSquare[1] === drawC) {
                    sqEl.classList.add('selected');
                }

                if (lastMove && ((lastMove.startRow === drawR && lastMove.startCol === drawC) || (lastMove.endRow === drawR && lastMove.endCol === drawC))) {
                    sqEl.classList.add('last-move');
                }

                if (kingInCheckSq && kingInCheckSq[0] === drawR && kingInCheckSq[1] === drawC) {
                    sqEl.classList.add('check');
                }

                // Move Target Highlights
                if (this.selectedSquare) {
                    const targetMove = this.validMoves.find(m => 
                        m.startRow === this.selectedSquare[0] && 
                        m.startCol === this.selectedSquare[1] && 
                        m.endRow === drawR && 
                        m.endCol === drawC
                    );

                    if (targetMove) {
                        if (targetMove.pieceCaptured && targetMove.pieceCaptured !== '--') {
                            const ring = document.createElement('div');
                            ring.className = 'capture-ring';
                            sqEl.appendChild(ring);
                        } else {
                            const dot = document.createElement('div');
                            dot.className = 'valid-dot';
                            sqEl.appendChild(dot);
                        }
                    }
                }

                // Piece Rendering
                const piece = this.engine.board[drawR][drawC];
                if (piece !== '--') {
                    const pieceEl = document.createElement('div');
                    pieceEl.className = `piece ${piece[0] === 'w' ? 'white-piece' : 'black-piece'}`;
                    pieceEl.textContent = this.pieceSymbols[piece] || '?';
                    pieceEl.setAttribute('draggable', 'true');
                    
                    pieceEl.addEventListener('dragstart', (e) => this.handleDragStart(e, drawR, drawC));
                    sqEl.appendChild(pieceEl);
                }

                sqEl.addEventListener('click', () => this.handleSquareClick(drawR, drawC));
                sqEl.addEventListener('dragover', (e) => e.preventDefault());
                sqEl.addEventListener('drop', (e) => this.handleDrop(e, drawR, drawC));

                boardEl.appendChild(sqEl);
            }
        }
    }

    handleSquareClick(r, c) {
        if (this.gameOver) return;

        const piece = this.engine.board[r][c];
        const isOwnPiece = piece !== '--' && ((piece[0] === 'w' && this.engine.whiteToMove) || (piece[0] === 'b' && !this.engine.whiteToMove));

        if (this.selectedSquare && this.selectedSquare[0] === r && this.selectedSquare[1] === c) {
            this.selectedSquare = null;
        } else if (isOwnPiece) {
            this.selectedSquare = [r, c];
        } else if (this.selectedSquare) {
            const move = this.validMoves.find(m => 
                m.startRow === this.selectedSquare[0] && 
                m.startCol === this.selectedSquare[1] && 
                m.endRow === r && 
                m.endCol === c
            );

            if (move) {
                this.executeMoveAttempt(move);
            }
            this.selectedSquare = null;
        }

        this.renderBoard();
    }

    handleDragStart(e, r, c) {
        if (this.gameOver) return;
        const piece = this.engine.board[r][c];
        const isOwnPiece = piece !== '--' && ((piece[0] === 'w' && this.engine.whiteToMove) || (piece[0] === 'b' && !this.engine.whiteToMove));

        if (isOwnPiece) {
            this.selectedSquare = [r, c];
            e.dataTransfer.setData('text/plain', JSON.stringify({ r, c }));
            this.renderBoard();
        }
    }

    handleDrop(e, endR, endC) {
        e.preventDefault();
        if (this.gameOver) return;

        const dataStr = e.dataTransfer.getData('text/plain');
        if (!dataStr) return;

        const { r: startR, c: startC } = JSON.parse(dataStr);
        const move = this.validMoves.find(m => 
            m.startRow === startR && 
            m.startCol === startC && 
            m.endRow === endR && 
            m.endCol === endC
        );

        if (move) {
            this.executeMoveAttempt(move);
        }
        this.selectedSquare = null;
        this.renderBoard();
    }

    executeMoveAttempt(move) {
        if (move.isPawnPromotion) {
            this.pendingPromotionMove = move;
            this.dom.promotionModal.classList.remove('hidden');
        } else {
            this.executeMove(move);
        }
    }

    completePromotion(choice) {
        if (this.pendingPromotionMove) {
            this.pendingPromotionMove.promotionChoice = choice;
            this.dom.promotionModal.classList.add('hidden');
            this.executeMove(this.pendingPromotionMove);
            this.pendingPromotionMove = null;
        }
    }

    executeMove(move) {
        const isCapture = move.pieceCaptured && move.pieceCaptured !== '--';
        const isCastle = move.isCastle;

        this.engine.makeMove(move);
        this.validMoves = this.engine.getValidMoves();

        // Audio Effects
        if (this.engine.inCheck()) {
            if (this.validMoves.length === 0) {
                this.sound.playGameOver();
                const winner = this.engine.whiteToMove ? 'Black' : 'White';
                this.triggerGameOver(`Checkmate! ${winner} Wins!`);
            } else {
                this.sound.playCheck();
            }
        } else if (this.validMoves.length === 0) {
            this.sound.playGameOver();
            this.triggerGameOver('Stalemate! Game Draw.');
        } else if (isCastle) {
            this.sound.playCastle();
        } else if (isCapture) {
            this.sound.playCapture();
        } else {
            this.sound.playMove();
        }

        this.renderAll();

        // AI Turn
        if (!this.gameOver && this.gameMode === 'vs_ai') {
            const isAITurn = (this.engine.whiteToMove && this.humanColor === 'b') || (!this.engine.whiteToMove && this.humanColor === 'w');
            if (isAITurn) {
                setTimeout(() => {
                    const aiMove = this.ai.selectMove(this.engine);
                    if (aiMove) {
                        this.executeMove(aiMove);
                    }
                }, 350);
            }
        }
    }

    handleUndo() {
        if (this.gameOver) {
            this.gameOver = false;
            this.dom.gameoverModal.classList.add('hidden');
        }

        if (this.gameMode === 'vs_ai') {
            this.engine.undoMove();
            this.engine.undoMove();
        } else {
            this.engine.undoMove();
        }

        this.selectedSquare = null;
        this.validMoves = this.engine.getValidMoves();
        this.renderAll();
    }

    handleHint() {
        if (this.gameOver || this.validMoves.length === 0) return;
        const hintMove = this.ai.getBestMove(this.engine, 2, true);
        if (hintMove) {
            this.selectedSquare = [hintMove.startRow, hintMove.startCol];
            this.renderBoard();
        }
    }

    triggerGameOver(reason) {
        this.gameOver = true;
        clearInterval(this.timerInterval);
        this.dom.gameoverReason.textContent = reason;
        this.dom.gameoverModal.classList.remove('hidden');
    }

    updatePlayerCards() {
        const whiteTurn = this.engine.whiteToMove;
        
        if (!this.flipped) {
            this.dom.bottomBar.classList.toggle('active-turn', whiteTurn);
            this.dom.topBar.classList.toggle('active-turn', !whiteTurn);
            this.dom.bottomTimer.classList.toggle('active-clock', whiteTurn);
            this.dom.topTimer.classList.toggle('active-clock', !whiteTurn);
        } else {
            this.dom.bottomBar.classList.toggle('active-turn', !whiteTurn);
            this.dom.topBar.classList.toggle('active-turn', whiteTurn);
            this.dom.bottomTimer.classList.toggle('active-clock', !whiteTurn);
            this.dom.topTimer.classList.toggle('active-clock', whiteTurn);
        }
    }

    updateCapturedPieces() {
        const whiteCaptures = this.engine.capturedPieces.w;
        const blackCaptures = this.engine.capturedPieces.b;

        const wStr = whiteCaptures.map(p => this.pieceSymbols[p]).join('');
        const bStr = blackCaptures.map(p => this.pieceSymbols[p]).join('');

        const { diff } = this.engine.getMaterialScore();
        const wDiff = diff > 0 ? `+${diff}` : '';
        const bDiff = diff < 0 ? `+${Math.abs(diff)}` : '';

        if (!this.flipped) {
            this.dom.bottomCaptured.textContent = whiteCaptures.length > 0 ? wStr : '';
            this.dom.bottomDiff.textContent = wDiff;
            this.dom.topCaptured.textContent = blackCaptures.length > 0 ? bStr : '';
            this.dom.topDiff.textContent = bDiff;
        } else {
            this.dom.bottomCaptured.textContent = blackCaptures.length > 0 ? bStr : '';
            this.dom.bottomDiff.textContent = bDiff;
            this.dom.topCaptured.textContent = whiteCaptures.length > 0 ? wStr : '';
            this.dom.topDiff.textContent = wDiff;
        }
    }

    updateHistoryTable() {
        const moves = this.engine.moveLog;
        this.dom.moveCount.textContent = `${moves.length} moves`;

        let html = '';
        let pairNum = 1;

        for (let i = 0; i < moves.length; i += 2) {
            const wSAN = moves[i].san;
            const bSAN = i + 1 < moves.length ? moves[i + 1].san : '';

            html += `
                <tr>
                    <td class="move-num">${pairNum}.</td>
                    <td class="move-san">${wSAN}</td>
                    <td class="move-san">${bSAN}</td>
                </tr>
            `;
            pairNum++;
        }

        this.dom.historyTbody.innerHTML = html;
        const container = this.dom.historyTbody.closest('.history-container');
        if (container) container.scrollTop = container.scrollHeight;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.app = new AppController();
});
