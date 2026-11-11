// Run with node --test scripts/review-ui/access.test.mjs from the project root.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import net from 'node:net';
import http from 'node:http';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

test('review UI restricts files and writes while serving lesson previews', async () => {
  const source = path.dirname(fileURLToPath(import.meta.url));
  const runs = path.resolve(source, '../../.agent/runs');
  await fs.mkdir(runs, { recursive: true });
  const fixture = await fs.mkdtemp(path.join(runs, 'review-access-'));
  const tool = path.join(fixture, 'scripts/review-ui');
  await fs.mkdir(tool, { recursive: true });
  for (const file of ['server.mjs', 'db.mjs', 'app.html']) {
    await fs.copyFile(path.join(source, file), path.join(tool, file));
  }
  const slides = path.join(fixture, 'output/book-1/lesson-01/slides');
  await fs.mkdir(slides, { recursive: true });
  await fs.writeFile(path.join(slides, 'index.html'), '<title>Fixture</title>');
  await fs.writeFile(path.join(fixture, 'canary.txt'), 'fixture');
  const probe = net.createServer();
  probe.listen(0, '127.0.0.1');
  await once(probe, 'listening');
  const port = probe.address().port;
  await new Promise(resolve => probe.close(resolve));
  const url = 'http://127.0.0.1:' + port;
  const child = spawn(process.execPath, [path.join(tool, 'server.mjs')], {
    cwd: fixture, env: { ...process.env, PORT: String(port) }, stdio: ['ignore','pipe','inherit'],
  });
  const exited = once(child, 'exit');
  try {
    await Promise.race([once(child.stdout, 'data'), exited.then(() => { throw Error('startup failed'); })]);
    assert.equal((await fetch(url + '/')).status, 200);
    assert.equal(await (await fetch(url + '/files/output/book-1/lesson-01/slides/index.html')).text(), '<title>Fixture</title>');
    assert.equal((await fetch(url + '/files/canary.txt')).status, 403);
    const foreignHostStatus = await new Promise((resolve, reject) => {
      http.get(url + '/', { headers: { Host: 'foreign.test' } }, response => {
        response.resume();
        resolve(response.statusCode);
      }).on('error', reject);
    });
    assert.equal(foreignHostStatus, 403);
    const post = (headers) => fetch(url + '/api/courses', { method: 'POST', headers,
      body: JSON.stringify({ dir: 'book-2', name: 'Synthetic course' }) });
    assert.equal((await post({ Origin: 'https://foreign.test', 'Content-Type': 'text/plain' })).status, 403);
    assert.equal((await post({ 'Content-Type': 'application/json' })).status, 403);
    assert.equal((await post({ Origin: url, 'Content-Type': 'text/plain' })).status, 415);
    assert.equal((await post({ Origin: url, 'Content-Type': 'application/json' })).status, 200);
    assert.ok((await fs.stat(path.join(fixture, 'output/book-2'))).isDirectory());
  } finally {
    child.kill('SIGTERM');
    await exited;
  }
});
