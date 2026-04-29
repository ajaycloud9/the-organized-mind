'use strict';

// One-time Fitbit OAuth2 setup.
// Run via SSH with port forwarding: ssh -L 8081:localhost:8081 homelab@10.0.0.171
// Then: node auth-fitbit.js
// Opens browser, captures token, saves to .env

require('dotenv').config();
const http = require('http');
const fs   = require('fs');
const path = require('path');

const AUTH_URL     = 'https://www.fitbit.com/oauth2/authorize';
const TOKEN_URL    = 'https://api.fitbit.com/oauth2/token';
const REDIRECT_URI = 'http://localhost:8081/callback';
const PORT         = 8081;
const SCOPE        = 'activity'; // steps only — no sleep, no heartrate

const envPath = path.join(__dirname, '.env');

function checkCreds() {
  const id  = process.env.FITBIT_CLIENT_ID;
  const sec = process.env.FITBIT_CLIENT_SECRET;
  if (!id || !sec) {
    console.error('\n❌  FITBIT_CLIENT_ID and FITBIT_CLIENT_SECRET must be in .env first.\n');
    console.error('Steps:');
    console.error('  1. Go to https://dev.fitbit.com/apps/new');
    console.error('  2. Application Type: Personal');
    console.error('  3. Redirect URL: http://localhost:8081/callback');
    console.error('  4. Required scope: Activity');
    console.error('  5. Add FITBIT_CLIENT_ID and FITBIT_CLIENT_SECRET to .env\n');
    process.exit(1);
  }
  return { clientId: id, clientSecret: sec };
}

function saveTokens(access, refresh) {
  let content = fs.existsSync(envPath) ? fs.readFileSync(envPath, 'utf8') : '';
  const upsert = (key, val) => {
    const re = new RegExp(`^${key}=.*`, 'm');
    if (re.test(content)) {
      content = content.replace(re, `${key}=${val}`);
    } else {
      content = content.trimEnd() + `\n${key}=${val}\n`;
    }
  };
  upsert('FITBIT_ACCESS_TOKEN',  access);
  upsert('FITBIT_REFRESH_TOKEN', refresh);
  fs.writeFileSync(envPath, content);
  console.log('✅  Tokens saved to .env');
}

async function exchangeCode(clientId, clientSecret, code) {
  const creds = Buffer.from(`${clientId}:${clientSecret}`).toString('base64');
  const res = await fetch(TOKEN_URL, {
    method: 'POST',
    headers: {
      'Authorization': `Basic ${creds}`,
      'Content-Type':  'application/x-www-form-urlencoded'
    },
    body: new URLSearchParams({
      client_id:    clientId,
      grant_type:   'authorization_code',
      redirect_uri: REDIRECT_URI,
      code
    })
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Token exchange failed ${res.status}: ${txt}`);
  }
  return res.json();
}

async function main() {
  const { clientId, clientSecret } = checkCreds();

  const authUrl = AUTH_URL + '?' + new URLSearchParams({
    client_id:     clientId,
    response_type: 'code',
    scope:         SCOPE,
    redirect_uri:  REDIRECT_URI
  });

  console.log('\n🔑  Fitbit OAuth2 Setup');
  console.log('─────────────────────────────────────────────────');
  console.log('Open this URL in your browser:\n');
  console.log('  ' + authUrl);
  console.log('\nLog in → Approve access → this script captures the callback automatically.\n');

  await new Promise((resolve, reject) => {
    const server = http.createServer(async (req, res) => {
      const url   = new URL(req.url, `http://localhost:${PORT}`);
      if (url.pathname !== '/callback') { res.end('not found'); return; }

      const code  = url.searchParams.get('code');
      const error = url.searchParams.get('error');

      if (error || !code) {
        const msg = error || 'No code received';
        res.writeHead(200, { 'Content-Type': 'text/html' });
        res.end(`<h2>❌ ${msg}</h2><p>Close this tab and check the terminal.</p>`);
        server.close(() => reject(new Error(msg)));
        return;
      }

      try {
        console.log('📥  Code received — exchanging for tokens...');
        const tokens = await exchangeCode(clientId, clientSecret, code);
        saveTokens(tokens.access_token, tokens.refresh_token);
        res.writeHead(200, { 'Content-Type': 'text/html' });
        res.end('<h2>✅ Success!</h2><p>Tokens saved. Close this tab and return to the terminal.</p>');
        server.close(() => resolve());
      } catch (err) {
        res.writeHead(200, { 'Content-Type': 'text/html' });
        res.end(`<h2>❌ ${err.message}</h2>`);
        server.close(() => reject(err));
      }
    });

    server.listen(PORT, '127.0.0.1', () => {
      console.log(`⏳  Waiting for OAuth callback on http://localhost:${PORT}/callback ...\n`);
    });
    server.on('error', reject);
  });

  console.log('\n✅  Setup complete!');
  console.log('   Test with: node sync.js\n');
}

main().catch(err => {
  console.error('❌  Setup failed:', err.message);
  process.exit(1);
});
