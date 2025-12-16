import React from 'react';

const SudokuGrid = ({ grid, onCellChange, readOnly = false, originalGrid = null, isSolved = false }) => {
  const handleChange = (row, col, value) => {
    if (readOnly) return;
    
    // Handle empty input
    if (value === '' || value === ' ') {
      onCellChange(row, col, 0);
      return;
    }

    const num = parseInt(value);
    if (!isNaN(num) && num >= 1 && num <= 9) {
      onCellChange(row, col, num);
    }
  };

  return (
    <div className="inline-block bg-gray-800 p-2 rounded-xl shadow-2xl border border-gray-700">
      <div className="flex flex-col gap-0.5 bg-gray-600 border-5 border-gray-600 rounded-sm">
        {grid.map((row, rowIndex) =>
          <div key={rowIndex} className="flex gap-0.5">
            {row.map((cell, colIndex) => {
              const isRightBorder = (colIndex + 1) % 3 === 0 && colIndex !== 8;
              const isBottomBorder = (rowIndex + 1) % 3 === 0 && rowIndex !== 8;

              // Determine cell style
              let cellStyle = 'bg-gray-900 text-white'; // Default empty/input
              
              if (isSolved && originalGrid) {
                if (originalGrid[rowIndex][colIndex] !== 0) {
                    cellStyle = 'bg-gray-800 text-gray-400 font-bold'; // Original fixed
                } else {
                    cellStyle = 'bg-green-900/40 text-green-400 font-bold animate-pulse'; // Solved
                }
              } else if (cell !== 0) {
                  cellStyle = 'bg-gray-800 text-blue-300 font-semibold'; // User input
              }

              return (
                <input
                  key={`${rowIndex}-${colIndex}`}
                  type="text"
                  inputMode="numeric"
                  maxLength="1"
                  value={cell === 0 ? '' : cell}
                  onChange={(e) => handleChange(rowIndex, colIndex, e.target.value)}
                  readOnly={readOnly}
                  className={`
                    w-8 h-8 sm:w-12 sm:h-12 text-center text-lg sm:text-2xl
                    focus:outline-none focus:bg-blue-900/50 focus:text-white
                    transition-colors duration-200
                    ${cellStyle}
                    ${isRightBorder ? 'mr-1' : ''}
                    ${isBottomBorder ? 'mb-1' : ''}
                    ${readOnly ? 'cursor-default' : 'cursor-text hover:bg-gray-700'}
                  `}
                />
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default SudokuGrid;
