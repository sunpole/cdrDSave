#!/usr/bin/env node
// cdrDSave terminal entry point (npm bin: cdrdsave).
// Zero third-party dependencies: Node.js built-ins only. It locates Python and
// starts the Python GUI/CLI/updater from this package.

import { spawn, spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const GUI = path.join(ROOT, 'gui', 'cdrdsave_gui.pyw');
const ENGINE = path.join(ROOT, 'src', 'cdrdsave.py');
const UPDATER = path.join(ROOT, 'src', 'cdrdsave_update.py');
const VERSION_FILE = path.join(ROOT, 'VERSION.txt');

function readVersion() {
  try {
    return readFileSync(VERSION_FILE, 'utf8').trim() || '0.0.0';
  } catch {
    return '0.0.0';
  }
}

function findInPath(names) {
  const dirs = (process.env.PATH || '')
    .split(path.delimiter)
    .map((d) => d.trim().replace(/^"|"$/g, ''))
    .filter(Boolean);
  for (const name of names) {
    for (const dir of dirs) {
      const candidate = path.join(dir, name);
      if (existsSync(candidate)) return candidate;
    }
  }
  return null;
}

function resolvePython({ gui }) {
  if (gui) {
    const env = process.env.CDRDSAVE_PYTHONW;
    if (env && existsSync(env)) return { cmd: env, prefix: [], hidden: true };
    const pythonw = findInPath(['pythonw.exe', 'pythonw']);
    if (pythonw) return { cmd: pythonw, prefix: [], hidden: true };
    const pyw = findInPath(['pyw.exe', 'pyw']);
    if (pyw) return { cmd: pyw, prefix: ['-3'], hidden: true };
  } else {
    const env = process.env.CDRDSAVE_PYTHON;
    if (env && existsSync(env)) return { cmd: env, prefix: [], hidden: false };
  }
  const python = findInPath(['python.exe', 'python']);
  if (python) return { cmd: python, prefix: [], hidden: false };
  const py = findInPath(process.platform === 'win32' ? ['py.exe', 'py'] : ['python3', 'python']);
  if (py) return { cmd: py, prefix: ['-3'], hidden: false };
  return null;
}

function usage() {
  const v = readVersion();
  return `cdrDSave ${v} — save CorelDRAW CDR 27+ files to older CDR versions locally

Usage:
  cdrdsave                         Open the GUI (no console window)
  cdrdsave gui                     Open the GUI
  cdrdsave convert <file.cdr> <version> [-o <out.cdr>] [--force]
                                   Convert from the terminal (CLI)
  cdrdsave <file.cdr> <version>    Shortcut for "convert"
  cdrdsave update [--check] [--json] [--gui]
                                   Check/install updates from GitHub or npm
  cdrdsave --version               Print version
  cdrdsave --help                  Show this help

Requirements: Windows, Python 3.10+ with Tkinter, CorelDRAW 2024 (v25) installed.
Examples:
  cdrdsave
  cdrdsave convert "C:\\art\\layout.cdr" 19 -o "C:\\art\\layout_v19.cdr"
  cdrdsave update --check
`;
}

function fail(message, showUsage = false) {
  process.stderr.write(message + '\n');
  if (showUsage) process.stderr.write('\n' + usage());
  process.exit(1);
}

function launchDetached(script, args) {
  if (!existsSync(script)) fail(`cdrDSave file not found: ${script}`);
  const py = resolvePython({ gui: true });
  if (!py) fail('Python 3.10+ was not found. Install Python with Tkinter and add it to PATH.');
  const child = spawn(py.cmd, [...py.prefix, script, ...args], {
    cwd: ROOT,
    detached: true,
    stdio: 'ignore',
    windowsHide: true,
  });
  child.on('error', (err) => {
    process.stderr.write(`Failed to start cdrDSave: ${err.message}\n`);
    process.exitCode = 1;
  });
  child.unref();
}

function runScript(script, args) {
  if (!existsSync(script)) fail(`cdrDSave file not found: ${script}`);
  const py = resolvePython({ gui: false });
  if (!py) fail('Python 3.10+ was not found. Install Python and add it to PATH.');
  const result = spawnSync(py.cmd, [...py.prefix, script, ...args], {
    cwd: ROOT,
    stdio: 'inherit',
    windowsHide: false,
  });
  if (result.error) fail(`Failed to start Python: ${result.error.message}`);
  process.exit(typeof result.status === 'number' ? result.status : 1);
}

const args = process.argv.slice(2);
const first = args[0];

if (!first) {
  launchDetached(GUI, []);
} else if (first === 'gui' || first === 'open') {
  launchDetached(GUI, args.slice(1));
} else if (first === 'convert') {
  if (args.length < 3) fail('Usage: cdrdsave convert <file.cdr> <version> [-o <out.cdr>] [--force]', true);
  runScript(ENGINE, args.slice(1));
} else if (first === 'update') {
  const rest = args.slice(1);
  if (rest.includes('--gui')) {
    launchDetached(UPDATER, ['--gui']);
  } else {
    const hasMode = rest.some((a) => a === '--check' || a === '--apply');
    runScript(UPDATER, hasMode ? rest : ['--apply', ...rest]);
  }
} else if (first === '--version' || first === '-v' || first === 'version') {
  process.stdout.write(`cdrDSave ${readVersion()}\n`);
} else if (first === '--help' || first === '-h' || first === 'help') {
  process.stdout.write(usage());
} else if (!first.startsWith('-') && first.toLowerCase().endsWith('.cdr') && existsSync(first)) {
  if (args.length < 2) fail('Usage: cdrdsave <file.cdr> <version> [-o <out.cdr>] [--force]', true);
  runScript(ENGINE, args);
} else {
  fail(`Unknown command: ${first}`, true);
}
