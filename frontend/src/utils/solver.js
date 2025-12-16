export const solveSudoku = (board) => {

  // Clone board
  const grid = board.map(row => [...row]);

  // Create sets for constraints
  const rows = Array.from({ length: 9 }, () => new Set());
  const cols = Array.from({ length: 9 }, () => new Set());
  const boxes = Array.from({ length: 9 }, () => new Set());

  // Initialize constraints
  for (let i = 0; i < 9; i++) {
    for (let j = 0; j < 9; j++) {
      const b = 3 * Math.floor(i / 3) + Math.floor(j / 3);
      const val = grid[i][j];
      if (val !== 0) {

        // Check for invalid board
        if (rows[i].has(val) || cols[j].has(val) || boxes[b].has(val)) {
          return null;
        }

        rows[i].add(val);
        cols[j].add(val);
        boxes[b].add(val);
      }
    }
  }

  // Find the empty cell with the fewest valid candidates
  const findBestCell = () => {
    let best = null;
    let bestCount = 10;

    for (let i = 0; i < 9; i++) {
      for (let j = 0; j < 9; j++) {
        if (grid[i][j] === 0) {
          const b = 3 * Math.floor(i / 3) + Math.floor(j / 3);
          let count = 0;

          for (let num = 1; num <= 9; num++) {
            if (
              !rows[i].has(num) &&
              !cols[j].has(num) &&
              !boxes[b].has(num)
            ) {
              count++;
            }
          }

          if (count < bestCount) {
            bestCount = count;
            best = { r: i, c: j, b: b };
          }
        }
      }
    }
    return best;
  };

  // Backtracking solver
  const solve = () => {
    const cell = findBestCell();
    if (!cell) return true;

    const { r, c, b } = cell;

    for (let num = 1; num <= 9; num++) {
      if (
        // Check constraints
        !rows[r].has(num) &&
        !cols[c].has(num) &&
        !boxes[b].has(num)
      ) {
        // Place value
        grid[r][c] = num;
        rows[r].add(num);
        cols[c].add(num);
        boxes[b].add(num);

        if (solve()) return true;

        // Backtrack
        grid[r][c] = 0;
        rows[r].delete(num);
        cols[c].delete(num);
        boxes[b].delete(num);
      }
    }

    return false;
  };

  return solve() ? grid : null;
};
