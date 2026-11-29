import { existsSync } from 'node:fs';
import { createServer } from 'node:net';
import process from 'node:process';

const envFile = new globalThis.URL('../.env', import.meta.url);
if (existsSync(envFile)) process.loadEnvFile(envFile);

function port(name, fallback) {
  const value = Number(process.env[name] ?? fallback);
  if (!Number.isInteger(value) || value < 1 || value > 65535)
    throw new Error(`${name} must be an integer from 1 to 65535.`);
  return value;
}

function check(label, host, port, setting) {
  return new Promise((resolve, reject) => {
    const socket = createServer();
    socket.once('error', (error) => {
      const guidance =
        error.code === 'EADDRINUSE'
          ? 'Stop the existing listener or change ' + setting
          : 'Check ' + setting + ' and local network permissions';
      reject(
        new Error(
          `${label} cannot bind ${host}:${port} (${error.code}). ${guidance}, then retry pnpm dev.`,
        ),
      );
    });
    socket.listen(port, host, () => socket.close(resolve));
  });
}

try {
  const api = port('PORT', 3100);
  const web = port('WEB_PORT', 5173);
  if (api === web) throw new Error('PORT and WEB_PORT must be different.');
  await check('API', process.env.HOST ?? '127.0.0.1', api, 'PORT');
  await check('Web', '127.0.0.1', web, 'WEB_PORT');
} catch (error) {
  process.stderr.write(error.message + '\n');
  process.exitCode = 1;
}
