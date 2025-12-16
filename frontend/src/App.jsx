import React, { useState, useEffect } from 'react';

import { solveSudoku } from './utils/solver';
import ENV from "./env";
import SudokuGrid from './components/SudokuGrid';

const emptyGrid = Array(9).fill().map(() => Array(9).fill(0));

function App() {
  const [grid, setGrid] = useState(JSON.parse(JSON.stringify(emptyGrid)));
  const [originalGrid, setOriginalGrid] = useState(null);
  const [isSolved, setIsSolved] = useState(false);
  const [inputType, setInputType] = useState('text'); // 'text' or 'image'
  const [textInput, setTextInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [previewImage, setPreviewImage] = useState(null);

  const handleCellChange = (row, col, value) => {
    if (isSolved) return;
    const newGrid = [...grid];
    newGrid[row] = [...newGrid[row]]; // Copy row
    newGrid[row][col] = value;
    setGrid(newGrid);
    
    // Update text input to match grid
    const flat = newGrid.flat().join('').replace(/0/g, '.');
    setTextInput(flat);
  };

  const handleTextChange = (e) => {
    if (isSolved) return;
    const val = e.target.value;
    // Allow digits and dots/zeros for empty
    if (/^[0-9.]*$/.test(val) && val.length <= 81) {
      setTextInput(val);
      if (val.length === 81) {
        const newGrid = [];
        for (let i = 0; i < 9; i++) {
          const row = [];
          for (let j = 0; j < 9; j++) {
            const char = val[i * 9 + j];
            row.push(char === '.' ? 0 : parseInt(char) || 0);
          }
          newGrid.push(row);
        }
        setGrid(newGrid);
      }
    }
  };

  const handleImageUpload = async (e) => {
    if (isSolved) return;
    const file = e.target.files[0];
    if (!file) return;

    setPreviewImage(URL.createObjectURL(file));

    setLoading(true);
    setError('');
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(ENV.BACKEND_URL + '/predict', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Failed to process image');
      }

      const data = await response.json();
      if (data.prediction && data.prediction.length === 81) {
        // Update text input
        const flat = data.prediction.replace(/0/g, '.');
        setTextInput(flat);

        // Update grid
        const newGrid = [];
        for (let i = 0; i < 9; i++) {
          const row = [];
          for (let j = 0; j < 9; j++) {
            const char = flat[i * 9 + j] === '.' ? 0 : Number(flat[i * 9 + j]);
            row.push(char);
          }
          newGrid.push(row);
        }

        setGrid(newGrid);

      } else {
        throw new Error('Invalid response format');
      }
    } catch (err) {
      console.error(err);
      setError('Error processing image. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSolve = () => {
    if (isSolved) return;
    
    // Snapshot current grid as original to distinguish user input from solution
    const currentGridSnapshot = JSON.parse(JSON.stringify(grid));
    setOriginalGrid(currentGridSnapshot);

    const solved = solveSudoku(grid);
    if (solved) {
      setGrid(solved);
      setIsSolved(true);
      setShowSuccessModal(true);
      setError('');
    } else {
      setError('Unsolvable Sudoku! Please check your input.');
    }
  };

  const handleReset = () => {
    setGrid(JSON.parse(JSON.stringify(emptyGrid)));
    setOriginalGrid(null);
    setIsSolved(false);
    setTextInput('');
    setError('');
    setShowSuccessModal(false);
    setPreviewImage(null);
    // Reset file input if possible, but React makes it tricky without a ref. 
    // User can just click upload again.
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white font-sans flex flex-col items-center py-10 relative overflow-hidden">
      
      {/* Background decoration */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden z-0 pointer-events-none opacity-20">
         <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-600 rounded-full blur-[120px]"></div>
         <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-purple-600 rounded-full blur-[120px]"></div>
      </div>

      <header className="mb-8 text-center z-10">
        <h1 className="text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500 mb-2 drop-shadow-lg">
          Sudoku Solver
        </h1>
        <p className="text-gray-400 text-lg">Interactive AI-Powered Solver</p>
      </header>

      <main className="w-full max-w-5xl flex flex-col lg:flex-row gap-10 px-4 z-10 items-start justify-center">
        
        {/* Left Panel: Controls */}
        <section className="flex-1 w-full lg:max-w-md bg-gray-800/80 backdrop-blur-md p-6 rounded-2xl shadow-xl border border-gray-700 flex flex-col gap-6">
          
          <div>
            <h2 className="text-xl font-semibold text-blue-300 mb-4 border-b border-gray-700 pb-2">Input Method</h2>
            <div className="flex bg-gray-700/50 p-1 rounded-lg mb-4">
              <button
                onClick={() => setInputType('text')}
                disabled={isSolved}
                className={`flex-1 py-2 rounded-md transition-all font-medium ${inputType === 'text' ? 'bg-blue-600 text-white shadow-md' : 'text-gray-400 hover:text-white'}`}
              >
                Text Entry
              </button>
              <button
                onClick={() => setInputType('image')}
                disabled={isSolved}
                className={`flex-1 py-2 rounded-md transition-all font-medium ${inputType === 'image' ? 'bg-blue-600 text-white shadow-md' : 'text-gray-400 hover:text-white'}`}
              >
                Image Upload
              </button>
            </div>

            {inputType === 'text' ? (
              <div className="animate-fade-in">
                <label className="block text-sm text-gray-400 mb-2">Enter 81 digits (0 or . for empty):</label>
                <textarea
                  value={textInput}
                  onChange={handleTextChange}
                  disabled={isSolved}
                  className="w-full h-24 bg-gray-900 border border-gray-600 rounded-lg p-3 text-white font-mono text-sm tracking-widest focus:border-blue-500 focus:ring-1 focus:ring-blue-500 focus:outline-none resize-none disabled:opacity-50"
                  placeholder="003020600..."
                />
              </div>
            ) : (
              <div className="animate-fade-in">
                <label className="block text-sm text-gray-400 mb-2">Upload Sudoku Image:</label>
                <div className="relative group">
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleImageUpload}
                    disabled={isSolved}
                    className="block w-full text-sm text-gray-400
                      file:mr-4 file:py-2.5 file:px-4
                      file:rounded-lg file:border-0
                      file:text-sm file:font-semibold
                      file:bg-blue-600 file:text-white
                      file:cursor-pointer hover:file:bg-blue-500
                      cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed
                    "
                  />
                </div>
                {loading && (
                  <div className="mt-4 flex items-center justify-center text-blue-400">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing image...
                  </div>
                )}
                {previewImage && (
                  <div className="mt-4 flex items-center justify-left">
                    <img 
                      src={previewImage} 
                      alt="Uploaded Sudoku" 
                      className="max-w-full max-h-21 object-contain rounded-lg border border-gray-700 shadow-md"
                    />
                  </div>
                )}
              </div>
            )}
          </div>

          <div className="mt-auto pt-4 border-t border-gray-700 flex flex-col gap-3">
             {error && (
              <div className="bg-red-900/50 border border-red-500/50 text-red-200 px-4 py-3 rounded-lg text-sm text-center animate-shake">
                {error}
              </div>
            )}
            
            <div className="flex gap-4">
              <button
                onClick={handleReset}
                className="flex-1 px-6 py-3 bg-gray-700 hover:bg-gray-600 text-white rounded-xl font-bold transition-all transform hover:scale-105 active:scale-95 shadow-lg"
              >
                Reset
              </button>
              <button
                onClick={handleSolve}
                disabled={isSolved || loading}
                className={`flex-1 px-6 py-3 rounded-xl font-bold transition-all transform hover:scale-105 active:scale-95 shadow-lg shadow-blue-900/50
                  ${isSolved 
                    ? 'bg-green-600 text-white cursor-default hover:scale-100' 
                    : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white'}
                `}
              >
                {isSolved ? 'Solved!' : 'Solve Puzzle'}
              </button>
            </div>
          </div>
        </section>

        {/* Right Panel: The Grid */}
        <section className="flex-initial flex justify-center items-center mx-auto">
           <SudokuGrid 
              grid={grid} 
              onCellChange={handleCellChange} 
              readOnly={isSolved} 
              originalGrid={originalGrid}
              isSolved={isSolved}
           />
        </section>

      </main>

      {/* Success Modal */}
      {showSuccessModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
          <div className="bg-gray-800 border border-gray-700 rounded-2xl p-8 max-w-sm w-full shadow-2xl transform animate-scale-up text-center">
            <div className="w-16 h-16 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg shadow-green-500/30">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7"></path>
              </svg>
            </div>
            <h3 className="text-2xl font-bold text-white mb-2">Puzzle Solved!</h3>
            <p className="text-gray-400 mb-6">The Sudoku has been successfully solved.</p>
            <button
              onClick={() => setShowSuccessModal(false)}
              className="w-full py-3 bg-gray-700 hover:bg-gray-600 text-white rounded-xl font-semibold transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      )}

    </div>
  );
}

export default App;
