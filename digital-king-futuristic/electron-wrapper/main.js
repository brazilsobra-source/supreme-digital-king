const { app, BrowserWindow } = require('electron');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const PROJECT_ROOT = path.join(__dirname, '..');
const SERVER_PY = path.join(PROJECT_ROOT, 'dashboard', 'server.py');
const VENV_PY = path.join(PROJECT_ROOT, 'venv', 'bin', 'python3');

const DEFAULT_PORT = 8765;
const URL = `http://127.0.0.1:${DEFAULT_PORT}`;

let mainWindow;
let pythonProcess;

function startPython() {
    if (!fs.existsSync(SERVER_PY)) {
        console.error('❌ server.py not found:', SERVER_PY);
        return;
    }

    const pythonBin = fs.existsSync(VENV_PY) ? VENV_PY : 'python3';

    pythonProcess = spawn(pythonBin, [SERVER_PY], {
        cwd: path.join(PROJECT_ROOT, 'dashboard'),
        env: process.env,
        stdio: ['ignore', 'pipe', 'pipe']
    });

    pythonProcess.stdout.on('data', (d) => {
        process.stdout.write(`[Python] ${d.toString()}`);
    });
    pythonProcess.stderr.on('data', (d) => {
        process.stderr.write(`[Python Error] ${d.toString()}`);
    });

    pythonProcess.on('close', (code) => {
        console.log(`Python server exited with code ${code}`);
    });
}

function stopPython() {
    if (pythonProcess && !pythonProcess.killed) {
        try {
            pythonProcess.kill('SIGINT');
        } catch {
            // ignore
        }
    }
    pythonProcess = null;
}

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        frame: true,
        autoHideMenuBar: true,
        webPreferences: {
            nodeIntegration: false,
            contextIsolation: true
        }
    });

    startPython();

    // Server needs a short warm-up.
    setTimeout(() => {
        mainWindow.loadURL(URL).catch((e) => {
            console.error('❌ loadURL failed:', e);
        });
    }, 2000);

    mainWindow.on('closed', () => {
        mainWindow = null;
        stopPython();
    });
}

app.whenReady().then(() => {
    createWindow();
});

app.on('window-all-closed', () => {
    stopPython();
    if (process.platform !== 'darwin') app.quit();
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
});

