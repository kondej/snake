
const gameBoard = document.getElementById('game-board');
const scoreDisplay = document.getElementById('score');
const scoreGameOver = document.getElementById('score-game-over');
const gameStartBox = document.getElementById('game-start-box');
const gameOverBox = document.getElementById('game-over-box');
const newGameButton = document.getElementById('new-game-btn');
const startGameButton  = document.getElementById('start-game-btn');

const API_BASE_URL = 'https://snake-game-production-861b.up.railway.app/api/game';
const GAME_SIZE = 1000

let cellSize = null;
let currentGameState = null
let isMenu = true;

// ---- API ----

async function fetchGameState() {
    try {
        const response = await fetch(`${API_BASE_URL}/state`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const state = await response.json();
        currentGameState = state;
        calculateCellSize(state.board_size);
        renderGame(state);

        return state;
    } catch (error) {
        console.error("Failed to fetch game state:", error);
        gameOverBox.textContent = "Error connecting to server.";
        gameOverBox.classList.remove('hidden');
        return null;
    }
}

async function changeDirectionCommand(direction) {
    if (currentGameState && currentGameState.game_over) {
        console.log("Game is over. Cannot move.");
        return;
    }
    try {
        const response = await fetch(`${API_BASE_URL}/direction`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ direction: direction }),
        });
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        await fetchGameState();

    } catch (error) {
        console.error("Failed to send change direction command:", error);
    }
}

async function sendMoveCommand() {
    if (currentGameState && currentGameState.game_over) {
        console.log("Game is over. Cannot move.");
        return;
    }
    try {
        const response = await fetch(`${API_BASE_URL}/move`, {
            method: 'POST',
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        await fetchGameState();
    } catch (error) {
        console.error("Failed to send change direction command:", error);
    }
}

async function startNewGame() {
    const playerName = document.getElementById('player-name').value;
    const boardSize = parseInt(document.getElementById('board-size').value);

    if (!playerName || isNaN(boardSize)) {
        alert("Please enter a valid name and board size.");
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/new`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: playerName,
                board_size: boardSize
            }),
        });
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        scoreDisplay.classList.remove('hidden');
        gameStartBox.classList.add('hidden');
        isMenu = false;
        await fetchGameState();

        startGameLoop();
    } catch (error) {
        console.error("Failed to start new game:", error);
        gameOverBox.textContent = "Could not start new game. Is server running?";
        gameOverBox.classList.remove('hidden');
    }
}

// ---- Game ----

function newGameMenu() {
    clearInterval(gameInterval);
    gameOverBox.classList.add('hidden');
    gameStartBox.classList.remove('hidden');
}

function calculateCellSize(boardSize) {
    cellSize = GAME_SIZE / boardSize;
    gameBoard.style.gridTemplateColumns = `repeat(${boardSize}, ${cellSize}px)`;
    gameBoard.style.gridTemplateRows = `repeat(${boardSize}, ${cellSize}px)`;
}

function drawFloor(state) {
    for (let x = 0; x < state.board_size; x++) {
        for (let y = 0; y < state.board_size; y++) {
            let color = (x + y) % 2 === 0 ? "cell-light" : "cell-dark";
            const cell = document.createElement('div');
            cell.classList.add(color);
            cell.style.width = `${cellSize}px`;
            cell.style.height = `${cellSize}px`;
            gameBoard.appendChild(cell);
        }
    }
}

function drawSnake(state) {
    state.snake.forEach((segment, index) => {
        const [x, y] = segment;
        const cellIndex = (state.board_size - 1 - y) * state.board_size + x;
        const cell = gameBoard.children[cellIndex];
        if (cell) {
            cell.classList.add('snake');
        } else {
            console.warn(`Cell index out of bounds for snake segment: ${x}, ${y}`);
        }
    });
}

function drawFood(state) {
    if (state.food) {
        const [fx, fy] = state.food;
        const foodCellIndex = (state.board_size - 1 - fy) * state.board_size + fx;
        const foodCell = gameBoard.children[foodCellIndex];
        if (foodCell) {
            foodCell.classList.add('food');
        } else {
            console.warn(`Cell index out of bounds for food: ${fx}, ${fy}`);
        }
    }
}

function renderGame(state) {
    if (!state) return;
    gameBoard.innerHTML = '';

    drawFloor(state);

    if (state.game_over && gameStartBox.classList.contains('hidden')) {
        gameOverBox.classList.remove('hidden');
        scoreDisplay.classList.add('hidden');
        scoreGameOver.textContent = `Score: ${state.score}`;
        isMenu = true;
    }

    if (!isMenu) {
        drawSnake(state);
        drawFood(state);
    }

    scoreDisplay.textContent = `Score: ${state.score}`;
}

function handleKeyPress(event) {
    if (currentGameState && currentGameState.game_over) {
        return;
    }

    let direction = null;
    switch (event.key) {
        case 'ArrowUp':
            direction = 'up';
            break;
        case 'ArrowDown':
            direction = 'down';
            break;
        case 'ArrowLeft':
            direction = 'left';
            break;
        case 'ArrowRight':
            direction = 'right';
            break;
        default:
            return;
    }

    event.preventDefault();
    if (direction) {
        changeDirectionCommand(direction);
    }
}

function startGameLoop() {
    gameInterval = setInterval(() => {
        gameTick();
    }, 1000);
}

function gameTick() {
    if (currentGameState && currentGameState.game_over) {
        clearInterval(gameInterval);
        return;
    }

    sendMoveCommand(currentGameState.direction);
}

document.addEventListener('keydown', handleKeyPress);
newGameButton.addEventListener('click', newGameMenu);
startGameButton.addEventListener('click', startNewGame);

fetchGameState()

