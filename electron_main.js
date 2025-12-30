/**
 * Electron Main Process
 * Creates and manages the application window
 */

const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let pythonProcess;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 900,
    height: 700,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
      enableRemoteModule: true
    },
    backgroundColor: '#1a1a2e',
    title: 'Voice Assistant'
  });

  mainWindow.loadFile('index.html');
  
  // Open DevTools in development
  if (process.env.NODE_ENV === 'development') {
    mainWindow.webContents.openDevTools();
  }

  mainWindow.on('closed', function () {
    mainWindow = null;
  });
}

function startPythonServer() {
  console.log('Starting Python Flask server...');
  
  // Start the Flask server as a subprocess
  pythonProcess = spawn('python', ['server.py'], {
    cwd: __dirname
  });

  pythonProcess.stdout.on('data', (data) => {
    console.log(`Python: ${data}`);
  });

  pythonProcess.stderr.on('data', (data) => {
    console.error(`Python Error: ${data}`);
  });

  pythonProcess.on('close', (code) => {
    console.log(`Python process exited with code ${code}`);
  });
}

function stopPythonServer() {
  if (pythonProcess) {
    console.log('Stopping Python server...');
    pythonProcess.kill();
    pythonProcess = null;
  }
}

app.on('ready', () => {
  startPythonServer();
  
  // Give the server a moment to start
  setTimeout(() => {
    createWindow();
  }, 2000);
});

app.on('window-all-closed', function () {
  stopPythonServer();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', function () {
  if (mainWindow === null) {
    createWindow();
  }
});

app.on('before-quit', () => {
  stopPythonServer();
});

// IPC handlers
ipcMain.on('start-recording', (event) => {
  console.log('Recording started');
});

ipcMain.on('stop-recording', (event) => {
  console.log('Recording stopped');
});
