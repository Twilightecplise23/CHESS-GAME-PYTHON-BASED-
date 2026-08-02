from chess_engine import GameState, Move
from ai_engine import AIBot

def run_tests():
    print("Testing Chess Engine...")

    # Test 1: Initial setup
    gs = GameState()
    assert len(gs.board) == 8
    assert len(gs.board[0]) == 8
    print("[OK] Initial board setup verified.")

    # Test 2: Move generation from starting position
    moves = gs.get_valid_moves()
    assert len(moves) == 20, f"Expected 20 starting moves, got {len(moves)}"
    print("[OK] 20 starting moves generated successfully.")

    # Test 3: Make move e4
    e4_move = Move((6, 4), (4, 4), gs.board)
    gs.make_move(e4_move)
    assert gs.board[4][4] == 'wP'
    assert gs.board[6][4] is None
    assert not gs.white_to_move
    print("[OK] Move e4 executed successfully.")

    # Test 4: Black move e5
    e5_move = Move((1, 4), (3, 4), gs.board)
    gs.make_move(e5_move)
    assert gs.board[3][4] == 'bP'
    print("[OK] Move e5 executed successfully.")

    # Test 5: Undo moves
    gs.undo_move()
    assert gs.board[3][4] is None
    assert gs.board[1][4] == 'bP'
    gs.undo_move()
    assert gs.board[4][4] is None
    assert gs.board[6][4] == 'wP'
    assert gs.white_to_move
    print("[OK] Move undo verified successfully.")

    # Test 6: AI Bot decision
    bot = AIBot(difficulty='Medium')
    valid_moves = gs.get_valid_moves()
    ai_move = bot.select_move(gs, valid_moves)
    assert ai_move is not None
    assert ai_move in valid_moves
    print(f"[OK] AI Bot selected move: {ai_move.get_chess_notation()}")

    print("\nALL ENGINE TESTS PASSED CLEANLY!")

if __name__ == '__main__':
    run_tests()
