'use strict';
const path = require('node:path');
const { serve } = require('../local-file-server.cjs');
const files = new Map();
for (const name of ['index.html', 'app.js', 'styles.css', 'logo.svg']) {
  files.set('/' + name, path.join(__dirname, name));
}
files.set('/', files.get('/index.html'));
files.set('/private/oral-exam-roster.js', path.resolve(__dirname, '../private/oral-exam-roster.js'));
serve(files, Number(process.env.PORT || 8777));
